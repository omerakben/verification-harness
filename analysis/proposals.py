"""Post-disclosure reuse of draft rows. See docs/proposal-question.md."""

from fractions import Fraction
from itertools import combinations

from verify import trial
from verify.author import automatic
from verify.data import BUDGET, canonical, case_path, read, require, row
from verify.design import Design
from verify.metrics import score
from verify.targets import tables

from .challenges import independent

SOURCES = ("D", "claude.draft", "codex.draft", "relation")
CAPS = (1, 2, 3)


def novel(starter, candidates):
    """Filter by input alone. Numbered slots preserve the submitted order."""
    used = {tuple(r["x"]) for r in starter}
    require(len({tuple(r["x"]) for r in candidates}) == len(candidates), "nonunique candidates")
    ranked = sorted(candidates, key=lambda r: r["slot"])
    return [r for r in ranked if tuple(r["x"]) not in used]


def evaluate(base, extra, old, new):
    merged = base + [row(i, r["x"], r["expect"]) for i, r in enumerate(extra, len(base) + 1)]
    grade = score(merged, old, new, budget=len(merged))
    return {
        "added_slots": [r["slot"] for r in extra],
        "delivered": grade["delivered"],
        "false": len(grade["false_slots"]),
    }


def subsets(base, choices, k, old, new):
    """All subsets of up to eight candidates. An empty pool yields one empty subset."""
    require(0 <= k <= len(choices) <= BUDGET, "invalid draw")
    outcomes = [evaluate(base, subset, old, new) for subset in combinations(choices, k)]
    return {
        "subsets": len(outcomes),
        "detected": sum(r["delivered"] for r in outcomes),
        "false": sum(r["false"] for r in outcomes),
    }


def project(code, brief, tests, old, new):
    base = tests["G"]
    inputs = [tuple(r["x"]) for r in base]
    require(len(base) == BUDGET, "starter size")
    before = score(base, old, new)
    require(before["complete"] == 1, "expected an exact starter")
    pools = {key: novel(base, tests[key]) for key in (*SOURCES, "A")}
    target = min(len(new), BUDGET + max(CAPS))
    extension = Design(brief, code).extend(inputs, target, full=True)
    conventional = automatic(extension, new)[BUDGET:]
    cases = {}
    for source in SOURCES:
        candidates = pools[source]
        caps = {str(n): n for n in CAPS}
        if source == "D":
            caps["matched"] = len(pools["A"])
        for label, limit in caps.items():
            k = min(len(candidates), limit, len(conventional))
            item = {
                "k": k,
                "starter": before["delivered"],
                "first": evaluate(base, candidates[:k], old, new),
                "greedy": evaluate(base, conventional[:k], old, new),
                "draw": subsets(base, candidates, k, old, new),
            }
            if label == "matched":
                item["edits"] = evaluate(base, pools["A"][:k], old, new)
            cases[source + "/" + label] = item
    return {"pools": pools, "greedy": conventional, "comparisons": cases}


def summary(records):
    results = {}
    for label in next(iter(records.values()))["comparisons"]:
        items = {c: data["comparisons"][label] for c, data in records.items()}
        draws = [r["draw"] for r in items.values()]
        extra = sum(r["k"] for r in items.values())
        block = {
            "checks": len(items) * BUDGET + extra,
            "added": extra,
            "starter": sum(r["starter"] for r in items.values()),
            "draw": {
                "minimum": sum(r["detected"] == r["subsets"] for r in draws),
                "maximum": sum(r["detected"] > 0 for r in draws),
                "expected": float(sum(Fraction(r["detected"], r["subsets"]) for r in draws)),
                "expected_false": float(sum(Fraction(r["false"], r["subsets"]) for r in draws)),
            },
        }
        for method in ("first", "greedy", "edits"):
            if method == "edits" and not label.endswith("/matched"):
                continue
            block[method] = {
                "delivered": sum(r[method]["delivered"] for r in items.values()),
                "false": sum(r[method]["false"] for r in items.values()),
                "recovered": [c for c, r in items.items() if r[method]["delivered"] and not r["starter"]],
            }
        results[label] = block
    return results


def report():
    root = trial.ROOT
    extra = independent(root, read(root / "authoring.json")["cases"])
    data = {}
    for code, (brief, tests, reference, _) in trial.suites(root).items():
        original, repaired = tables(case_path(root, code), read(root / "replay" / (code + ".json")))
        require(reference == repaired, "reference drift")
        candidates = {**tests, "relation": extra["cases"][code]["rows"]}
        data[code] = project(code, brief, candidates, original, repaired)
    return {"summary": summary(data), "projects": data}


if __name__ == "__main__":
    print(canonical(report()).decode())
