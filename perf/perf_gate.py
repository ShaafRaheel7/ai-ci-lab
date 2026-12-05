import json
import os
import sys

# Allowed worsening as a fraction: 0.10 means 10% worse is the limit
LIMITS = {
    "p95_ms": float(os.environ.get("P95_THRESHOLD", "0.10")),
    "p99_ms": float(os.environ.get("P99_THRESHOLD", "0.20")),
    "peak_kb": float(os.environ.get("MEM_THRESHOLD", "0.15")),
}

with open("perf/baseline.json") as f:
    baseline = json.load(f)
with open("perf/current.json") as f:
    current = json.load(f)

failed = False
for key, limit in LIMITS.items():
    base, cur = baseline[key], current[key]
    if cur > base * (1 + limit):
        print(f"FAIL {key}: baseline={base} current={cur} "
              f"(more than {limit * 100:.0f}% worse)")
        failed = True

if failed:
    sys.exit(1)
print("Performance OK")

