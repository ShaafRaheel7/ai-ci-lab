import json
import sys
import time
import tracemalloc

from app.orders import parse_orders

SAMPLE = [f"{i},item{i},{i % 5 + 1},{i * 0.5 + 1}" for i in range(5000)]
RUNS = 200

times = []
for _ in range(RUNS):
    start = time.perf_counter()
    parse_orders(SAMPLE)
    times.append((time.perf_counter() - start) * 1000)

times.sort()
p95 = times[int(0.95 * RUNS) - 1]
p99 = times[int(0.99 * RUNS) - 1]
mean = sum(times) / RUNS

# Memory is measured in a separate pass so tracemalloc doesn't slow the timings
tracemalloc.start()
parse_orders(SAMPLE)
_, peak = tracemalloc.get_traced_memory()
tracemalloc.stop()

result = {
    "p95_ms": round(p95, 3),
    "p99_ms": round(p99, 3),
    "mean_ms": round(mean, 3),
    "peak_kb": round(peak / 1024, 1),
}
with open(sys.argv[1], "w") as f:
    json.dump(result, f)
print(result)
