"""Additional matched budgets and sensitivity checks. See docs/addition.md.

Run from the repository root. Writes JSON to stdout and never alters a receipt.
"""

from collections import Counter, defaultdict
from math import comb
from statistics import mean, median

from verify import metrics, trial
from verify.author import automatic
from verify.data import BUDGET, canonical, case_path, read, require, row
from verify.design import Design
from verify.targets import tables

ENDPOINTS = ("selection", "delivered", "usable_hit")


def add_tests(brief, code, tests, base, earlier, later):
    """Keep the base. Append only valid assistant replacements outside both G and base."""
    starter = {tuple(r["x"]) for r in tests["G"]}
    points = [tuple(r["x"]) for r in tests[base]]
    additions = [
        r
        for r in sorted(tests["A"], key=lambda r: r["slot"])
        if tuple(r["x"]) not in starter and tuple(r["x"]) not in points
    ]
    size = BUDGET + len(additions)
    hybrid = tests[base] + [row(i, r["x"], r["expect"]) for i, r in enumerate(additions, BUDGET + 1)]
    design = Design(brief, code)
    extended = design.extend(points, size, full=True)
    if base == "C":
        require(
            [list(t) for t in extended] == [r["x"] for r in tests["extended"][:size]],
            "greedy extension differs from frozen curve",
        )
    greedy = automatic(extended, later)
    # A stricter, post-outcome sensitivity check also disallows displaced G
    # inputs for the conventional and random extensions (see docs/challenges.md).
    pool = set(later) - set(points) - starter
    restricted = design.extend(points, size, pool, full=True)
    eligible_faults = sum(earlier[x] != later[x] for x in pool)
    restricted_miss = comb(len(pool) - eligible_faults, len(additions)) / comb(len(pool), len(additions))
    fixed = metrics.score(tests[base], earlier, later)
    combined = metrics.score(hybrid, earlier, later, budget=size)
    compare = metrics.score(greedy, earlier, later, budget=size)
    available = len(later) - BUDGET
    wrong = sum(earlier[x] != later[x] for x in later if x not in points)
    miss = comb(available - wrong, len(additions)) / comb(available, len(additions))
    return {
        "added": len(additions),
        "extra": additions,
        "greedy_extra": greedy[BUDGET:],
        "chance": 1.0 if fixed["selection"] else 1.0 - miss,
        "restricted_chance": 1.0 if fixed["selection"] else 1.0 - restricted_miss,
        "restricted": metrics.score(automatic(restricted, later), earlier, later, budget=size),
        "base": fixed,
        "hybrid": combined,
        "greedy": compare,
    }


def append_results(records):
    alternatives = ("greedy", "hybrid", "restricted")
    out = {k: metrics.summarize([v[k] for v in records.values()]) for k in ("base", *alternatives)}
    out["additions"] = sum(r["added"] for r in records.values())
    out["uniform_expected"] = sum(r["chance"] for r in records.values())
    out["restricted_expected"] = sum(r["restricted_chance"] for r in records.values())
    for key in alternatives:
        out[key]["rescued"] = {
            end: [i for i, r in records.items() if r[key][end] and not r["base"][end]]
            for end in ENDPOINTS
        }
        out[key]["new_false"] = [
            i for i, r in records.items() if set(r[key]["false_slots"]) - set(r["base"]["false_slots"])
        ]
    return {"totals": out, "cases": records}


def named_pairs(cases, left="A", right="C"):
    result = {}
    for end in ENDPOINTS:

        def ids(a, b, end=end):
            return [
                c["id"] for c in cases if c["scores"][left][end] == a and c["scores"][right][end] == b
            ]

        up, down = ids(1, 0), ids(0, 1)
        result[end] = {"gain": up, "loss": down, "both": ids(1, 1), "neither": ids(0, 0)}
    return {
        "n": len(cases),
        "left": metrics.summarize([c["scores"][left] for c in cases]),
        "right": metrics.summarize([c["scores"][right] for c in cases]),
        "pairs": result,
    }


