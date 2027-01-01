"""Standalone offline audit. Run from project root via Python 3.12 -B.

No imports from the project. No grading summaries used as inputs. Strict
assertions reject any unsupported edge case rather than silently repairing it.
Use an isolated Python interpreter. Only sibling design.py is added to sys.path.
"""

import hashlib
import json
import sys
from collections import Counter, defaultdict
from datetime import UTC, datetime
from fractions import Fraction
from itertools import combinations
from math import comb
from pathlib import Path

out = Path(__file__).resolve().parent
sys.path.insert(0, str(out))
from design import Plan, digest  # noqa: E402


def unique(pairs):
    assert len(dict(pairs)) == len(pairs)
    return dict(pairs)


def reject(value):
    raise ValueError(value)


def parse(text):
    data = json.loads(text, object_pairs_hook=unique, parse_constant=reject)
    json.dumps(data, ensure_ascii=False, allow_nan=False).encode("utf-8")
    return data


def read(path):
    return parse(Path(path).read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(name, data):
    (out / name).write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


if not __debug__:
    raise RuntimeError("Audit checks require assertions. Do not run with -O.")
base = Path("study")
sub = base / "submissions"
receipts = read(sub / "receipts.json")
sampling = read("locks/sampling.json")
decision = read("study/sampling/decision.json")
trial = {}
# Restrict digests to authorized material. Hash case source bytes only, never run them.
allow = (
    "study/cases/",
    "study/packets/",
    "study/controls/",
    "study/submissions/",
    "study/original/",
    "study/sampling/decision.json",
    "locks/",
    "docs/",
)
for label in ("methods", "submissions"):
    files = read(f"locks/{label}.json")
    checked = {p: h for p, h in files.items() if p.startswith(allow)}
    for p, h in checked.items():
        assert sha(p) == h, p
    trial[label + "_hashes"] = dict(checked=len(checked), manifest=len(files))

slots = [f"{group}{k:02}" for group in "ABC" for k in range(1, 7)]
blinded = {s: f"t{i:02}" for i, s in enumerate(sorted(slots, key=lambda s: digest(["case-03", s])), 1)}
assert blinded == sampling["case_order"]
tasks = sorted(blinded.values())
primary = {}
for group in "ABC":
    subset = [t for s, t in blinded.items() if s.startswith(group)]
    assigned = sorted(subset, key=lambda t: digest(["assignment-03", t]))
    for i, t in enumerate(assigned):
        primary[t] = "claude" if i < 3 else "codex"
assert primary == sampling["primary"]
trial["primary"] = primary
original = sorted(f.stem for f in (base / "original/replay").glob("*.json"))
assert original == sorted(blinded[s] for s in ("A06", "B04", "B05", "C06"))
trial["superseded"] = original


class Case:
    def __init__(self, t, root):
        self.id = t
        folder = root / "cases" / t
        self.meta = read(folder / "metadata.json")
        self.brief = read(folder / "brief.json")
        self.fields = [f["values"] for f in self.brief["fields"]]
        self.plan = Plan(t, self.fields)
        domain = self.plan.domain
        n = self.n = len(domain)
        assert 64 <= n <= 625 and n == self.meta["size"]
        assert 3 <= len(self.fields) <= 4 and all(4 <= len(set(f)) == len(f) <= 6 for f in self.fields)
        obs = read(root / "replay" / (t + ".json"))
        order = list(range(n))
        orders = [order, order[::-1], order[1::2] + order[::2]]
        before = obs["before"]["runs"]
        after = obs["after"]["runs"]
        assert [r["order"] for r in before] == list(map(digest, orders))
        assert [r["order"] for r in after] == [digest(order)]
        assert all(r["values"] == before[0]["values"] for r in before)
        # The replay arrays are already in canonical order, separate from run-order digests.
        self.fixed = dict(zip(domain, after[0]["values"], strict=True))
        old = dict(zip(domain, before[0]["values"], strict=True))
        assert all(isinstance(v, str) for v in [*old.values(), *self.fixed.values()])
        self.hits = {x for x in domain if old[x] != self.fixed[x]}
        assert 0 < len(self.hits) == self.meta["changed"] <= n / 5
        witness = tuple(f.index(a) for f, a in zip(self.fields, self.meta["witness"], strict=True))
        assert old[witness] == self.meta["wrong"] == obs["before"]["single"]
        assert self.fixed[witness] == self.meta["right"] == obs["after"]["single"]
        for j in range(len(self.fields)):
            assert any(self.fixed[x] != self.fixed[x[:j] + (0,) + x[j + 1 :]] for x in domain)
        control = read(root / "controls" / (t + ".json"))
        self.rows = {}
        for k in ("C", "P", "G", "extended", "full"):
            xs = list(map(tuple, control[k]))
            reference = [self.fixed[x] for x in xs]
            key = k + "_expected"
            if k in ("C", "P", "G"):
                assert key in control
            vals = control.get(key, reference)
            assert vals == reference
            assert len(xs) == len(set(xs))
            if k in "CPG":
                assert len(xs) == 8 and vals == [self.fixed[x] for x in xs]
            self.rows[k] = list(zip(xs, vals, strict=True))
        g, c, p, extended, full = [
            [x for x, y in self.rows[k]] for k in ("G", "C", "P", "extended", "full")
        ]
        assert self.plan.greedy([], 8, True) == g
        assert len(set(c) - set(g)) <= 3
        assert self.plan.score(g) == control["objective"]["starter"]
        assert self.plan.score(c) == control["objective"]["optimized"]
        assert control["objective"]["evaluated"] == 277
        assert self.plan.greedy([], 8, pool=set(full)) == p
        assert len(extended) == min(n, 128)
        assert self.plan.greedy(c, len(extended)) == extended
        for i, j in combinations(range(len(self.fields)), 2):
            assert len({(x[i], x[j]) for x in full}) == len(self.fields[i]) * len(self.fields[j])
        self.times = control["ns"]
        self.starter = [[i, list(x), s] for i, (x, s) in enumerate(self.rows["G"], 1)]
        self.edits = {}

    def accept(self, who, kind, req, ans):
        # All sealed packets are complete and valid. Assert each condition explicitly.
        reverse = kind == "reverse"
        draft = kind == "draft"
        expected = dict(id=self.id, **self.brief)
        if not draft:
            expected["starter"] = [[i, x[::-1] if reverse else x, y] for i, x, y in self.starter]
        if reverse:
            expected["fields"] = expected["fields"][::-1]
        assert req == expected, (who, kind, self.id)
        assert set(ans) == {"recall", "rows"} and isinstance(ans["recall"], str)
        rows = ans["rows"]
        assert isinstance(rows, list)
        assert len(rows) == 8 if draft else len(rows) <= 3
        slots = {}
        occupied = set() if draft else {x for x, y in self.rows["G"]}
        for item in rows:
            assert isinstance(item, list) and len(item) == 3
            i, raw, y = item
            assert type(i) is int and i in range(1, 9) and i not in slots
            assert isinstance(raw, list) and all(type(a) is int for a in raw)
            x = tuple(raw[::-1] if reverse else raw)
            assert x in self.fixed and x not in occupied and isinstance(y, str)
            occupied.add(x)
            slots[i] = x, y
        key = who + "-" + kind
        assert key not in self.rows
        self.edits[key] = dict(sorted(slots.items()))
        self.rows[key] = [slots[i] if i in slots else self.rows["G"][i - 1] for i in range(1, 9)]
        if ans["recall"]:
            recall.append([self.id, key, ans["recall"]])

    def grade(self, rows):
        errors = [i for i, (x, y) in enumerate(rows, 1) if self.fixed[x] != y]
        hit = [i for i, (x, y) in enumerate(rows, 1) if x in self.hits]
        good = set(hit) - set(errors)
        return dict(
            common=int(bool(hit)),
            delivered=int(bool(good)),
            complete=int(not errors),
            usable=int(bool(good) and not errors),
            false_failures=len(errors),
            valid=len(rows),
            correct=len(rows) - len(errors),
            hit_rows=len(hit),
            delivered_rows=len(good),
            false_slots=errors,
            hit_slots=hit,
        )


main = {t: Case(t, base) for t in tasks}
old = {t: Case(t, base / "original") for t in original}
assert [t for t in tasks if main[t].meta["impact"] == "high"] == decision["curator_high"]
trial["domain"] = {
    t: dict(size=c.n, changed=len(c.hits), repo=c.meta["repo"], high=c.meta["impact"] == "high")
    for t, c in main.items()
}
trial["vectors"] = sum(c.n for c in main.values())
trial["affected"] = sum(len(c.hits) for c in main.values())
trial["replay_sha256"] = {
    str(f): sha(f) for root in [base, base / "original"] for f in (root / "replay").glob("*.json")
}
assert len(set(c.meta["repo"] for c in main.values())) == 18
recall = []
times = defaultdict(list)
packets = list((base / "packets").glob("*.txt"))
assert len(packets) == 23 and {f.stem for f in sub.glob("*.txt")} == set(receipts) == {
    a + "-" + p.stem for a in ("claude", "codex") for p in packets
}
intervals = []
for key, r in receipts.items():
    author, packet = key.split("-", 1)
    mode = packet.split("-")[0]
    file = base / "packets" / (packet + ".txt")
    response = sub / (key + ".txt")
    assert r["status"] == "returned" and r["request"] == sha(file) and r["reply"] == sha(response)
    start, end = (datetime.fromisoformat(r[k]) for k in ("start", "end"))
    assert start.tzinfo and end.tzinfo and start < end and r["elapsed_ns"] > 0
    intervals.append((start, end))
    batch = parse(file.read_text().splitlines()[-1])
    obj = read(response)
    assert len(batch) == {"edit": 1, "draft": 9, "reverse": 9, "original": 4}[mode]
    assert sorted(obj) == sorted(t["id"] for t in batch)
    for req in batch:
        t = req["id"]
        case = old[t] if mode == "original" else main[t]
        case.accept(author, "edit" if mode == "original" else mode, req, obj[t])
    times[author + "-" + mode].append(r)
    times[mode].append(r)
    if mode == "edit" and primary[t] == author:
        times["primary"].append(r)
intervals.sort()
assert len(intervals) == 46 and all(
    a[1] <= b[0] for a, b in zip(intervals[:-1], intervals[1:], strict=True)
)
trial["recall"] = recall
trial["timing"] = {
    k: dict(
        start=min(r["start"] for r in rs),
        end=max(r["end"] for r in rs),
        calls=len(rs),
        elapsed_ns=sum(r["elapsed_ns"] for r in rs),
    )
    for k, rs in times.items()
}
trial["control_time_ns"] = {k: sum(c.times[k] for c in main.values()) for k in main[tasks[0]].times}
for t, c in list(main.items()) + list(old.items()):
    for symbol, k in [("A", "edit"), ("D", "draft"), ("R", "reverse")]:
        if c is old.get(t) and symbol != "A":
            continue
        key = primary[t] + "-" + k
        c.rows[symbol] = c.rows[key]
        c.edits[symbol] = c.edits[key]
    c.rows["enumerate"] = list(c.fixed.items())
    for n in (12, 16, 24, 32, 48, 64, 128):
        c.rows["C" + str(n)] = c.rows["extended"][:n]

keys = [
    "G",
    "C",
    "P",
    "full",
    "A",
    "D",
    "R",
    "claude-edit",
    "codex-edit",
    "claude-draft",
    "codex-draft",
    "claude-reverse",
    "codex-reverse",
    "C12",
    "C16",
    "C24",
    "C32",
    "C48",
    "C64",
    "C128",
    "enumerate",
]
earlier = {**main, **old}
oldkeys = ["G", "C", "P", "full", "A", "claude-edit", "codex-edit"]
metrics = [
    "common",
    "delivered",
    "complete",
    "usable",
    "false_failures",
    "valid",
    "correct",
    "hit_rows",
    "delivered_rows",
]


def grades(panel, arms):
    return {t: {k: c.grade(c.rows[k]) for k in arms} for t, c in panel.items()}


def count(scores, group, k):
    return {m: sum(scores[t][k][m] for t in group) for m in metrics}


def contrast(scores, group, a="A", b="C", criterion="common"):
    delta = {t: scores[t][a][criterion] - scores[t][b][criterion] for t in sorted(group)}
    gains = [t for t, v in delta.items() if v > 0]
    losses = [t for t, v in delta.items() if v < 0]
    n = len(delta)
    return dict(
        n=n,
        a=sum(scores[t][a][criterion] for t in group),
        b=sum(scores[t][b][criterion] for t in group),
        gains=gains,
        losses=losses,
        ties=n - len(gains) - len(losses),
        net=sum(delta.values()),
        delta_pp=100 * sum(delta.values()) / n,
    )


def paired(comp):
    w, losses = len(comp["gains"]), len(comp["losses"])
    n = comp["n"]
    prob = min(
        1, Fraction(2 * sum(comb(w + losses, j) for j in range(min(w, losses) + 1)), 2 ** (w + losses))
    )
    # Exact count of ordered resamples containing i gains and j losses.
    mass = Counter()
    for i in range(n + 1):
        for j in range(n - i + 1):
            mass[i - j] += (
                comb(n, i) * comb(n - i, j) * w**i * losses**j * (n - w - losses) ** (n - i - j)
            )
    assert sum(mass.values()) == n**n
    quantiles = [
        next(x for x in sorted(mass) if sum(mass[z] for z in mass if z <= x) * 40 >= r * n**n)
        for r in [1, 39]
    ]
    return dict(mcnemar_p=float(prob), bootstrap_pp=[100 * q / n for q in quantiles])


matrix = grades(main, keys)
oldmatrix = grades(earlier, oldkeys)
trial["summary"] = {k: count(matrix, tasks, k) for k in keys}
trial["initial_panel"] = {k: count(oldmatrix, tasks, k) for k in oldkeys}
trial["initial_contrast"] = {m: contrast(oldmatrix, tasks, criterion=m) for m in metrics[:4]}
trial["superseded_only"] = {k: count(oldmatrix, original, k) for k in oldkeys}
trial["primary_contrasts"] = {m: contrast(matrix, tasks, criterion=m) for m in metrics[:4]}
trial["inference"] = paired(trial["primary_contrasts"]["common"])
trial["sensitivity"] = {
    s: {m: contrast(matrix, decision[s], criterion=m) for m in metrics[:4]}
    for s in ["audit", "strict", "without_credited_models", "curator_high", "reader_high"]
}
trial["vs_starter"] = {
    k: contrast(matrix, tasks, k, "G") for k in ["A", "C", "R", "D", "P", "claude-edit", "codex-edit"]
}
owners = defaultdict(list)
for t, c in main.items():
    owners[c.meta["repo"].split("/")[0]].append(t)
trial["owner_effect_pp"] = sum(contrast(matrix, g)["delta_pp"] for g in owners.values()) / len(owners)
trial["owners"] = len(owners)
trial["leave_group_out"] = {
    k: contrast(matrix, set(tasks) - set(v)) for k, v in owners.items() if len(v) > 1
}
trial["removed"] = {}
for k in ("A", "C", "claude-edit", "codex-edit", "R"):
    drops = {}
    for t, c in main.items():
        lost = ({x for x, y in c.rows["G"]} - {x for x, y in c.rows[k]}) & c.hits
        if lost:
            drops[t] = sorted(lost)
    trial["removed"][k] = drops
trial["replacements"] = {
    k: {t: len({x for x, y in c.rows[k]} - {x for x, y in c.rows["G"]}) for t, c in main.items()}
    for k in ("A", "C", "claude-edit", "codex-edit", "R", "claude-reverse", "codex-reverse")
}


def random_edits(k):
    distribution = [Fraction(1)]
    for t, c in main.items():
        d = trial["replacements"][k][t]
        h = len(c.hits & {x for x, y in c.rows["G"]})
        miss = Fraction(comb(8 - h, d - h), comb(8, d)) if d >= h else 0
        miss *= Fraction(comb(c.n - 8 - len(c.hits) + h, d), comb(c.n - 8, d))
        distribution = [
            p * miss + q * (1 - miss) for p, q in zip(distribution + [0], [0] + distribution, strict=True)
        ]
    assert sum(distribution) == 1
    return dict(
        mean=float(sum(i * p for i, p in enumerate(distribution))),
        at_least_observed=float(sum(distribution[trial["summary"][k]["common"] :])),
        distribution=list(map(float, distribution)),
    )


trial["random_edits"] = {k: random_edits(k) for k in trial["replacements"]}
trial["append"] = {}
for b in ("G", "C"):
    detail = {}
    expected = 0
    for t, c in main.items():
        start = c.rows[b]
        seen = [x for x, y in start]
        extra = [(x, y) for x, y in c.edits["A"].values() if x not in seen]
        k = len(extra)
        matched = c.plan.greedy(seen, 8 + k)[8:]
        assert len(matched) == k
        detail[t] = dict(
            base=c.grade(start),
            additions=extra,
            greedy=matched,
            assistant=c.grade(start + extra),
            conventional=c.grade(start + [(x, c.fixed[x]) for x in matched]),
        )
        expected += (
            1 if set(seen) & c.hits else 1 - Fraction(comb(c.n - 8 - len(c.hits), k), comb(c.n - 8, k))
        )
    trial["append"][b] = dict(
        added=sum(len(r["additions"]) for r in detail.values()),
        random_expected=float(expected),
        **{
            k: dict(
                **count(detail, tasks, k),
                rescued=contrast(detail, tasks, k, "base")["gains"],
                delivered_rescued=contrast(detail, tasks, k, "base", "delivered")["gains"],
            )
            for k in ["assistant", "conventional"]
        },
    )
    save("append-" + b + ".json", detail)
save("main-grades.json", matrix)
save("initial-grades.json", oldmatrix)
save("row-reconstruction.json", {t: {k: c.rows[k] for k in keys[:13]} for t, c in main.items()})
trial["audit_time_utc"] = datetime.now(UTC).isoformat()
save("independent.json", trial)
for field in (
    "summary",
    "primary_contrasts",
    "inference",
    "sensitivity",
    "append",
    "initial_panel",
    "timing",
):
    print(field, trial[field])
