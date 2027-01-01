"""Independent construction from docs/methods.md. All fields represented as tuples."""

import hashlib
import json
from itertools import combinations, product


def digest(seq):
    return hashlib.sha256(json.dumps(seq, separators=(",", ":")).encode()).hexdigest()


def shape(v):
    if not v:
        return "empty"
    if v.isspace():
        return "space"
    if v.replace(".", "", 1).isdigit():
        return "zero" if float(v) == 0 else "number"
    if not v.isascii():
        return "nonascii"
    if v.isalpha():
        return "alpha"
    if v.isalnum():
        return "mixed"
    return "other"


def bounds(i, first, last):
    return 0 if i == first else 2 if i == last else 1


def features(fields, x):
    kind = [shape(f[i]) for f, i in zip(fields, x, strict=True)]
    pos = [bounds(i, 0, len(f) - 1) for f, i in zip(fields, x, strict=True)]
    sizes = [
        bounds(len(f[i]), min(map(len, f)), max(map(len, f))) for f, i in zip(fields, x, strict=True)
    ]
    out = {(120, "value", j, value) for j, value in enumerate(x)}
    for j, k in combinations(range(len(x)), 2):
        for points, label, arr in [
            (30, "pair", x),
            (5, "bound", pos),
            (6, "kind", kind),
            (4, "len", sizes),
        ]:
            out.add((points, label, j, k, arr[j], arr[k]))
    for idx in combinations(range(len(x)), 3):
        out.add((4, "triple", idx, tuple(x[i] for i in idx)))
    return out


class Plan:
    def __init__(self, task, fields):
        self.domain = list(product(*(range(len(f)) for f in fields)))
        self.order = sorted(self.domain, key=lambda x: digest(["coverage-03", task, x]))
        self.features = {x: features(fields, x) for x in self.domain}
        self.simple = {x: {p for p in fs if p[0] in (120, 30, 5)} for x, fs in self.features.items()}

    def greedy(self, start, goal, simple=False, pool=None):
        rows = list(start)
        features = self.simple if simple else self.features
        remaining = [x for x in self.order if x not in rows and (pool is None or x in pool)]
        seen = set().union(*(features[x] for x in rows))
        while remaining and len(rows) < goal:
            x = max(remaining, key=lambda v: sum(p[0] for p in features[v] - seen))
            rows.append(x)
            seen.update(features[x])
            remaining.remove(x)
        return rows

    def score(self, rows):
        return sum(p[0] for p in set().union(*(self.features[x] for x in rows)))
