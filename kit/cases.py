"""Validate frozen, coordinator-only observations and construct shared controls."""

from dataclasses import dataclass
from pathlib import Path

from verify.author import automatic
from verify.data import (
    BUDGET,
    EDITS,
    Suite,
    Table,
    domain,
    labels,
    live_dimensions,
    proper,
    read,
    require,
    row,
    stable,
    text,
    validate,
)
from verify.design import Design
from verify.example import BRIEF as PRACTICE
from verify.example import rule as practice_rule

from . import VERSION

N = 6


@dataclass(frozen=True)
class Case:
    brief: dict
    impact: str
    old: Table
    new: Table
    starter: Suite
    optimizer: Suite
    suggestions: Suite


def _table(grid, results):
    require(
        type(results) is list and len(results) == len(grid) and all(text(y) for y in results),
        "one exact string per domain point required",
    )
    return dict(zip(grid, results, strict=True))


def _design(brief):
    # Tie breaks may depend on the masked brief, never on the answer or the assignment.
    return Design(brief, stable("pilot-starter-v1", brief))


def starter(source):
    """Generate the only information an isolated suggestion provider should see."""
    require(type(source) is dict and set(source) == {"brief", "oracle"}, "starter input")
    design = _design(source["brief"])
    oracle = _table(design.grid, source["oracle"])
    require(live_dimensions(oracle, design.dims), "inactive field")
    return {"brief": source["brief"], "rows": automatic(design.starter(), oracle)}


def _case(raw):
    require(
        type(raw) is dict
        and set(raw) == {"project", "impact", "brief", "oracle", "affected", "repaired", "suggestions"},
        "case fields",
    )
    require(text(raw["project"], 128) and raw["project"].strip(), "missing project code")
    require(raw["impact"] in ("high", "standard"), "impact")
    brief = raw["brief"]
    design = _design(brief)
    oracle = _table(design.grid, raw["oracle"])
    require(live_dimensions(oracle, design.dims), "inactive field")
    require(_table(design.grid, raw["repaired"]) == oracle, "repair disagrees with oracle")
    runs = raw["affected"]
    require(type(runs) is list and len(runs) == 3, "three affected runs required")
    old = _table(design.grid, runs[0])
    require(all(_table(design.grid, r) == old for r in runs[1:]), "unstable affected output")
    require(0 < 5 * sum(old[x] != y for x, y in oracle.items()) <= len(old), "changed fraction")
    base = design.starter()
    suggestions = raw["suggestions"]
    require(
        type(suggestions) is list
        and len(suggestions) <= EDITS
        and all(proper(r, design.dims) for r in suggestions)
        and len({r["slot"] for r in suggestions}) == len(suggestions)
        and len(set(base) | {tuple(r["x"]) for r in suggestions}) == BUDGET + len(suggestions),
        "invalid proposal or reused input",
    )
    optimized, _ = design.optimize(base)
    return Case(
        brief,
        raw["impact"],
        old,
        oracle,
        automatic(base, oracle),
        automatic(optimized, oracle),
        sorted(suggestions, key=lambda r: r["slot"]),
    )


def behavior_id(brief, table):
    """Ignore descriptions, field names and within-field order when detecting reuse."""
    return stable("behavior-v1", sorted((labels(brief, x), y) for x, y in table.items()))


def load_cases(source, rehearsal):
    require(
        type(source) is dict
        and set(source) == {"version", "fresh", "cases"}
        and type(source["version"]) is int
        and source["version"] == VERSION
        and source["fresh"] is (not rehearsal)
        and type(source["cases"]) is list
        and len(source["cases"]) == N,
        "expected six cases and an explicit freshness declaration",
    )
    cases = [_case(item) for item in source["cases"]]
    fingerprints = {behavior_id(c.brief, c.new) for c in cases}
    require(
        len({r["project"].strip().casefold() for r in source["cases"]}) == N
        and len(fingerprints) == N
        and len({stable(c.brief["fields"], c.brief["rule"]) for c in cases}) == N,
        "repeated project or contract",
    )
    if not rehearsal:
        exercises = [*_examples(), (PRACTICE, lambda *v: practice_rule(v))]
        practice = {stable(b["fields"], b["rule"]) for b, _ in exercises}
        known = {behavior_id(b, _example_table(b, fn)) for b, fn in exercises}
        require(
            not fingerprints.intersection(known)
            and all(stable(c.brief["fields"], c.brief["rule"]) not in practice for c in cases),
            "a rehearsal or practice case cannot be used for enrollment",
        )
        retired = read(Path(__file__).with_name("retired.json"))
        require(
            not fingerprints.intersection(retired.values()), "a retired study case cannot be enrolled"
        )
    return cases


