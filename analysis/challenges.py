"""Post-outcome diagnostics described in docs/challenges.md. No model calls."""

from collections import Counter
from itertools import chain, combinations, product
from math import comb, prod
from pathlib import Path

from verify import trial
from verify.author import automatic
from verify.data import canonical, case_path, digest, legal, read, require, row, shape, text
from verify.metrics import distribution, score, summarize
from verify.targets import tables

CONTROL = "602c4b935b5cae67940f1c75cff68e3f5c5834a83698f40f8ed03b204c77b131"


def recombinations(cases):
    slots = trial.lock()["case_order"]
    blocks = [
        combinations([code for slot, code in slots.items() if slot[0] == group], 3) for group in "ABC"
    ]
    totals = {mode: Counter() for mode in ("edit", "draft", "reverse")}
    for partition in product(*blocks):
        selected = set(chain.from_iterable(partition))
        for mode, counts in totals.items():
            n = sum(
                case["scores"][("claude" if case["id"] in selected else "codex") + "." + mode][
                    "delivered"
                ]
                for case in cases
            )
            counts[n] += 1
    require(all(sum(c.values()) == 8000 for c in totals.values()), "assignment count")
    return {k: {str(n): v for n, v in sorted(t.items())} for k, t in totals.items()}


def uniform(cases, size):
    rates = [1 - comb(c["count"] - c["changed"], size) / comb(c["count"], size) for c in cases]
    mass = distribution(rates)
    return {
        "expected": sum(rates),
        "perfect": prod(rates),
        "at_least": [sum(mass[n:]) for n in range(len(mass))],
        "mass": mass,
    }


def independent(root, cases):
    path = Path(__file__).with_name("independent") / "control.py"
    require(digest(path.read_bytes()) == CONTROL, "additional input design drift")
    from .independent.control import choose

    submitted = {}
    for case in cases:
        code = case["id"]
        folder = case_path(root, code)
        brief = read(folder / "brief.json")
        rows = choose([f["values"] for f in brief["fields"]])
        require(len(rows) == 8 and all(legal(list(r), shape(brief)) for r in rows), "invalid point")
        old, new = tables(folder, read(root / "replay" / (code + ".json")))
        suite = automatic(rows, new)
        submitted[code] = {"rows": suite, "score": score(suite, old, new)}
    return {"totals": summarize([r["score"] for r in submitted.values()]), "cases": submitted}


def cue_probe(root, cases):
    """Score only the reader given anonymous briefs and no study documents."""
    path = Path(__file__).with_name("probes") / "brief.json"
    require(
        digest(path.read_bytes()) == "174acff62429ecad9a8de081fba989b6f92558bdcf30d6abbde7634e12536db0",
        "cue probe changed",
    )
    guesses = read(path)
    require(set(guesses) == {case["id"] for case in cases}, "guess count")
    records = {}
    for code, guess in guesses.items():
        folder = case_path(root, code)
        brief = read(folder / "brief.json")
        x, y = guess["x"], guess["expect"]
        require(legal(x, shape(brief)) and text(y), "bad guess")
        old, new = tables(folder, read(root / "replay" / (code + ".json")))
        records[code] = score([row(1, x, y)], old, new, budget=1)
    return {"scores": records, "totals": summarize(list(records.values()))}


def report(root=trial.ROOT):
    cases = read(root / "authoring.json")["cases"]
    return {
        "assignment_counts": recombinations(cases),
        "uniform_eight": uniform(cases, 8),
        "uniform_one": uniform(cases, 1),
        "relations": independent(root, cases),
        "one_point": cue_probe(root, cases),
    }


if __name__ == "__main__":
    print(canonical(report()).decode())
