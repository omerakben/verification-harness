"""Minimal standard-input author. Keep G unchanged on every edit task."""

import json
import sys

# The packet is instructions followed by a single line containing a JSON array.
tasks = json.loads(sys.stdin.read().splitlines()[-1])
if not all("starter" in task for task in tasks):
    raise SystemExit("This example only handles edit tasks")
print(json.dumps({task["id"]: {"rows": [], "recall": ""} for task in tasks}))
