"""Offline pilot coordinator. Run from the source tree with Python 3.12 or newer."""

import argparse
import sys
from pathlib import Path

from verify.data import canonical, require

from .cases import starter
from .workspace import Pilot, source_file


def _run(args):
    if args.command == "starter":
        return starter(source_file(args.source))
    if args.command == "init":
        source = source_file(args.cases) if args.cases else None
        require(args.rehearsal or type(source) is dict, "invalid case file")
        pilot = Pilot.create(args.work, source=source, seed=args.seed)
        return {"rehearsal": pilot.rehearsal, "allocation": pilot.commitment}
    pilot = Pilot.open(args.work)
    if args.command == "simulate":
        return {"rehearsal": True, "examples_created": pilot.simulate(args.phase)}
    if args.command == "prepare":
        return {
            "rehearsal": pilot.rehearsal,
            "authors": pilot.prepare(allow_missing=args.allow_missing),
        }
    final, report = pilot.score(allow_missing=args.allow_missing)
    return {"rehearsal": pilot.rehearsal, "score": final, "gate": report["gate"]}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="command", required=True)
    public = commands.add_parser("starter", help="emit the anonymous starter for AI proposals")
    public.add_argument("source", type=Path)
    init = commands.add_parser("init", help="allocate an offline pilot in a new folder")
    init.add_argument("work", type=Path)
    source = init.add_mutually_exclusive_group(required=True)
    source.add_argument("--rehearsal", action="store_true")
    source.add_argument("--cases", type=Path)
    init.add_argument("--seed", type=int, help="optional deterministic rehearsal seed")
    simulate = commands.add_parser("simulate", help="fill missing rehearsal returns only")
    simulate.add_argument("work", type=Path)
    simulate.add_argument("phase", choices=["authors", "downstream"])
    for command, help_text in (
        ("prepare", "seal authors and release masked review and maintenance packets"),
        ("score", "seal downstream returns and independently score all six projects"),
    ):
        sub = commands.add_parser(command, help=help_text)
        sub.add_argument("work", type=Path)
        sub.add_argument(
            "--allow-missing", action="store_true", help="permanently count absent returns as missing"
        )
    args = cli.parse_args()
    try:
        result = _run(args)
    except OSError as exc:
        cli.error(exc.strerror or "file error")
    except (ValueError, OverflowError, RecursionError) as exc:
        cli.error(str(exc))
    sys.stdout.buffer.write(canonical(result) + b"\n")


if __name__ == "__main__":
    main()
