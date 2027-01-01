"""Compare frozen estimates with both released summaries. No project imports."""

import json
from collections import Counter
from hashlib import sha256
from math import comb, isclose
from pathlib import Path

if not __debug__:
    raise RuntimeError("Audit checks require assertions. Do not run with -O.")

root = Path(__file__).resolve().parent


def read(path):
    return json.loads(Path(path).read_text())


checks = Counter()
problems = []
for name, digest in read(root / "frozen.json").items():
    assert sha256((root / name).read_bytes()).hexdigest() == digest, name
ind = read(root / "independent.json")
main = read(root / "main-grades.json")
old = read(root / "initial-grades.json")
actual = read("study/authoring.json")
initial = read("study/original.json")


def compare(path, actual, expected):
    if isinstance(expected, dict) and isinstance(actual, dict):
        if set(expected) != set(actual):
            problems.append([path, "different keys", sorted(set(expected) ^ set(actual))])
        for k in expected.keys() & actual.keys():
            compare(path + "/" + k, actual[k], expected[k])
        if expected:
            return
    if (
        isinstance(expected, list)
        and isinstance(actual, list)
        and len(actual) == len(expected)
        and expected
    ):
        for i, (av, ev) in enumerate(zip(actual, expected, strict=True)):
            compare(path + "/" + str(i), av, ev)
        return
    checks[path.split("/")[0]] += 1
    if isinstance(expected, float) and isinstance(actual, (float, int)):
        same = isclose(actual, expected, abs_tol=1e-14, rel_tol=1e-12)
    else:
        same = type(actual) is type(expected) and actual == expected
    if not same:
        problems.append([path, actual, expected])


def score(row):
    return dict(
        complete=row["complete"],
        correct=row["correct"],
        delivered=row["delivered"],
        false_slots=row["false_slots"],
        hit_slots=sorted(set(row["hit_slots"]) - set(row["false_slots"])),
        missing=0,
        selected_slots=row["hit_slots"],
        selection=row["common"],
        usable_hit=row["usable"],
        valid=row["valid"],
    )


def arm(k):
    return "C128" if k == "extended" else k.replace(".", "-")


def contrast(c):
    a, b, n = c["a"], c["b"], c["n"]
    gains, losses = len(c["gains"]), len(c["losses"])
    discord = gains + losses
    p = min(1.0, 2 * sum(comb(discord, k) for k in range(min(gains, losses) + 1)) / 2**discord)
    # Integer quantile calculation for the initial and final panel contrasts.
    mass = Counter({0: 1})
    for _ in range(n):
        updated = Counter()
        for delta, count in mass.items():
            for value, freq in [(-1, losses), (0, n - discord), (1, gains)]:
                updated[delta + value] += count * freq
        mass = updated
    interval = [
        next(d for d in sorted(mass) if 40 * sum(mass[k] for k in mass if k <= d) >= q * n**n) / n
        for q in [1, 39]
    ]
    return dict(
        a=a,
        c=b,
        n=n,
        gain=gains,
        loss=losses,
        both=a - gains,
        neither=n - a - losses,
        best_p=min(1.0, 2 / 2 ** (n - b)),
        ceiling=n - b,
        difference=(a - b) / n,
        p=p,
        interval=interval,
    )


def contrasts(cs):
    return {
        key: contrast(cs[metric])
        for key, metric in [("delivered", "delivered"), ("selection", "common"), ("usable_hit", "usable")]
    }


def curve(data, maximum=128):
    # Per-project curve omits budgets beyond exhaustion. C128/extended keeps all available rows.
    return {
        str(n): data["C" if n == 8 else f"C{n}"]["common"]
        for n in (8, 12, 16, 24, 32, 48, 64, 128)
        if n <= maximum
    }


def total(row):
    return dict(
        complete=row["complete"],
        correct=row["correct"],
        delivered=row["delivered"],
        missing=0,
        noisy=18 - row["complete"],
        selection=row["common"],
        suites=18,
        usable_hit=row["usable"],
        valid=row["valid"],
        wrong=row["false_failures"],
    )


