"""Count qualifying light readings with a single fixed query."""

import json
import sys

sys.path.insert(0, sys.argv[1])
import jmespath


def count(base, scale, minimum):
    points = [
        {"reading": reading, "minimum": int(minimum)}
        for reading in ("8.0", base + scale, "48.0")
    ]
    return str(jmespath.search("length([?to_number(reading) >= minimum])", points))


json.dump([count(*row) for row in json.load(sys.stdin)], sys.stdout)
