"""Supplemental paired summaries. All jobs start from the original authored suites."""

from statistics import median

from verify import trial
from verify.data import canonical, read, require
from verify.jobs import ARMS, REVIEWS

from .downstream import KINDS, alias


def timing(pairs):
    """Both sums and differences use complete time pairs only."""
    kept = {code: (a, c) for code, (a, c) in pairs.items() if a is not None and c is not None}
    differences = {code: a - c for code, (a, c) in kept.items()}
    return {
        "paired": len(kept),
        "excluded_n": len(pairs) - len(kept),
        "excluded": sorted(pairs.keys() - kept.keys()),
        "A_s": sum(a for a, _ in kept.values()) / 1e9 if kept else None,
        "C_s": sum(c for _, c in kept.values()) / 1e9 if kept else None,
        "median_A_minus_C_s": median(differences.values()) / 1e9 if kept else None,
        "faster_A": sum(v < 0 for v in differences.values()),
        "faster_C": sum(v > 0 for v in differences.values()),
        "ties": sum(v == 0 for v in differences.values()),
        "A_minus_C_ns": differences,
    }


def identity(suite):
    return sorted((tuple(row["x"]), row["expect"]) for row in suite)


def decision(kind, measurement):
    if kind in REVIEWS:
        if not measurement["valid_job"]:
            return "invalid"
        return "accepted" if measurement["accepted"] else "rejected"
    return "faithful" if measurement["faithful_suite"] else "unfaithful"


def intersections(detections, job):
    """Keep the exact case IDs for every conjunction. Each event uses a different job."""
    faithful = {
        kind: {code for code in detections if job(code, kind)["faithful_suite"]} for kind in ("M1", "M2")
    }
    rows = {}
    for kind in REVIEWS:
        accepted = {code for code in detections if job(code, kind)["accepted"]}
        rows[kind] = {
            "accepted": sorted(accepted),
            "and_M1": sorted(accepted & faithful["M1"]),
            "and_M2": sorted(accepted & faithful["M2"]),
            "and_both": sorted(accepted & faithful["M1"] & faithful["M2"]),
        }
    counts = {k: {name: len(codes) for name, codes in block.items()} for k, block in rows.items()}
    return {"initial": sorted(detections), "counts": {"initial": len(detections), **counts}, **rows}


def check_panel(cases, allocation, suites, rows):
    expected = {
        (code, arm, kind)
        for code in allocation
        for arm in (*ARMS, "sentinel")
        for kind in (REVIEWS if arm == "sentinel" else KINDS)
    }
    ledger = {(r["id"], r["arm"], r["kind"]): r for r in rows}
    require(
        len(allocation) == len(cases) == 18
        and {c["id"]: c["primary"] for c in cases} == allocation
        and suites.keys() == allocation.keys(),
        "case allocation",
    )
    require(len(ledger) == len(rows) == 540 and ledger.keys() == expected, "job membership")
    for row in rows:
        if row["kind"] not in REVIEWS:
            for source in ("control", "machine", "noop"):
                m = row[source]
                require(m["caught_after"] == int(m["retained"] > 0), "accidental hits are not retention")
    return ledger


def report():
    cases = read(trial.ROOT / "authoring.json")["cases"]
    allocation = trial.lock()["primary"]
    suites = trial.suites(trial.ROOT)
    rows = read(trial.ROOT / "review.json")
    ledger = check_panel(cases, allocation, suites, rows)
    hits = {
        arm: {c["id"] for c in cases if c["scores"][arm]["usable_hit"]}
        for arm in ("A", "C", "G", "P", "D")
    }
    strata = {
        "shared": hits["A"] & hits["C"],
        "gains": hits["A"] - hits["C"],
        "loss": hits["C"] - hits["A"],
    }
    same = sorted(
        code
        for code, (_, checks, _, _) in suites.items()
        if identity(checks["G"]) == identity(checks["C"])
    )

    def job(code, arm, kind, source):
        return ledger[code, alias(code, arm, allocation), kind][source]

    results = {}
    for source in ("machine", "control"):
        elapsed = {}
        disagreement = {}
        for kind in KINDS:
            elapsed[kind] = timing(
                {
                    code: (job(code, "A", kind, source)["ns"], job(code, "C", kind, source)["ns"])
                    for code in allocation
                }
            )
            discordant = {}
            for code in same:
                pair = {arm: decision(kind, job(code, arm, kind, source)) for arm in ("G", "C")}
                if pair["G"] != pair["C"]:
                    discordant[code] = pair
            disagreement[kind] = discordant
        conjunctions = {}
        for arm, detected in hits.items():

            def observe(code, kind, current=arm, engine=source):
                return job(code, current, kind, engine)

            for code in allocation:
                for kind in ("M1", "M2"):
                    require(
                        observe(code, kind)["caught_before"] == (code in detected),
                        "different starting detections",
                    )
            conjunctions[arm] = intersections(detected, observe)
        retained = {}
        for kind in ("M1", "M2"):
            retained[kind] = {
                name: {
                    arm: sorted(
                        code for code in codes & hits[arm] if job(code, arm, kind, source)["caught_after"]
                    )
                    for arm in ("A", "C")
                }
                for name, codes in strata.items()
            }
        results[source] = {
            "time": elapsed,
            "G_C_disagree": disagreement,
            "G_C_disagree_n": {k: len(v) for k, v in disagreement.items()},
            "retained": retained,
            "checks": conjunctions,
        }
    return {
        "same_G_C": same,
        "same_G_C_n": len(same),
        "strata": {k: sorted(v) for k, v in strata.items()},
        **results,
    }


if __name__ == "__main__":
    print(canonical(report()).decode())