def sensitivities(cases, root):
    definition = read(root / "sampling/decision.json")
    groups = {
        name: set(definition[name])
        for name in ("strict", "audit", "without_credited_models", "curator_high", "reader_high")
    }
    by_owner = defaultdict(list)
    unrecognized = set()
    for case in cases:
        key = case["id"]
        repo = read(case_path(root, key) / "metadata.json")["repo"]
        by_owner[repo.split("/")[0].casefold()].append(case)
        if not case["actions"]["A"].get("recall", "").strip():
            unrecognized.add(key)
    every = {c["id"] for c in cases}
    groups["no_primary_recall"] = unrecognized
    for owner, members in sorted(by_owner.items()):
        if len(members) > 1:
            groups["without_" + owner] = every - {c["id"] for c in members}
    valid = {g: named_pairs([c for c in cases if c["id"] in ids]) for g, ids in groups.items()}
    avg = {
        end: mean(
            mean(c["scores"]["A"][end] - c["scores"]["C"][end] for c in members)
            for members in by_owner.values()
        )
        for end in ENDPOINTS
    }
    return {
        "by_subset": valid,
        "equal_owner": avg,
        "owners": {k: [c["id"] for c in v] for k, v in by_owner.items()},
        "change_from_G": {k: named_pairs(cases, k, "G") for k in ("A", "C", "R", "D")},
        "reverse_vs_primary": named_pairs(cases, "R", "A"),
        "individual": {
            k: named_pairs(cases, k, "C") for k in ("claude.edit", "codex.edit", "D", "R", "P")
        },
    }


def time_summary(ns):
    if not ns:
        return {"n": 0, "seconds": None}
    return {
        "n": len(ns),
        "seconds": sum(ns) / 1e9,
        "median_s": median(ns) / 1e9,
        "min_s": min(ns) / 1e9,
        "max_s": max(ns) / 1e9,
    }


def resources(cases, root):
    authors = read(root / "submissions/receipts.json")
    arms = {
        name: time_summary([v["elapsed_ns"] for k, v in authors.items() if k.startswith(name + "-")])
        for name in (
            "codex-edit",
            "claude-edit",
            "codex-draft",
            "claude-draft",
            "claude-reverse",
            "codex-reverse",
        )
    }
    arms["A"] = time_summary([authors[c["primary"] + "-edit-" + c["id"]]["elapsed_ns"] for c in cases])
    controls = [read(root / "controls" / (c["id"] + ".json")) for c in cases]
    parts = [a["ns"] for a in controls]
    arms.update({k: time_summary([p[k] for p in parts]) for k in parts[0]})
    return {
        "durations": arms,
        "delivery": dict(Counter(r["status"] for r in authors.values())),
        "full_size": [len(r["full"]) for r in controls],
        "all_tests": {str(n): sum(min(n, c["count"]) for c in cases) for n in trial.CURVE},
        "C_edits": [sum(g != c for g, c in zip(a["G"], a["C"], strict=True)) for a in controls],
    }


def replacements(cases, all_tests):
    out = {}
    for name in cases[0]["actions"]:
        replaced = []
        removed = []
        new_hits = []
        rows = []
        errors = Counter()
        for c in cases:
            key = c["id"]
            tests = all_tests[key][1]
            summary = c["actions"][name]
            errors.update(summary["errors"])
            starter = {tuple(r["x"]) for r in tests["G"]}
            added = [r for r in tests[name] if tuple(r["x"]) not in starter]
            replaced.append(len(added))
            selected = c["scores"][name]
            base = c["scores"]["G"]
            surviving = {tuple(r["x"]) for r in tests[name]}
            for r in tests["G"]:
                if r["slot"] in base["selected_slots"] and tuple(r["x"]) not in surviving:
                    removed.append([key, r["slot"]])
            for r in added:
                rows.append((key, r["slot"], r["slot"] in selected["false_slots"]))
                if r["slot"] in selected["hit_slots"]:
                    new_hits.append([key, r["slot"]])
        out[name] = {
            "outside_starter": sum(replaced),
            "nonstarter_by_case": replaced,
            "attempted": sum(c["actions"][name]["attempted"] for c in cases),
            "used": sum(c["actions"][name]["used"] for c in cases),
            "wrong_nonstarter": sum(r[2] for r in rows),
            "removed_starter_hits": removed,
            "novel_delivered_rows": new_hits,
            "errors": dict(errors),
            "recall": [
                [c["id"], c["actions"][name]["recall"]]
                for c in cases
                if c["actions"][name]["recall"].strip()
            ],
        }
    return out


def report(root=trial.ROOT):
    cases = read(root / "authoring.json")["cases"]
    require(cases == trial.observations(root), "input comparison changed")
    suites = trial.suites(root)
    added = {"G": {}, "C": {}}
    for code, (brief, tests, _, _) in suites.items():
        earlier, later = tables(case_path(root, code), read(root / "replay" / (code + ".json")))
        for base, results in added.items():
            results[code] = add_tests(brief, code, tests, base, earlier, later)
    return {
        "sensitivity": sensitivities(cases, root),
        "time": resources(cases, root),
        "edits": replacements(cases, suites),
        "append": {k: append_results(v) for k, v in added.items()},
    }


if __name__ == "__main__":
    print(canonical(report()).decode())