def chance(task, key):
    h = main[task]["G"]["hit_rows"]
    n = ind["domain"][task]["size"]
    k = ind["domain"][task]["changed"]
    d = ind["replacements"][key][task]
    return 1.0 if h > d else 1 - comb(d, h) / comb(8, h) * comb(n - 8 - k + h, d) / comb(n - 8, d)


def action(task, key):
    expanded = dict(A="edit", D="draft", R="reverse")
    if key in expanded:
        key = ind["primary"][task] + "-" + expanded[key]
    d = 8 if key.endswith("draft") else ind["replacements"][key][task]
    recall = next((v for t, k, v in ind["recall"] if t == task and k == key), "")
    return dict(attempted=d, used=d, errors=[], recall=recall)


author_labels = ["A", "D", "R"] + [
    a + "." + k for a in ("claude", "codex") for k in ("edit", "reverse", "draft")
]
labels = ["G", "C", "P", "full", "extended", *author_labels]
random_labels = ["A", "R", "claude.edit", "codex.edit"]

cases = []
for t in sorted(main):
    meta = read(f"study/cases/{t}/metadata.json")
    cases.append(
        dict(
            id=t,
            changed=ind["domain"][t]["changed"],
            count=ind["domain"][t]["size"],
            impact=meta["impact"],
            project=meta["project"],
            primary=ind["primary"][t],
            curve=curve(main[t], meta["size"]),
            actions={k: action(t, arm(k)) for k in author_labels},
            random={k: chance(t, arm(k)) for k in random_labels},
            scores={k: score(main[t][arm(k)]) for k in labels},
        )
    )
rnd = {}
for k in random_labels:
    item = ind["random_edits"][arm(k)]
    rnd[k] = dict(
        at_least_observed=item["at_least_observed"], expected=item["mean"], mass=item["distribution"]
    )
lost = ind["sensitivity"]["curator_high"]["delivered"]["losses"]
gates = dict(
    exact=ind["inference"]["mcnemar_p"] < 0.05,
    impact=not lost,
    net_four=ind["primary_contrasts"]["common"]["net"] >= 4,
    ready=ind["primary_contrasts"]["usable"]["net"] >= 0,
    false=ind["summary"]["A"]["false_failures"] <= ind["summary"]["C"]["false_failures"],
)
answer = dict(
    cases=cases,
    complete_grid=ind["vectors"],
    curve=curve(ind["summary"]),
    decision=dict(
        benefit=all(gates.values()),
        contrast=contrasts(ind["primary_contrasts"]),
        gates=gates,
        lost_high=lost,
    ),
    random=rnd,
    totals={k: total(ind["summary"][arm(k)]) for k in labels},
)
compare("authoring", actual, answer)

# Reconstruct the old slot lists from their sealed packet for direct field comparison.
original_edits = {w: read("study/submissions/" + w + "-original.txt") for w in ("claude", "codex")}
old_packet = json.loads(Path("study/packets/original.txt").read_text().splitlines()[-1])
replacements = {}
for task in old_packet:
    t = task["id"]
    data = {}
    for w, edits in original_edits.items():
        slots = {i: dict(slot=i, x=x, expect=y) for i, x, y in task["starter"]}
        for i, x, y in edits[t]["rows"]:
            slots[i] = dict(slot=i, x=x, expect=y)
        d = len(edits[t]["rows"])
        data[w] = dict(
            attempted=d, errors=[], recall=edits[t]["recall"], suite=list(slots.values()), used=d
        )
    replacements[t] = dict(
        edits=data,
        scores={
            k: score(old[t][k + "-edit" if k in original_edits else k])
            for k in ["A", "C", "G", "claude", "codex"]
        },
    )
compare("original", initial, dict(initial=contrasts(ind["initial_contrast"]), replacements=replacements))
result = dict(
    per_project_exhausted_before_128=[t for t in main if ind["domain"][t]["size"] < 128],
    fields=dict(checks),
    problems=problems,
    case_scores=len(cases) * len(labels),
    superseded_scores=len(replacements) * 5,
    hashes={
        p: sha256(Path(p).read_bytes()).hexdigest()
        for p in ("study/authoring.json", "study/original.json")
    },
)
(root / "comparison.json").write_text(json.dumps(result, indent=2) + "\n")
print(result)
assert not problems
