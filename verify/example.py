"""Synthetic inventory labels for tests and offline practice. No historical project."""

from .author import automatic
from .data import domain, labels, shape
from .design import Design

BRIEF = {
    "title": "Bin labels",
    "rule": "A bin label contains the shelf letter, a hyphen and the sum of the left and right counts in ordinary decimal. For example, shelf A with left 1 and right 2 yields A-3.",
    "fields": [
        {"name": "shelf", "values": ["A", "B", "C", "D"]},
        {"name": "left", "values": ["0", "1", "2", "3"]},
        {"name": "right", "values": ["0", "1", "2", "3"]},
    ],
}


def rule(values):
    shelf, left, right = values
    return f"{shelf}-{int(left) + int(right)}"


def fixture():
    dims = shape(BRIEF)
    table = {x: rule(labels(BRIEF, x)) for x in domain(dims)}
    old = {x: ("?" if x[1:] == (1, 2) else y) for x, y in table.items()}
    starter = automatic(Design(BRIEF, "demo").starter(), table)
    return old, table, starter
