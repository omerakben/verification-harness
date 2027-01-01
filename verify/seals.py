"""Fixed stage memberships. Verify against an externally retained final digest for provenance."""

from pathlib import Path

from . import prescreen, trial
from .data import case_path, digest, read, require
from .targets import inspect_case
from .trial import LOCKS, ROOT

MODULES = "__init__ __main__ archive author data design example jobs local metrics migrate prescreen receipts runner seals targets trial".split()
SOURCES = [Path("verify") / (name + ".py") for name in MODULES]
DOCS = [Path("docs") / name for name in ("protocol.md", "sampling.md", "amendment-01.md", "methods.md")]
EARLY = [LOCKS / (name + ".json") for name in ("sampling", "prescreen")]
STAGES = ("methods", "submissions", "evidence")


def revisions():
    proof = read(ROOT / "sampling/revisions.json")
    expected = set()
    for root, prefix, codes in [
        (ROOT, "", trial.codes()),
        (ROOT / "original", "original-", prescreen.SUPERSEDED),
    ]:
        for code in codes:
            _, _, meta = inspect_case(case_path(root, code))
            info = proof[prefix + code]
            expected.add(prefix + code)
            require(
                info["fix"] == meta["fix"] and info["parents"] == [meta["parent"]],
                "archived GitHub parent mismatch",
            )
            require(
                info["url"].lower() == f"https://github.com/{meta['repo']}/commit/{meta['fix']}".lower(),
                "commit repository",
            )
    require(set(proof) == expected, "revision list changed")


def members(stage):
    require(stage in STAGES, "unknown lock")
    if stage == "methods":
        paths = [
            *SOURCES,
            *DOCS,
            *EARLY,
            *trial.prelock_paths(ROOT),
            *prescreen.initial_files(ROOT).values(),
        ]
        paths.extend(
            ROOT / "sampling" / name
            for name in ("initial-audit.md", "reserve-audit.md", "decision.json", "revisions.json")
        )
        paths.extend(ROOT / "original" / "controls" / (c + ".json") for c in prescreen.SUPERSEDED)
        paths.append(ROOT / "packets/original.txt")
        return sorted(set(paths))
    if stage == "submissions":
        return [LOCKS / "methods.json", *trial.submission_paths(ROOT)]
    return [
        LOCKS / "submissions.json",
        ROOT / "jobs.jsonl",
        ROOT / "authoring.json",
        ROOT / "original.json",
        ROOT / "review.json",
        *(ROOT / "replay" / (c + ".json") for c in trial.codes()),
        *(ROOT / "original/replay" / (c + ".json") for c in prescreen.SUPERSEDED),
    ]


def verify_stage(stage, anchor=None):
    path = LOCKS / (stage + ".json")
    if anchor is not None:
        require(digest(path.read_bytes()) == anchor, "external digest mismatch")
    wanted = {p.as_posix() for p in members(stage)}
    require(set(read(path)) == wanted, "incomplete or unexpected lock membership")
    return trial.confirm(path)


def seal(stage):
    for previous in STAGES[: STAGES.index(stage)]:
        verify_stage(previous)
    if stage == "methods":
        prescreen.audit(ROOT)
        revisions()
        trial.validate_inputs(ROOT)
        require(
            (ROOT / "packets/original.txt").read_bytes() == prescreen.packet(ROOT),
            "original packet drift",
        )
    trial.save_lock(LOCKS / (stage + ".json"), members(stage))
    return verify_stage(stage)
