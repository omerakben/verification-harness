"""Independent, project-paired scoring. Never turn an absent duration into savings."""

from collections import Counter

from verify.data import require, shape
from verify.jobs import grade_review
from verify.metrics import score
from verify.migrate import check_migration

from . import VERSION
from .assignment import ARMS, CHANGES, CONTROL, HUMAN
from .cases import N, calibration


def _sum(records):
    counts = Counter()
    for record in records:
        if record is not None:
            counts.update(record)
    return dict(counts)


def _test_score(suite, case):
    result = score(suite, case.old, case.new)
    return {
        **{key: n for key, n in result.items() if not key.endswith("_slots")},
        "false_failures": len(result["false_slots"]),
    }


def _review(job, reply, suite, case):
    if not suite:
        return None
    flags = {}
    if reply.get("status") == "submitted":
        flags = {"bad": [job.slots[slot - 1] for slot in reply["flags"]]}
    return grade_review(suite, flags, case.new)


def _change(job, reply, suite, case):
    if not suite:
        return None
    rows = [[job.slots[r["slot"] - 1], r["x"], r["expect"]] for r in reply.get("rows", [])]
    return check_migration(job.kind, suite, rows, shape(case.brief), case.old, case.new)


def _timing(records):
    status = Counter(entry["status"] for entry in records)
    durations = [entry["elapsed_ms"] for entry in records if "elapsed_ms" in entry]
    surveys = [entry for entry in records if entry["status"] == "submitted"]
    return {
        "planned": len(records),
        "status": dict(status),
        "observed_ms": sum(durations) if durations else None,
        "all_submitted_ms": sum(durations) if records and len(surveys) == len(records) else None,
        "interruptions": sum(entry.get("interruptions", 0) for entry in records),
        "surveys": len(surveys),
        "workload": dict(Counter(str(r["workload"]) for r in surveys)),
        "recognized": sum(r["recognized"] for r in surveys),
        "guesses": dict(Counter(r["guess"] for r in surveys if r["guess"] is not None)),
    }


def _paired(projects):
    contrasts = {}
    for measure in ("selection", "delivered", "usable_hit"):
        pairs = [tuple(p["scores"][arm][measure] for arm in HUMAN) for p in projects]
        gains, losses = pairs.count((0, 1)), pairs.count((1, 0))
        contrasts[measure] = {
            "projects": len(pairs),
            "gains": gains,
            "losses": losses,
            "both": pairs.count((1, 1)),
            "neither": pairs.count((0, 0)),
            "difference_pp": 100 * (gains - losses) / len(pairs),
        }
    return contrasts


def _quality_warnings(downstream, calibration):
    """These diagnostics prompt review independently of the four numerical thresholds."""
    review = downstream["review"]
    hand, assisted = (review[k] for k in HUMAN)
    migrations = [downstream[k] for k in CHANGES]
    all_results = [result for change in migrations for result in change.values()]
    return {
        "calibration_incomplete_or_inexact": calibration["exact"] != 3,
        "review_incomplete_or_inexact": any(r.get("exact", 0) != N for r in review.values()),
        "additional_assisted_review_errors": (
            assisted.get("exact", 0) < hand.get("exact", 0)
            or any(
                assisted.get(k, 0) > hand.get(k, 0)
                for k in ("missed", "unnecessary", "false_accept", "false_reject")
            )
        ),
        "maintenance_incomplete_or_unfaithful": any(r.get("faithful_suite", 0) != N for r in all_results),
        "maintenance_detection_lost": any(
            r.get("caught_before", 0) > r.get("caught_after", 0) for r in all_results
        ),
        "additional_assisted_maintenance_losses": any(
            change["assisted"].get("faithful_suite", 0) < change["hand"].get("faithful_suite", 0)
            or change["assisted"].get("weakened", 0) > change["hand"].get("weakened", 0)
            for change in migrations
        ),
    }


def _time_comparison(projects):
    combined = {}
    for arm in HUMAN:
        times = [p["combined_ms"][arm] for p in projects]
        combined[arm] = sum(times) if None not in times else None
    hand, assisted = (combined[arm] for arm in HUMAN)
    timed = hand is not None and assisted is not None
    return {
        "combined_ms": combined,
        "reduction_percent": 100 * (hand - assisted) / hand if timed else None,
    }


def _time_threshold(comparison):
    hand, assisted = (comparison["combined_ms"][arm] for arm in HUMAN)
    return 5 * assisted <= 4 * hand if hand is not None and assisted is not None else None


