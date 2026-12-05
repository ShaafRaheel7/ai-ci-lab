import sys

# Which test file covers which source file
MAPPING = {
    "app/orders.py": "tests/test_orders.py",
}

FULL_SUITE = "python -m pytest tests"

# Accept Windows paths too: app\orders.py -> app/orders.py
changed = [p.replace("\\", "/") for p in sys.argv[1:]]

selected = []
for path in changed:
    test_file = MAPPING.get(path)
    if test_file and test_file not in selected:
        selected.append(test_file)

if selected:
    print("python -m pytest " + " ".join(selected))
else:
    print(FULL_SUITE)

    