def _examples():
    """Six invented exercises and an unrelated calibration contract."""
    digits = list("0123")
    letters = list("ABCD")
    yield (
        _brief(
            "Counter labels",
            "Write the zone, a hyphen and the sum of both counts in ordinary decimal.",
            zone=letters,
            blue=digits,
            amber=list("01234"),
        ),
        lambda a, b, c: f"{a}-{int(b) + int(c)}",
    )
    yield (
        _brief(
            "Index tabs",
            "Join the color, one space, the drawer and the mark, preserving all other spaces.",
            drawer=["low", "mid", "top", "far"],
            color=["red", "blue", "gold", "pink"],
            mark=["", " ", "!", "✓"],
        ),
        lambda a, b, c: f"{b} {a}{c}",
    )
    yield (
        _brief(
            "Reel notes",
            "Write the uppercase band, a hash sign and the decimal product of width and height.",
            band=list("abcde"),
            width=digits,
            height=list("1234"),
        ),
        lambda a, b, c: f"{a.upper()}#{int(b) * int(c)}",
    )
    yield (
        _brief(
            "Signal stamps",
            "Join the flag, desk and region in that order with no separators.",
            region=list("QRSTU"),
            desk=list("012345"),
            flag=[".", "/", "?", "!"],
        ),
        lambda a, b, c: c + b + a,
    )
    yield (
        _brief(
            "Stock movement",
            "Join the bin, the decimal difference (arrivals minus departures) and the unit. "
            "Use no separators, no plus sign and no leading zeroes. Write zero as 0.",
            bin=letters,
            arrivals=digits,
            departures=list("01234"),
            unit=list("kmpt"),
        ),
        lambda a, b, c, d: f"{a}{int(b) - int(c)}{d}",
    )
    yield (
        _brief(
            "Tape lengths",
            "Return the total number of characters in the three pieces as a decimal string. "
            "Spaces count.",
            start=["", "a", "ab", "abc"],
            middle=[" ", "_", "  ", " -- "],
            end=["Q", "QQ", "R", "XYZ"],
        ),
        lambda a, b, c: str(len(a + b + c)),
    )
    yield (
        _brief(
            "Crate tags",
            "Join the rack, a slash, the shelf, a slash and the section in that order.",
            rack=list("WXYZ"),
            shelf=list("1234"),
            section=list("abcd"),
        ),
        lambda a, b, c: f"{a}/{b}/{c}",
    )


def _brief(title, rule, **fields):
    return {
        "title": title,
        "rule": rule,
        "fields": [{"name": k, "values": v} for k, v in fields.items()],
    }


def _example_table(brief, fn):
    return {x: fn(*labels(brief, x)) for x in domain(validate(brief))}


def rehearsal_cases():
    examples = []
    for j, (brief, fn) in enumerate(list(_examples())[:N]):
        table = _example_table(brief, fn)
        baseline = _design(brief).starter()
        choices = [x for x in table if x not in baseline]
        proposals = [
            row(2, choices[0], table[choices[0]]),
            row(5, choices[1], table[choices[1]] + ("!" if j % 2 else "")),
        ]
        old = ["?" + y if x[0] == j % 4 and x[1] == 0 else y for x, y in table.items()]
        examples.append(
            {
                "project": f"exercise-{j}",
                "impact": "high" if j % 2 else "standard",
                "brief": brief,
                "oracle": list(table.values()),
                "affected": [old.copy() for _ in range(3)],
                "repaired": list(table.values()),
                "suggestions": proposals,
            }
        )
    return {"version": VERSION, "fresh": False, "cases": examples}


def calibration():
    brief, fn = list(_examples())[-1]
    table = _example_table(brief, fn)
    suite = automatic(_design(brief).starter(), table)
    # Use a plausible neighbor without giving away the fault via duplicate labels.
    original = suite[0]["x"]
    used = {r["expect"] for r in suite}
    suite[0]["expect"] = next(
        value
        for x, value in table.items()
        if value not in used and sum(a != b for a, b in zip(original, x, strict=True)) == 1
    )
    return Case(brief, "standard", table, table, suite, [], [])
