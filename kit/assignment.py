"""Blocked random assignment with disjoint roles and separately masked row orders."""

from collections import Counter, defaultdict
from typing import NamedTuple

from verify.data import BUDGET, require, row, stable

from . import VERSION
from .cases import N, calibration

HUMAN = ("hand", "assisted")
ARMS = (*HUMAN, "optimizer")
ROLES = ("author", "reviewer", "maintainer")
CHANGES = ("M1", "M2")
LIMITS = {"author": 720, "reviewer": 480, "maintainer": 480}
CONTROL = "calibration"
SLOTS = tuple(range(1, BUDGET + 1))


class Job(NamedTuple):
    token: str
    id: str
    role: str
    project: int
    arm: str
    kind: str
    slots: tuple
    period: int


def allocate(seed):
    """The allocation and masks are fixed before any participant packet is opened."""
    jobs = []

    def shuffled(values, *context):
        return sorted(values, key=lambda v: stable("pilot-v1", seed, *context, v))

    def assign(role, position, tasks):
        token = stable("packet-v1", seed, role, position)[:32]
        for period, (project, arm, kind) in enumerate(tasks, 1):
            job_id = stable("task-v1", seed, token, period)[:32]
            order = SLOTS if role == "author" else tuple(shuffled(SLOTS, job_id, "rows"))
            jobs.append(Job(token, job_id, role, project, arm, kind, order, period))

    projects = shuffled(range(N), "pairs")
    for pair in range(3):
        first, second = projects[2 * pair : 2 * pair + 2]
        arms = shuffled(HUMAN, "cross", pair)
        for seat in range(2):
            a, b = arms[seat], arms[1 - seat]
            assign("author", 2 * pair + seat, [(first, a, a), (second, b, b)])

    # Match project order within each downstream role. Mirrored sources
    # give every source the same sum of period numbers for each person.
    mirror = (0, 1, 2, 2, 1, 0)
    projects = shuffled(range(N), "review")
    arms = shuffled(ARMS, "review-arms")
    # Only these three insertions preserve equal per-source period sums.
    insert_at = shuffled((0, 3, 6), "calibration-position")[0]
    for seat in range(3):
        tasks = [(p, arms[(mirror[j] + seat) % 3], "review") for j, p in enumerate(projects)]
        tasks.insert(insert_at, (N, CONTROL, "review"))
        assign("reviewer", seat, tasks)

    # One exposure to each change per two-period block. Two groups of three
    # see opposite change orders. Rotate the sources within each group so
    # every period contains all six combinations and each person gets each once.
    projects = shuffled(range(N), "maintenance")
    arms = shuffled(ARMS, "maintenance-arms")
    outer = shuffled(CHANGES, "change-order", "outer")
    orders = (outer, shuffled(CHANGES, "change-order", "inner"), outer)
    for seat in range(6):
        group, offset = divmod(seat, 3)
        tasks = []
        for period, project in enumerate(projects):
            block, position = divmod(period, 2)
            change = orders[block][(group + position) % 2]
            arm = arms[(offset + mirror[period]) % 3]
            tasks.append((project, arm, change))
        assign("maintainer", seat, tasks)

    tokens = {job.token for job in jobs}
    require(len(tokens) == 15 and len({job.id for job in jobs} | tokens) == 84, "token collision")
    require(len({(job.token, job.project) for job in jobs}) == len(jobs), "repeated project")
    require(
        Counter(job.role for job in jobs) == {"author": 12, "reviewer": 21, "maintainer": 36},
        "assignment counts",
    )
    return jobs


def suites(cases, plan, answers):
    """No G fallback for a missing author. No review or maintenance of absent work."""
    out = {(i, "optimizer"): c.optimizer for i, c in enumerate(cases)}
    for j in plan:
        if j.role == "author":
            out[j.project, j.arm] = answers.get(j.id, {}).get("rows", [])
    return out


def masked(suite, order):
    return [
        row(slot, suite[prior - 1]["x"], suite[prior - 1]["expect"])
        for slot, prior in enumerate(order, 1)
    ]


def packets(cases, plan, rehearsal, submissions=None):
    """Never serialize a Case or Job directly. These are the only public fields."""
    control = calibration()
    groups = defaultdict(list)
    for j in plan:
        if (j.role == "author") != (submissions is None):
            continue
        case = control if j.arm == CONTROL else cases[j.project]
        suite = case.starter if j.role == "author" or j.arm == CONTROL else submissions[j.project, j.arm]
        if suite:
            groups[j.role, j.token].append(
                {
                    "id": j.id,
                    "kind": j.kind,
                    "limit_s": LIMITS[j.role],
                    "brief": case.brief,
                    "rows": masked(suite, j.slots),
                    "suggestions": case.suggestions if j.kind == "assisted" else [],
                }
            )
    return [
        {"version": VERSION, "token": token, "rehearsal": rehearsal, "role": role, "jobs": items}
        for (role, token), items in groups.items()
    ]
