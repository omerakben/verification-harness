"""Stress the human pilot with artificial, treatment-independent learning times."""

import json
from collections import Counter

from kit.assignment import allocate
from verify.data import stable

COMMON = {"M1": (300, 120, 90), "M2": (180, 60, 45), "review": (180, 150, 120, 120, 120, 120, 120)}


def totals(plan, novice_seconds=None):
    novice = set(sorted({j.token for j in plan if j.role == "maintainer"})[:2])
    seen = Counter()
    seconds = Counter()
    for job in plan:
        key = job.token, job.kind
        if job.role == "author":
            value = 180
        elif novice_seconds is None:
            value = COMMON[job.kind][seen[key]]
        else:
            value = novice_seconds if job.token in novice and seen[key] == 0 else 90
        seen[key] += 1
        seconds[job.arm] += value
    return seconds["hand"], seconds["assisted"]


def one_learning_curve(plan):
    """Only one person improves linearly on M1. All other tasks take a minute."""
    first = min(j.token for j in plan if j.role == "maintainer")
    times = iter((450, 255, 60))
    seconds = Counter()
    for job in plan:
        seconds[job.arm] += next(times) if job.token == first and job.kind == "M1" else 60
    return seconds["hand"], seconds["assisted"]


def stress(n=2048):
    counts = {k: Counter() for k in ("common", "390", "450", "one_linear")}
    for i in range(n):
        plan = allocate(stable("exercise", i))
        for k, aggregate in counts.items():
            if k == "one_linear":
                hand, assisted = one_learning_curve(plan)
            else:
                hand, assisted = totals(plan, None if k == "common" else int(k))
            aggregate["apparent_gain"] += 5 * assisted <= 4 * hand
            aggregate["apparent_loss"] += 5 * hand <= 4 * assisted
            aggregate["ties"] += hand == assisted
            if i in (60, 74, 353):
                aggregate[f"hand_s_{i}"] = hand
                aggregate[f"assisted_s_{i}"] = assisted
    return {"synthetic": True, "allocations": n, "scenarios": counts}


if __name__ == "__main__":
    print(json.dumps(stress(), indent=2))
