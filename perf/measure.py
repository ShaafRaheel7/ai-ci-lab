import json
import sys
import time

from app.orders import parse_orders

SAMPLE = [f"{i},item{i},{i % 5 + 1},{i * 0.5 + 1}" for i in range(5000)]
RUNS = 200

# Time parse_orders 200 times, in milliseconds
times = []
for _ in range(RUNS):
    start = time.perf_counter()
    parse_orders(SAMPLE)
    times.append((time.perf_counter() - start) * 1000)

times.sort()
p95 = times[int(0.95 * RUNS) - 1]  # 95th percentile of 200 values
mean = sum(times) / RUNS

result = {"p95_ms": round(p95, 3), "mean_ms": round(mean, 3)}
with open(sys.argv[1], "w") as f:
    json.dump(result, f)
print(result)
