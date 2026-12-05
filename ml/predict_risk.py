import os
import subprocess
import sys

import joblib
import pandas as pd

FEATURES = ["files_changed", "lines_changed", "deps_updated"]


def git(*args):
    return subprocess.run(
        ["git", *args], capture_output=True, text=True, check=True
    ).stdout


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
    }


base = sys.argv[1] if len(sys.argv) > 1 else "origin/main"
feats = diff_features(base)

# 1. Load the model and get the failure probability
model = joblib.load("ml/model.joblib")
X = pd.DataFrame([feats])[FEATURES]
prob = float(model.predict_proba(X)[0][1])

# 2. Map the probability to a risk level
if prob < 0.30:
    level = "LOW"
elif prob < 0.60:
    level = "MEDIUM"
else:
    level = "HIGH"

# 3. Top 2 reasons: coefficient * feature value, largest first
contrib = model.coef_[0] * X.iloc[0].values
ranked = sorted(zip(FEATURES, contrib, X.iloc[0].values),
                key=lambda t: t[1], reverse=True)
reasons = [f"{name} = {int(val)}" for name, _, val in ranked[:2]]

print(f"Build risk: {level} ({prob:.2f})")
print("Top reasons: " + ", ".join(reasons))

# 4. Write the comment and level files
comment = (
    f"## Build risk: {level} ({prob:.2f})\n\n"
    f"- Files changed: {feats['files_changed']}\n"
    f"- Lines changed: {feats['lines_changed']}\n"
    f"- Dependency lines added: {feats['deps_updated']}\n\n"
    f"Top reasons: {', '.join(reasons)}\n"
)
with open("risk_comment.md", "w") as f:
    f.write(comment)
with open("risk_level.txt", "w") as f:
    f.write(level)

# 5. Pass the level to GitHub Actions if running there
out_file = os.environ.get("GITHUB_OUTPUT")
if out_file:
    with open(out_file, "a") as f:
        f.write(f"level={level}\n")
        