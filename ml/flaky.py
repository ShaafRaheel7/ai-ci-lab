import pandas as pd

df = pd.read_csv("ml/test_runs.csv").sort_values(["test", "run"])

# 1. 1 for a failed run, 0 for a passed run
df["fail"] = (df["result"] == "fail").astype(int)


# 2. A flip is a run whose result differs from the previous run
def count_flips(series):
    return int((series.diff().dropna() != 0).sum())


flips = df.groupby("test")["fail"].apply(count_flips)
runs = df.groupby("test")["run"].count()

# 3. Flip rate = flips / (runs - 1), ranked highest first
rate = (flips / (runs - 1)).sort_values(ascending=False)
print("Flip rate per test:")
for test, value in rate.items():
    print(f"  {test}: {value:.2f}")

# 4. Quarantine tests with a rate of 0.20 or more
quarantined = rate[rate >= 0.20].index.tolist()
with open("quarantine.txt", "w") as f:
    for test in quarantined:
        f.write(test + "\n")
print("Quarantined:", quarantined)
