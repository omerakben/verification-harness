"""Rebuild the masked job order and independently validate the response chain."""

import runpy
from datetime import datetime
from pathlib import Path

from . import local
from .data import canonical, case_path, digest, parse, read, require, shape
from .jobs import REVIEWS, automated, grade_job, noop, schedule
from .targets import tables
from .trial import codes, suites


def workload(root):
    items = suites(root)
    rules = {code: runpy.run_path(str(case_path(root, code) / "rule.py"))["rule"] for code in codes()}
    tasks = schedule(
        (code, brief, tests, reference) for code, (brief, tests, reference, _) in items.items()
    )
    return tasks, rules


def collect(root, raw, output):
    tasks, _ = workload(root)
    files = [Path(raw) / "receipts" / (job["token"] + ".json") for _, _, job in tasks]
    require(all(p.is_file() for p in files), "incomplete job list")
    body = b"".join(p.read_bytes() for p in files)
    with output.open("xb") as file:
        file.write(body)


def _validate_response(reply):
    require(type(reply["ok"]) is bool and type(reply["raw"]) is str, "receipt type")
    if "failure" in reply:
        require(not reply["ok"] and not reply["raw"], "infrastructure loss")
        return
    require(type(reply["elapsed_ns"]) is int and reply["elapsed_ns"] > 0, "wall-clock duration")
    stats = reply["stats"]
    require(
        type(stats["prompt_eval_count"]) is int
        and 0 < stats["prompt_eval_count"] <= 7168
        and type(stats["eval_count"]) is int
        and 0 <= stats["eval_count"] <= 1024
        and (stats["done_reason"] == "stop") == reply["ok"],
        "model statistics",
    )


def recount(root):
    tasks, rules = workload(root)
    proof = {
        code: tables(case_path(root, code), read(root / "replay" / (code + ".json"))) for code in codes()
    }
    dimensions = {code: shape(read(case_path(root, code) / "brief.json")) for code in codes()}
    records = (root / "jobs.jsonl").read_bytes().splitlines(keepends=True)
    previous = "0" * 64
    last = None
    ledger = []
    for number, ((code, arm, job), line) in enumerate(zip(tasks, records, strict=True), 1):
        record = parse(line)
        start = record["start"]
        require(line == canonical(record) + b"\n", "noncanonical receipt")
        require(
            start["token"] == job["token"]
            and start["number"] == number
            and start["previous"] == previous,
            "job chain",
        )
        require(start["request"] == digest(canonical(local.request(job))), "changed job")
        begin, end = datetime.fromisoformat(start["started"]), datetime.fromisoformat(record["end"])
        require(
            begin.tzinfo and end.tzinfo and begin <= end and (last is None or last <= begin), "job clock"
        )
        old, new = proof[code]
        automatic = record["control"]
        require(
            automatic["ok"] and 0 < automatic["min_ns"] <= automatic["elapsed_ns"] <= automatic["max_ns"],
            "check timing",
        )
        require(
            automated(job["kind"], canonical(job["input"]), rules[code]) == automatic["raw"].encode(),
            "control reply",
        )
        _validate_response(record["machine"])
        grades = {}
        for r in ("control", "machine"):
            grades[r] = grade_job(job, record[r], old, new, dimensions[code])
            grades[r]["ns"] = record[r]["elapsed_ns"]
        if job["kind"] in REVIEWS:
            require(grades["control"]["exact"] == grades["control"]["available"], "reference review")
        else:
            grades["noop"] = noop(job, old, new, dimensions[code])
            require(
                grades["control"]["weakened"] == 0
                and grades["control"]["lost"] == 0
                and grades["control"]["exact"] == grades["control"]["original"],
                "reference migration",
            )
        ledger.append(
            {
                "id": code,
                "arm": arm,
                "kind": job["kind"],
                "token": job["token"],
                "number": number,
                **grades,
            }
        )
        previous = digest(line)
        last = end
    return ledger
