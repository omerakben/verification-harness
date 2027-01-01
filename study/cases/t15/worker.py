"""Obtain the next preview label from the currently assigned label."""

import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(sys.argv[1]) / "src"))
from semver import Version


def advance(lane, counter, requested):
    current = Version.parse(f"2.5.7-{lane}{counter}")
    return str(current.next_version("prerelease", requested))


json.dump([advance(*row) for row in json.load(sys.stdin)], sys.stdout)
