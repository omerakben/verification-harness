"""Strict, offline response validation. No corrections or inferred decisions."""

from verify.data import EDITS, legal, require, shape, text

from . import VERSION
from .assignment import ARMS, HUMAN, SLOTS

HEADER = {"version", "token", "consent", "eligible", "practice_passed", "jobs"}
ANSWER = {
    "id",
    "status",
    "started_ms",
    "ended_ms",
    "elapsed_ms",
    "interruptions",
    "workload",
    "recognized",
    "guess",
    "rows",
    "actions",
    "flags",
}


def _clock(reply, limit, previous):
    keys = ("started_ms", "ended_ms", "elapsed_ms", "interruptions")
    require(
        all(type(reply[k]) is int and 0 <= reply[k] < 2**53 for k in keys),
        "invalid timer fields",
    )
    start, end, elapsed = (reply[k] for k in keys[:3])
    require(
        start > 0 and start >= previous and end == start + elapsed and elapsed <= limit,
        "overlapping jobs or inconsistent elapsed time",
    )
    if reply["status"] == "timeout":
        require(elapsed == limit, "timeout must use the full limit")
    if reply["status"] == "submitted":
        require(elapsed > 0, "zero elapsed time")


def _rows(job, rows):
    dims = shape(job["brief"])
    if job["kind"] == "M1":
        dims = dims[::-1]
    maximum = 256 if job["kind"] in HUMAN else 263
    require(len(rows) == len(SLOTS), "all eight rows required")
    for slot, r in zip(SLOTS, rows, strict=True):
        require(
            type(r) is dict
            and set(r) == {"slot", "x", "expect"}
            and type(r["slot"]) is int
            and r["slot"] == slot
            and type(r["x"]) is list
            and legal(r["x"], dims)
            and text(r["expect"], maximum),
            "invalid row or slot order",
        )
    require(len({tuple(r["x"]) for r in rows}) == len(rows), "duplicate input")


def actions(job, rows):
    """For validation and synthetic fixtures. The browser must collect explicit choices."""
    suggestions = {r["slot"]: r for r in job["suggestions"]}
    starter = {tuple(r["x"]) for r in job["rows"]}
    choices = []
    changes = 0
    for old, new in zip(job["rows"], rows, strict=True):
        proposal = suggestions.get(old["slot"])
        if old == new:
            choices.append("reject" if proposal else "keep")
        else:
            require(tuple(new["x"]) not in starter, "replacement reuses a starter input")
            changes += 1
            if proposal:
                choices.append("adopt" if new == proposal else "revise")
            else:
                choices.append("manual")
    require(changes <= EDITS, "more than three edits")
    return choices


def _answer(job, reply, previous):
    require(
        type(reply) is dict
        and set(reply) == ANSWER
        and reply["id"] == job["id"]
        and reply["status"] in ("submitted", "timeout", "interrupted"),
        "unexpected job, order or response fields",
    )
    _clock(reply, job["limit_s"] * 1000, previous)
    rows, choices, flags = (reply[k] for k in ("rows", "actions", "flags"))
    require(all(type(items) is list for items in (rows, choices, flags)), "expected arrays")
    if reply["status"] != "submitted":
        require(
            not (rows or choices or flags)
            and all(reply[k] is None for k in ("guess", "workload", "recognized")),
            "unfinished job must have empty work and null survey",
        )
        return
    require(
        type(reply["workload"]) is int
        and 1 <= reply["workload"] <= 7
        and type(reply["recognized"]) is bool,
        "workload or recognition response",
    )
    if job["kind"] in HUMAN:
        require(not flags and reply["guess"] is None, "unexpected author fields")
        _rows(job, rows)
        require(choices == actions(job, rows), "explicit action does not match the row")
    else:
        require(not choices and reply["guess"] in (*ARMS, "unsure"), "source guess required")
        if job["kind"] == "review":
            require(
                not rows
                and all(type(n) is int and n in SLOTS for n in flags)
                and len(flags) == len(set(flags)),
                "invalid review flags",
            )
        else:
            require(not flags, "unexpected maintenance flags")
            _rows(job, rows)


def validate_response(packet, response):
    require(
        type(response) is dict
        and set(response) == HEADER
        and type(response["version"]) is int
        and response["version"] == VERSION
        and response["token"] == packet["token"]
        and all(response[k] is True for k in ("consent", "eligible", "practice_passed")),
        "invalid return, eligibility, consent or token",
    )
    jobs = response["jobs"]
    require(type(jobs) is list and len(jobs) == len(packet["jobs"]), "incomplete return")
    previous = 0
    for job, reply in zip(packet["jobs"], jobs, strict=True):
        _answer(job, reply, previous)
        previous = reply["ended_ms"]
