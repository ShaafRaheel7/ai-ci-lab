import os
import subprocess
import sys

import joblib
import pandas as pd

FEATURES = [
    "files_changed",
    "lines_changed",
    "deps_updated",
    "test_duration_trend",
    "author_recent_commits",
]


def git(*args):
    return subprocess.run(
        ["git", *args], capture_output=True, text=True, check=True
    ).stdout


def author_recent_commits():
    """Commits by the latest commit's author in the last 14 days."""
    email = git("log", "-1", "--format=%ae").strip()
    count = git("rev-list", "--count", "--since=14 days ago",
                f"--author={email}", "HEAD")
    return int(count.strip())


def diff_features(base):
    out = git("diff", "--numstat", f"{base}...HEAD")
    files = lines = deps = 0
    for row in out.splitlines():
        added, deleted, path = row.split("\t", 2)
        files += 1
        if added == "-":  # binary file, no line counts
            continue
        lines += int(added) + int(deleted)
        if path == "requirements.txt":
            deps += int(added)
    return {
        "files_changed": files,
        "lines_changed": lines,
        "deps_updated": deps,
        # The pipeline can pass the measured trend in; 0 means "no change"
        "test_duration_trend": float(os.environ.get("TEST_DURATION_TREND", "0")),
        "author_recent_commits": author_recent_commits(),
    }


base = sys.argv[1] if len(sys.argv) > 1 else "origin/main"
feats = diff_features(base)

model = joblib.load("ml/model.joblib")
X = pd.DataFrame([feats])[FEATURES]
prob = float(model.predict_proba(X)[0][1])

if prob < 0.30:
    level = "LOW"
elif prob < 0.60:
    level = "MEDIUM"
else:
    level = "HIGH"

# Reasons: weight * value, largest first (forests use feature_importances_)
if hasattr(model, "coef_"):
    weights = model.coef_[0]
else:
    weights = model.feature_importances_
contrib = weights * X.iloc[0].values
ranked = sorted(zip(FEATURES, contrib, X.iloc[0].values),
                key=lambda t: t[1], reverse=True)
reasons = [f"{name} = {val:g}" for name, _, val in ranked[:2]]

print(f"Build risk: {level} ({prob:.2f})")
print("Top reasons: " + ", ".join(reasons))

comment = (
    f"## Build risk: {level} ({prob:.2f})\n\n"
    f"- Files changed: {feats['files_changed']}\n"
    f"- Lines changed: {feats['lines_changed']}\n"
    f"- Dependency lines added: {feats['deps_updated']}\n"
    f"- Test duration trend: {feats['test_duration_trend']:g}\n"
    f"- Author commits (14 days): {feats['author_recent_commits']}\n\n"
    f"Top reasons: {', '.join(reasons)}\n"
)
with open("risk_comment.md", "w") as f:
    f.write(comment)
with open("risk_level.txt", "w") as f:
    f.write(level)

out_file = os.environ.get("GITHUB_OUTPUT")
if out_file:
    with open(out_file, "a") as f:
        f.write(f"level={level}\n")
