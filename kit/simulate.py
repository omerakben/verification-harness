"""Short, artificial browser exports for exercising a rehearsal only."""

from verify.data import require, shape
from verify.migrate import codemod

from . import VERSION
from .assignment import HUMAN
from .cases import calibration
from .responses import actions


def example_return(packet, cases):
    require(packet["rehearsal"] is True, "rehearsal required")
    result = {
        "version": VERSION,
        "token": packet["token"],
        "consent": True,
        "eligible": True,
        "practice_passed": True,
        "jobs": [],
    }
    start = 1_700_000_000_000 + int(packet["token"][:8], 16)
    for job in packet["jobs"]:
        kind, original = job["kind"], job["rows"]
        rows, choices, flags = [], [], []
        if kind in HUMAN:
            offered = {r["slot"]: r for r in job["suggestions"]}
            rows = [offered.get(r["slot"], r) for r in original]
            choices = actions(job, rows)
        elif kind == "review":
            case = next(c for c in [*cases, calibration()] if c.brief == job["brief"])
            flags = [r["slot"] for r in original if case.new[tuple(r["x"])] != r["expect"]]
        else:
            rows = codemod(kind, original, shape(job["brief"]))
        elapsed = 1000 + int(job["id"][:4], 16) % 1000
        result["jobs"].append(
            {
                "id": job["id"],
                "status": "submitted",
                "started_ms": start,
                "ended_ms": start + elapsed,
                "elapsed_ms": elapsed,
                "interruptions": 0,
                "workload": 3,
                "recognized": False,
                "guess": None if kind in HUMAN else "unsure",
                "rows": rows,
                "actions": choices,
                "flags": flags,
            }
        )
        start += elapsed + 5000
    return result
