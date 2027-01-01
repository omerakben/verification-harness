"""Run from the repository root with Python 3.12+."""

import argparse
import json
import sys
from pathlib import Path

from . import example, jobs, prescreen, receipts, seals, trial
from .archive import fetch
from .author import MODES, adjudicate, automatic, decode, prompt, send_to_process, task
from .data import canonical, case_path, read, require, save
from .design import Design
from .metrics import score
from .targets import evaluate, inspect_case, oracle, tables
from .trial import ROOT


def show(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def demo(args):
    old, new, starter = example.fixture()
    request = task("demo", example.BRIEF, starter, "edit")
    if args.output_prompt:
        print(prompt([request], "edit"), end="")
        return
    if args.adapter is not None:
        require(args.adapter, "missing adapter command")
        data, ns = send_to_process(
            args.adapter[0], args.adapter[1:], [request], "edit", timeout=args.timeout
        )
    elif args.reply:
        data, ns = Path(args.reply).read_bytes(), None
    else:
        selected = next(x for x in old if old[x] != new[x] and list(x) not in [r["x"] for r in starter])
        data, ns = canonical({"demo": {"recall": "", "rows": [[1, selected, new[selected]]]}}), None
    response = adjudicate(decode(data).get("demo"), example.BRIEF, starter, "edit")
    show(
        {
            "synthetic": True,
            "elapsed_ns": ns,
            "answer": response,
            "grades": score(response["suite"], old, new),
        }
    )


def try_author(args):
    """Use a fresh contract folder or one retired project with any trusted adapter."""
    folder = args.folder or case_path(ROOT, args.code)
    brief = read(folder / "brief.json")
    reference = oracle(folder)
    code = "trial" if args.folder else args.code
    planner = Design(brief, code)
    g = planner.starter()
    starter = automatic(g, reference)
    message = task(code, brief, starter, args.mode)
    if args.adapter is None and not args.reply:
        print(prompt([message], args.mode), end="")
        return
    if args.reply:
        blob, ns = args.reply.read_bytes(), None
    else:
        require(args.adapter, "missing adapter command")
        blob, ns = send_to_process(
            args.adapter[0], args.adapter[1:], [message], args.mode, timeout=args.timeout
        )
    result = adjudicate(decode(blob).get(code), brief, starter, args.mode)
    c, _ = planner.optimize(g)
    output = {
        "mode": args.mode,
        "elapsed_ns": ns,
        "candidate": result,
        "starter": starter,
        "optimizer": automatic(c, reference),
    }
    if args.code:
        old, new = tables(folder, read(ROOT / "replay" / (args.code + ".json")))
        output["retired_case_scores"] = {
            key: score(rows, old, new)
            for key, rows in (
                ("candidate", result["suite"]),
                ("starter", starter),
                ("optimizer", output["optimizer"]),
            )
        }
    else:
        output["wrong_slots"] = [
            r["slot"] for r in result["suite"] if r["expect"] != reference[tuple(r["x"])]
        ]
    show(output)


def comparison():
    primary = trial.report(trial.observations(ROOT))
    extra = prescreen.results(ROOT, primary["cases"])
    ledger = receipts.recount(ROOT)
    return primary, extra, ledger


def check(anchor=None):
    for filename in reversed(seals.STAGES):
        print(
            filename,
            seals.verify_stage(filename, anchor if filename == "evidence" else None),
            "files verified",
        )
    seals.revisions()
    print(prescreen.audit(ROOT), "prescreen entries verified")
    trial.validate_inputs(ROOT)
    primary, extra, ledger = comparison()
    for file, value in (("authoring", primary), ("original", extra), ("review", ledger)):
        require(read(ROOT / (file + ".json")) == value, f"{file} recount mismatch")
    print(len(ledger), "independent review and maintenance jobs verified")
    show(
        {
            "projects": len(primary["cases"]),
            "vectors": primary["complete_grid"],
            "primary": primary["decision"],
            "human_minutes": None,
        }
    )


def main():
    cli = argparse.ArgumentParser(prog="python -m verify", description=__doc__)
    sub = cli.add_subparsers(dest="name", required=True)
    practice = sub.add_parser(
        "demo", help="run an offline synthetic trial or test your own local adapter"
    )
    practice.add_argument("--timeout", type=float, default=15)
    opt = practice.add_mutually_exclusive_group()
    opt.add_argument("--output-prompt", action="store_true")
    opt.add_argument("--reply", type=Path)
    opt.add_argument("--adapter", nargs=argparse.REMAINDER, help="absolute executable then arguments")
    author = sub.add_parser("author", help="export a blind prompt or evaluate any trusted adapter")
    source = author.add_mutually_exclusive_group(required=True)
    source.add_argument("--folder", type=Path, help="trusted directory with brief.json and rule.py")
    source.add_argument("--code", choices=trial.codes(), help="retired historical task")
    author.add_argument("--mode", choices=MODES, default="edit")
    author.add_argument("--timeout", type=float, default=300)
    candidate = author.add_mutually_exclusive_group()
    candidate.add_argument("--reply", type=Path)
    candidate.add_argument("--adapter", nargs=argparse.REMAINDER)
    verify = sub.add_parser("check", help="verify released receipts and recompute counts offline")
    verify.add_argument("--anchor", help="external SHA-256 of locks/evidence.json")
    sub.add_parser("score", help="recount just the authoring comparison without local model receipts")
    sub.add_parser("list", help="show the enrolled projects")
    for cmd in ("fetch", "replay", "witness"):
        parser = sub.add_parser(cmd)
        parser.add_argument("code", nargs=None if cmd == "witness" else "?", choices=trial.codes())
        parser.add_argument("--original", action="store_true", help="only the four superseded entries")
        parser.add_argument("--cache", type=Path, default=Path(".cache"))
        if cmd == "replay":
            parser.add_argument("--output", type=Path, help="optional empty output directory")
    checker = sub.add_parser("pict", help="regenerate and verify PICT's recorded full covers")
    checker.add_argument("executable", type=Path)
    study = sub.add_parser(
        "rerun-jobs", help="explicit opt-in to repeat masked jobs on the study's local model"
    )
    study.add_argument("output", type=Path)
    args = cli.parse_args()
    if args.name == "demo":
        return demo(args)
    if args.name == "author":
        return try_author(args)
    if args.name == "check":
        return check(args.anchor)
    if args.name == "score":
        seals.verify_stage("submissions")
        seals.verify_stage("methods")
        show(trial.report(trial.observations(ROOT))["decision"])
        return
    if args.name == "list":
        for code, brief, _, meta in trial.assignment_data():
            print(code, meta["project"], "·", brief["title"])
        return
    if args.name == "pict":
        for code, brief, _, _ in trial.assignment_data():
            rows, _ = Design(brief, code).pict(args.executable)
            require(
                canonical(rows) == canonical(read(ROOT / "controls" / (code + ".json"))["full"]),
                "PICT regenerated a different design",
            )
            print(code, "matched", len(rows), "rows")
        return
    if args.name == "rerun-jobs":
        args.output.mkdir(parents=True, exist_ok=False)
        return jobs.execute(*receipts.workload(ROOT), args.output)
    base = ROOT / "original" if args.original else ROOT
    allowed = prescreen.SUPERSEDED if args.original else trial.codes()
    selected = [args.code] if args.code else allowed
    for code in selected:
        require(code in allowed, "unknown original task")
        folder = case_path(base, code)
        _, _, meta = inspect_case(folder)
        if args.name == "fetch":
            for key in ("before", "after"):
                print(code, key, fetch(meta[key], args.cache, online=True).name)
            continue
        proof = evaluate(folder, args.cache, replicate=args.name == "replay")
        saved = read(base / "replay" / (code + ".json"))
        for key in ("before", "after"):
            require(saved[key]["license_sha256"] == proof[key]["license_sha256"], "license mismatch")
            for j, r in enumerate(proof[key]["runs"]):
                require(saved[key]["runs"][j]["values"] == r["values"], "historical replay mismatch")
        if args.name == "witness":
            show(
                {
                    "project": meta["project"],
                    "input": meta["witness"],
                    "affected": proof["before"]["single"],
                    "repaired": proof["after"]["single"],
                    "commit": meta["fix"],
                }
            )
        else:
            if args.output:
                save(args.output / (code + ".json"), proof)
            print(code, "matched", meta["size"], "vectors and", meta["changed"], "differences")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, FileNotFoundError, TimeoutError, FileExistsError) as exc:
        sys.exit(f"Check stopped. {exc}")
