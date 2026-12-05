import json
import sys

# Allowed ratio of current to baseline: p95 may be 10% worse, mean 20% worse
LIMITS = {"p95_ms": 1.10, "mean_ms": 1.20}

with open("perf/baseline.json") as f:
    baseline = json.load(f)
with open("perf/current.json") as f:
    current = json.load(f)

failed = False
for key, limit in LIMITS.items():
    base, cur = baseline[key], current[key]
    if cur > base * limit:
        allowed = round((limit - 1) * 100)
        print(f"FAIL {key}: baseline={base} current={cur} "
              f"(more than {allowed}% worse)")
        failed = True

if failed:
    sys.exit(1)  # a non-zero exit code fails the pipeline step
print("Performance OK")


