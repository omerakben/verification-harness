"""Post-recount check of the conventional optimizer on all 22 sealed domains.

The original scores were frozen before consulting the rotation convention in
verify/design.py. This separate pass imports only the independent set-based
design module. It never reads grades, historical outputs or author responses.
"""

import json
import sys
from collections import Counter
from hashlib import sha256
from itertools import combinations
from pathlib import Path

if not __debug__:
    raise RuntimeError("Audit checks require assertions. Do not run with -O.")

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root))
from design import Plan, digest  # noqa: E402


def maximum(plan):
    """Bound by the smaller of reachable features and per-row count times eight."""
    available = Counter((p[0], p[1]) for p in set().union(*plan.features.values()))
    per_row = Counter((p[0], p[1]) for p in plan.features[plan.domain[0]])
    return sum(kind[0] * min(amount, 8 * per_row[kind]) for kind, amount in available.items())


def optimize(task, plan, starter):
    indices = {x: i for i, x in enumerate(plan.order)}
    eligible = [x for x in plan.order if x not in starter]
    champion = starter
    record = plan.score(starter)
    tested = 1
    # All eligible maximizing vectors are collected explicitly. A tie is
    # resolved by circular distance in the full ranking, before exclusions.
    for n in (1, 2, 3):
        for removed in combinations(range(8), n):
            fixed = [x for i, x in enumerate(starter) if i not in removed]
            ties = {}
            for turn in range(3):
                tested += 1
                rotation = digest(["rotate", task, removed, turn])
                origin = int(rotation[:12], 16) % len(plan.domain)
                candidate = starter.copy()
                picked = frozenset()
                for i in removed:
                    if picked not in ties:
                        covered = set().union(*(plan.features[x] for x in [*fixed, *picked]))
                        best = -1
                        for v in eligible:
                            if v in picked:
                                continue
                            gain = sum(item[0] for item in plan.features[v] - covered)
                            if gain > best:
                                ties[picked] = [v]
                                best = gain
                            elif gain == best:
                                ties[picked].append(v)
                    winner = min(ties[picked], key=lambda v: (indices[v] - origin) % len(plan.domain))
                    picked = picked.union([winner])
                    candidate[i] = winner
                value = plan.score(candidate)
                if value > record:
                    champion, record = candidate, value
    return champion, dict(
        starter=plan.score(starter), optimized=record, evaluated=tested, upper_bound=maximum(plan)
    )


def check(path):
    task = path.stem
    brief = json.loads((path.parent.parent / "cases" / task / "brief.json").read_text())
    fields = [f["values"] for f in brief["fields"]]
    plan = Plan(task, fields)
    starter = plan.greedy([], 8, simple=True)
    optimized, stats = optimize(task, plan, starter)
    extension = plan.greedy(optimized, min(len(plan.domain), 128))
    sealed = json.loads(path.read_text())
    full = [tuple(x) for x in sealed["full"]]
    assert len(full) == len(set(full)) and set(full) <= set(plan.domain)
    for i, j in combinations(range(len(fields)), 2):
        assert len({(x[i], x[j]) for x in full}) == len(fields[i]) * len(fields[j])
    priority = plan.greedy([], 8, pool=set(full))
    assert stats == sealed["objective"] and stats["evaluated"] == 277, (path, stats, sealed["objective"])
    for label, rows in [("G", starter), ("C", optimized), ("P", priority), ("extended", extension)]:
        assert rows == [tuple(x) for x in sealed[label]], (path, label)
    return stats


def run():
    info = {}
    for base, count in [("study", 18), ("study/original", 4)]:
        files = sorted((Path(base) / "controls").glob("*.json"))
        assert len(files) == count
        for path in files:
            info[str(path)] = check(path)
    return dict(domains=len(info), candidates=sum(x["evaluated"] for x in info.values()), objectives=info)


if __name__ == "__main__":
    lock = json.loads(Path("locks/methods.json").read_text())
    assert sha256(Path("verify/design.py").read_bytes()).hexdigest() == lock["verify/design.py"]
    result = run()
    (root / "optimizer.json").write_text(json.dumps(result, indent=2) + "\n")
    print(
        "All control rows, objectives and pair coverage matched.",
        result["domains"],
        "domains,",
        result["candidates"],
        "candidates evaluated.",
    )
