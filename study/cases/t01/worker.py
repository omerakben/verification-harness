"""Check edition labels against catalog filter settings."""

import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(sys.argv[1]) / "src"))
from packaging.specifiers import Specifier


def matches(candidate, mode, target):
    operator = {"earlier": "<", "same": "==", "later": ">", "literal": "==="}[mode]
    return json.dumps(Specifier(operator + target).contains(candidate))


json.dump([matches(*row) for row in json.load(sys.stdin)], sys.stdout)
