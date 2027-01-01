"""Center a panel label at a requested display width."""

import json
import sys

sys.path.insert(0, sys.argv[1])
from wcwidth import center


def display(label, width, fill):
    return center(label, int(width), fillchar=fill)


json.dump([display(*row) for row in json.load(sys.stdin)], sys.stdout)
