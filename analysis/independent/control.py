"""Deterministic, eight-case, relation-aware combinatorial test design."""
from itertools import combinations, product
from unicodedata import normalize


def _number(s):
    digits = s[1:] if s[:1] in ("-", "+") else s
    if 1 <= len(digits) <= 32 and digits.isascii() and digits.isdecimal():
        return int(s)


def _relations(a, b):
    """Describe coincidences that can expose comparison and indexing errors."""
    if a and b:
        if a == b:
            yield "equal"
        else:
            x, y = (normalize("NFKC", s).strip().casefold() for s in (a, b))
            if x and x == y:
                yield "fold"
            elif a in b or b in a:
                yield "substring"
    m, n = _number(a), _number(b)
    if m is not None and n is not None:
        if abs(m - n) <= 1:
            yield "neighbor", m - n
    elif (m is None) != (n is None):
        delta = n - len(a) if m is None else m - len(b)
        if abs(delta) <= 1:
            yield "length", m is None, delta


def choose(fields: list[list[str]]) -> list[tuple[int, ...]]:
    """Use the first row as an anchor and cover every option in eight rows."""
    axes = range(len(fields))
    levels = [range(len(f)) for f in fields]
    pairs = list(combinations(axes, 2))
    triples = list(combinations(axes, 3))
    edge, risk = {}, {}
    for i, field in enumerate(fields):
        for k, s in enumerate(field):
            edge[i, k] = -1 if k == 0 else int(k == len(field) - 1)
            special = not s.isascii() or not s.isalnum() or _number(s) in (-1, 0, 1)
            risk[i, k] = abs(edge[i, k]) + int(special) + int(not s.strip())

    def features(row):
        for i in axes:
            yield ("single", i, row[i]), 3
        for i, j in pairs:
            k, l = row[i], row[j]
            yield ("pair", i, j, k, l), 2 + risk[i, k] + risk[j, l]
            for relation in _relations(fields[i][k], fields[j][l]):
                yield ("relation", i, j, relation), 8
        for group in triples:
            yield ("triple", group, tuple(edge[i, row[i]] for i in group)), 2

    candidates = {row: tuple(features(row)) for row in product(*levels)}
    missing = [set(level) for level in levels]
    seen, suite = set(), []
    for remaining in range(8, 0, -1):
        tight = [i for i in axes if len(missing[i]) == remaining]
        eligible = (r for r in candidates if all(r[i] in missing[i] for i in tight))
        row = (0,) * len(fields) if not suite else max(
            eligible, key=lambda r: sum(w for f, w in candidates[r] if f not in seen)
        )
        suite.append(row)
        seen.update(f for f, _ in candidates.pop(row))
        for i in axes:
            missing[i].discard(row[i])
    return suite