def _gate(projects, totals, complete, rehearsal, warnings, first_period):
    high_losses = [
        p["id"]
        for p in projects
        if p["impact"] == "high"
        and p["scores"]["hand"]["delivered"]
        and not p["scores"]["assisted"]["delivered"]
    ]
    timing = _time_comparison(projects)
    checks = {
        "at_least_20_percent_less_time": _time_threshold(timing),
        "delivered_not_lower": totals["assisted"]["delivered"] >= totals["hand"]["delivered"],
        "no_high_impact_loss": not high_losses,
        "no_more_repair_false_failures": (
            totals["assisted"]["false_failures"] <= totals["hand"]["false_failures"]
        ),
    }
    return {
        "complete_primary_jobs": complete,
        "checks": checks,
        **timing,
        "high_impact_losses": high_losses,
        "meets_numeric_thresholds": not rehearsal and complete and all(checks.values()),
        "requires_quality_review": True,
        "quality_warnings": {
            **warnings,
            "time_threshold_only_in_full_sample": (
                _time_threshold(timing) is True and _time_threshold(first_period) is False
            ),
        },
    }


def analyze(cases, plan, answers, submitted, rehearsal):
    projects = []
    work = {arm: {} for arm in ARMS}
    jobs = {(j.project, j.arm, j.kind): j for j in plan if j.arm != CONTROL}
    require(len(jobs) == 66, "primary assignment coverage")
    uptake = Counter(
        dict.fromkeys(
            (
                "keep",
                "manual",
                "reject",
                "revise",
                "adopt",
                "proposals_on_submissions",
                "submitted_suites",
                "kept_all",
                "empty_offers",
            ),
            0,
        )
    )
    for i, case in enumerate(cases):
        project = {
            "id": f"P{i + 1:02d}",
            "period": jobs[i, "hand", "hand"].period,
            "impact": case.impact,
            "scores": {"starter": _test_score(case.starter, case)},
            "review": {},
            "M1": {},
            "M2": {},
            "status": {},
            "combined_ms": {},
        }
        for arm in ARMS:
            suite = submitted[i, arm]
            project["scores"][arm] = _test_score(suite, case)
            tasks = ("review", *CHANGES)
            if arm in HUMAN:
                tasks = (arm, *tasks)
            records = []
            for kind in tasks:
                job = jobs[i, arm, kind]
                absent = "unavailable" if not suite and kind not in HUMAN else "missing"
                reply = answers.get(job.id, {"status": absent})
                phase = "author" if kind in HUMAN else kind
                work[arm].setdefault(phase, []).append(reply)
                records.append(reply)
                if kind == "review":
                    project[kind][arm] = _review(job, reply, suite, case)
                elif kind in CHANGES:
                    project[kind][arm] = _change(job, reply, suite, case)
                elif kind == "assisted":
                    uptake["allocated_proposals"] += len(case.suggestions)
                    uptake["empty_offers"] += not case.suggestions
                    if suite:
                        uptake["submitted_suites"] += 1
                        uptake["kept_all"] += suite == case.starter
                        uptake["proposals_on_submissions"] += len(case.suggestions)
                        uptake.update(reply["actions"])
            project["status"][arm] = dict(zip(tasks, [r["status"] for r in records], strict=True))
            if arm in HUMAN:
                project["combined_ms"][arm] = _timing(records)["all_submitted_ms"]
        projects.append(project)

    calibration_case = calibration()
    control_replies, control_scores = [], []
    for job in plan:
        if job.arm == CONTROL:
            reply = answers.get(job.id, {"status": "missing"})
            control_replies.append(reply)
            control_scores.append(_review(job, reply, calibration_case.starter, calibration_case))

    totals = {arm: _sum(p["scores"][arm] for p in projects) for arm in ("starter", *ARMS)}
    initial = [p for p in projects if p["period"] == 1]
    first_period = {**_paired(initial), **_time_comparison(initial)}
    all_records = [entry for arm in work.values() for group in arm.values() for entry in group]
    complete = len(all_records) == 66 and all(r["status"] == "submitted" for r in all_records)
    require(len(projects) == N and len(control_replies) == 3, "incomplete assignment")
    downstream = {
        kind: {arm: _sum(p[kind][arm] for p in projects) for arm in ARMS} for kind in ("review", *CHANGES)
    }
    control = _sum(control_scores)
    warnings = _quality_warnings(downstream, control)
    return {
        "version": VERSION,
        "rehearsal": rehearsal,
        "primary_jobs": len(all_records),
        "status": dict(Counter(r["status"] for r in all_records)),
        "gate": _gate(projects, totals, complete, rehearsal, warnings, first_period),
        "scores": totals,
        "paired": _paired(projects),
        "first_period": first_period,
        "assistance": dict(uptake),
        "work": {
            arm: {phase: _timing(records) for phase, records in tasks.items()}
            for arm, tasks in work.items()
        },
        "downstream": downstream,
        "calibration": {"work": _timing(control_replies), "review": control},
        "projects": projects,
    }
