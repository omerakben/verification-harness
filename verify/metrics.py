"""Project-paired counts, exact conditional tests and finite random-edit controls."""

import math

from .data import BUDGET, Suite, Table, require


def score(suite: Suite, old: Table, new: Table, *, budget=BUDGET):
    selected = []
    authored = []
    wrong = []
    require(
        len(suite) <= budget
        and len({r["slot"] for r in suite}) == len(suite)
        and len({tuple(r["x"]) for r in suite}) == len(suite),
        "malformed suite",
    )
    for r in suite:
        x = tuple(r["x"])
        if old[x] != new[x]:
            selected.append(r["slot"])
            if r["expect"] == new[x]:
                authored.append(r["slot"])
        if r["expect"] != new[x]:
            wrong.append(r["slot"])
    clean = len(suite) == budget and not wrong
    return {
        "valid": len(suite),
        "correct": len(suite) - len(wrong),
        "missing": budget - len(suite),
        "selection": int(bool(selected)),
        "delivered": int(bool(authored)),
        "complete": int(clean),
        "usable_hit": int(clean and bool(authored)),
        "selected_slots": selected,
        "hit_slots": authored,
        "false_slots": wrong,
    }


def mcnemar(gains, losses):
    total = gains + losses
    return min(1.0, 2 * sum(math.comb(total, k) for k in range(min(gains, losses) + 1)) / (2**total))


def paired_interval(gains, losses, n):
    """Exact percentile bootstrap over the empirical project pairs, no simulated draws."""
    require(n > 0 and gains >= 0 and losses >= 0 and gains + losses <= n, "discordances")
    weights = {0: 1}
    for _ in range(n):
        nxt = {}
        for count, num in weights.items():
            for shift, ways in ((1, gains), (-1, losses), (0, n - gains - losses)):
                v = count + shift
                nxt[v] = nxt.get(v, 0) + num * ways
        weights = nxt

    def quantile(q):
        cumulative = 0
        for x, w in sorted(weights.items()):
            cumulative += w
            if 1000 * cumulative >= q * n**n:
                return x / n
        raise ValueError("quantile")

    return [quantile(25), quantile(975)]


def paired(a, c):
    pairs = list(zip(a, c, strict=True))
    require(pairs and all(x in (0, 1) and y in (0, 1) for x, y in pairs), "paired project indicators")
    n = len(pairs)
    win = pairs.count((1, 0))
    loss = pairs.count((0, 1))
    return {
        "n": n,
        "a": sum(a),
        "c": sum(c),
        "both": pairs.count((1, 1)),
        "neither": pairs.count((0, 0)),
        "gain": win,
        "loss": loss,
        "difference": (win - loss) / n,
        "interval": paired_interval(win, loss, n),
        "p": mcnemar(win, loss),
        "ceiling": n - sum(c),
        "best_p": mcnemar(n - sum(c), 0),
    }


def edit_probability(n, affected, starter_hits, k, wasted=0):
    """Remove k plus any wasted slots uniformly. Add k new points without replacement."""
    removed = k + wasted
    require(
        0 <= starter_hits <= BUDGET
        and 0 <= affected - starter_hits <= n - BUDGET
        and 0 <= wasted <= BUDGET
        and 0 <= k <= min(BUDGET - wasted, n - BUDGET),
        "edit population",
    )
    if starter_hits > removed:
        return 1.0
    drop = math.comb(BUDGET - starter_hits, removed - starter_hits) / math.comb(BUDGET, removed)
    avoid = math.comb(n - BUDGET - affected + starter_hits, k) / math.comb(n - BUDGET, k)
    return 1 - drop * avoid


def distribution(probabilities):
    dist = [1.0]
    for p in probabilities:
        require(0 <= p <= 1, "probability")
        updated = [0.0] * (len(dist) + 1)
        for j, q in enumerate(dist):
            updated[j] += q * (1 - p)
            updated[j + 1] += q * p
        dist = updated
    return dist


def summarize(scores):
    return {
        "suites": len(scores),
        **{
            k: sum(s[k] for s in scores)
            for k in ("valid", "correct", "missing", "selection", "delivered", "complete", "usable_hit")
        },
        "wrong": sum(len(s["false_slots"]) for s in scores),
        "noisy": sum(bool(s["false_slots"]) for s in scores),
    }


def decision(cases):
    """Use one fixed assistant and conventional comparator per project."""
    a = [c["scores"]["A"] for c in cases]
    c = [c["scores"]["C"] for c in cases]
    paired_results = {
        k: paired([v[k] for v in a], [v[k] for v in c]) for k in ("selection", "delivered", "usable_hit")
    }
    main = paired_results["selection"]
    losses = [
        r["id"]
        for r in cases
        if r["impact"] == "high" and r["scores"]["C"]["delivered"] and not r["scores"]["A"]["delivered"]
    ]
    checks = {
        "net_four": main["gain"] - main["loss"] >= 4,
        "exact": main["p"] < 0.05,
        "false": summarize(a)["wrong"] <= summarize(c)["wrong"],
        "impact": not losses,
        "ready": paired_results["usable_hit"]["a"] >= paired_results["usable_hit"]["c"],
    }
    return {
        "contrast": paired_results,
        "lost_high": losses,
        "gates": checks,
        "benefit": all(checks.values()),
    }
