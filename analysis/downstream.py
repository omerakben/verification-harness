"""Rebuild burden tables for each masked suite and study contrast."""

from collections import Counter, defaultdict

from verify import trial
from verify.data import canonical, parse, read, require
from verify.jobs import ARMS, REVIEWS

from .diagnostics import time_summary

KINDS = (*REVIEWS, "M1", "M2")


def values(report, key):
    blocks = [r[key] for r in report]
    totals = Counter()
    for block in blocks:
        totals.update({k: int(v) for k, v in block.items() if k != "ns"})
    result = {"jobs": len(blocks), **dict(totals)}
    if key != "noop":
        times = [r["ns"] for r in blocks if r.get("ns") is not None]
        result["timing"] = time_summary(times)
    if report[0]["kind"] in REVIEWS:
        result["input_has_fault"] = totals["available"] - totals["clean"]
        result["invalid"] = len(blocks) - totals["valid_job"]
        result["wrong_suite_missed_entirely"] = sum(b["wrong"] > 0 and not b["found"] for b in blocks)
        result["faulty_rejected_wrong_reason"] = sum(
            b["wrong"] > 0 and not b["found"] and b["unnecessary"] > 0 for b in blocks
        )
    else:
        result["exact_eight"] = sum(b["exact"] == 8 for b in blocks)
        result["on_trigger"] = sum(b["faithful_suite"] and not b["no_trigger"] for b in blocks)
        result["complete_input"] = sum(b["original"] == 8 for b in blocks)
        result["faithful_but_wrong"] = sum(bool(b["faithful_suite"]) and b["stale"] > 0 for b in blocks)
        result["cause_lost"] = totals["caught_before"] - totals["caught_after"]
    return result


def cell(rows):
    keys = ["machine", "control"]
    if rows[0]["kind"] not in REVIEWS:
        keys.append("noop")
    return {key: values(rows, key) for key in keys}


def alias(code, arm, allocation):
    if arm in {"A", "D"}:
        return allocation[code] + (".edit" if arm == "A" else ".draft")
    return arm


def record_runtime(bucket, record):
    block = record["machine"]
    stats = block.get("stats") or {}
    bucket["jobs"] += 1
    bucket["ok"] += int(block["ok"])
    bucket["unavailable"] += int("failure" in block)
    fields = ("prompt_eval_count", "eval_count", "total_duration", "load_duration")
    measured = {k: stats.get(k) for k in fields}
    measured.update(measured_ns=block.get("elapsed_ns"), control_ns=record["control"]["elapsed_ns"])
    for name, value in measured.items():
        bucket[name + "_present"] += int(value is not None)
        bucket[name + "_missing"] += int(value is None)
        if value is not None:
            bucket[name] += value


def report():
    root = trial.ROOT
    ledger = read(root / "review.json")
    allocation = trial.lock()["primary"]
    by_key = {(r["id"], r["arm"], r["kind"]): r for r in ledger}
    require(len(by_key) == len(ledger) == 540, "missing or duplicated jobs")
    all_cells = {}
    for arm in (*ARMS, "A", "D", "sentinel"):
        cells = {}
        for kind in REVIEWS if arm == "sentinel" else KINDS:
            rows = [by_key[code, alias(code, arm, allocation), kind] for code in allocation]
            cells[kind] = cell(rows)
        all_cells[arm] = cells
    pooled = {
        kind: cell([r for r in ledger if r["kind"] == kind and r["arm"] != "sentinel"]) for kind in KINDS
    }
    records = [parse(line) for line in (root / "jobs.jsonl").read_bytes().splitlines()]
    runtime = defaultdict(Counter)
    for job, record in zip(ledger, records, strict=True):
        require(job["token"] == record["start"]["token"], "receipt mismatch")
        record_runtime(runtime[job["kind"]], record)
    return {"per_arm": all_cells, "pooled_excluding_controls": pooled, "machine_run": dict(runtime)}


if __name__ == "__main__":
    print(canonical(report()).decode())
