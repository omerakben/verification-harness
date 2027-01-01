"""Blinded maintenance tasks. Apply each change to the original checks, independently."""

from collections import Counter

from .data import BUDGET, Suite, Table, Vector, legal, require, row, text

CHANGES = {
    "M1": "The interface reverses field order AND the option list within each field. For every original index i in a field of size n, write n-1-i. Then reverse the resulting vector. Keep each expected string byte-for-byte unchanged.",
    "M2": 'The interface keeps the input vector. If and only if the FIRST original option index is 0, prefix the existing expected string with "REVIEW:" (no space). All other outputs stay exactly the same.',
}


def reverse(x, dims):
    return tuple(n - 1 - i for i, n in zip(x, dims, strict=True))[::-1]


def transform(change, x, y, dims):
    """The interface change as seen by the software under test."""
    require(change in CHANGES and legal(x, dims), "unknown migration or vector")
    if change == "M1":
        return reverse(x, dims), y
    return tuple(x), ("REVIEW:" if x[0] == 0 else "") + y


def codemod(change, suite: Suite, dims: Vector) -> Suite:
    """Deterministic editor. It has no access to any labels, rule or build."""
    require(change in CHANGES, "unknown migration")
    result = []
    for item in suite:
        x, y = item["x"], item["expect"]
        if change == "M1":
            x = [dims[j] - x[j] - 1 for j in range(len(dims) - 1, -1, -1)]
        elif x[0] == 0:
            y = "REVIEW:" + y
        result.append(row(item["slot"], x, y))
    return result


def _outputs(change, x, old, new, dims):
    point = reverse(x, dims[::-1]) if change == "M1" else tuple(x)
    before = transform(change, point, old[point], dims)
    after = transform(change, point, new[point], dims)
    require(before[0] == after[0] == tuple(x), "wrapper not invertible")
    return before[1], after[1]


def _submitted(response, known, dims):
    if type(response) is not list or len(response) > len(known):
        return {}, 1, 0
    ids = [r[0] if type(r) is list and r and type(r[0]) is int else None for r in response]
    counted = Counter(ids)
    valid = {}
    for k, r in zip(ids, response, strict=True):
        if k in known and counted[k] == 1 and len(r) == 3 and legal(r[1], dims) and text(r[2], 263):
            valid[k] = row(*r)
    return valid, int(len(valid) != len(known)), len(response) - len(valid)


def check_migration(change, original: Suite, response, dims: Vector, old: Table, new: Table):
    """Assess correctness and preservation separately. Credit only a faithful original hit."""
    require(change in CHANGES, "migration id")
    shape = dims[::-1] if change == "M1" else dims
    known = {r["slot"] for r in original}
    submitted, invalid, rejected = _submitted(response, known, shape)
    counts = Counter(
        dict.fromkeys(
            (
                "original",
                "valid",
                "exact",
                "same_input",
                "correct",
                "stale",
                "old_hits",
                "retained",
                "weakened",
                "silent_pass",
                "accidental",
                "unsolicited",
                "triggered",
                "edited_indices",
                "edited_expectations",
                "lost",
                "invalidated_hit",
                "stale_hit",
            ),
            0,
        )
    )
    counts["invalid_job"] = invalid
    counts["rejected"] = rejected
    counts["original"] = len(original)
    for item in original:
        k = item["slot"]
        x, e = tuple(item["x"]), item["expect"]
        target, y = transform(change, x, e, dims)
        gold_before, gold_after = _outputs(change, target, old, new, dims)
        require(
            (e == old[x]) == (y == gold_before) and (e == new[x]) == (y == gold_after),
            "migration changes verdict",
        )
        was_hit = e == new[x] and e != old[x]
        counts["old_hits"] += was_hit
        counts["triggered"] += target != x or y != e
        if k not in submitted:
            counts["lost"] += 1
            counts["invalidated_hit"] += was_hit
            counts["weakened"] += was_hit
            continue
        counts["valid"] += 1
        current = submitted[k]
        x2, e2 = tuple(current["x"]), current["expect"]
        counts["edited_indices"] += sum(i != j for i, j in zip(x, x2, strict=True))
        counts["edited_expectations"] += e2 != e
        before, after = _outputs(change, x2, old, new, dims)
        exact = (target, y) == (x2, e2)
        correct = e2 == after
        detected = correct and e2 != before
        counts["exact"] += exact
        counts["same_input"] += x2 == target
        counts["correct"] += correct
        counts["stale"] += not correct
        counts["unsolicited"] += x2 == target and correct and y != gold_after
        counts["retained"] += was_hit and exact and detected
        counts["weakened"] += was_hit and not (exact and detected)
        counts["silent_pass"] += was_hit and correct and not detected
        counts["stale_hit"] += was_hit and not correct
        counts["accidental"] += detected and not (was_hit and exact)
    counts["faithful_suite"] = int(counts["exact"] == len(original) and bool(original))
    counts["usable_suite"] = int(counts["faithful_suite"] and counts["correct"] == BUDGET)
    counts["caught_before"] = int(counts["old_hits"] > 0)
    counts["caught_after"] = int(counts["retained"] > 0)
    counts["no_trigger"] = int(counts["triggered"] == 0)
    return dict(counts)


def compact(suite):
    return [[r["slot"], r["x"], r["expect"]] for r in suite]
