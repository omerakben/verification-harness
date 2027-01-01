"""Render a separated text table with a single rightmost heading."""

import json
import sys

sys.path.insert(0, sys.argv[1])
from tabulate import simple_separated_format, tabulate


def card(first, second, separator):
    return tabulate(
        [list(first), list(second)],
        headers=["P"],
        tablefmt=simple_separated_format(separator),
        missingval=".",
        stralign=None,
        disable_numparse=True,
    )


json.dump([card(*row) for row in json.load(sys.stdin)], sys.stdout)
