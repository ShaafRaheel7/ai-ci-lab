import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 600

df = pd.DataFrame({
    "files_changed": rng.integers(1, 40, n),
    "lines_changed": rng.integers(5, 1500, n),
    "deps_updated": rng.integers(0, 8, n),
    # NEW: how much slower the tests got vs recent builds (0 = no change)
    "test_duration_trend": rng.normal(0, 1, n).round(2),
    # NEW: commits the author made in the last two weeks
    "author_recent_commits": rng.integers(0, 30, n),
})

# Failure score: grows with every feature, minus an intercept, plus small noise
score = (
    0.04 * df["files_changed"]
    + 0.0015 * df["lines_changed"]
    + 0.25 * df["deps_updated"]
    + 0.6 * df["test_duration_trend"]
    + 0.04 * df["author_recent_commits"]
    - 3.8
    + rng.normal(0, 0.3, n)
)

probability = 1 / (1 + np.exp(-score))
df["failed"] = (rng.random(n) < probability).astype(int)
df.to_csv("ml/build_history.csv", index=False)

# Test re-runs: 5 tests x 20 runs. Two are flaky, three are stable.
fail_chance = {
    "test_login": 0.0,
    "test_checkout": 0.4,
    "test_search": 0.0,
    "test_upload": 0.35,
    "test_profile": 0.0,
}
rows = []
for test, chance in fail_chance.items():
    for run in range(1, 21):
        result = "fail" if rng.random() < chance else "pass"
        rows.append({"test": test, "run": run, "result": result})
pd.DataFrame(rows).to_csv("ml/test_runs.csv", index=False)

print("failure rate:", round(df["failed"].mean(), 2))
print("wrote ml/build_history.csv and ml/test_runs.csv")
