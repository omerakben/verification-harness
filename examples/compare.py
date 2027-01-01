"""Compare a saved reply or a trusted local adapter against a new finite grid.

The private key contains only data. Do not give it to the author. With no
reply, only the author packet is emitted. Read examples/README.md first.
"""

import argparse
import json
import math
import os
import sys
from contextlib import nullcontext
from pathlib import Path

from kit.cases import _case
from verify import author, example
from verify.data import MAX_BYTES, canonical, digest, parse, require
from verify.metrics import score


def synthetic():
    old, new, _ = example.fixture()
    return {
        "brief": example.BRIEF,
        "oracle": list(new.values()),
        "affected": [list(old.values()) for _ in range(3)],
        "repaired": list(new.values()),
    }


def prepare(key, mode):
    require(
        type(key) is dict and set(key) == {"brief", "oracle", "affected", "repaired"},
        "expected a private key with brief, oracle, affected and repaired",
    )
    # Reuse the human pilot's domain checks, stable seed and complete grid tests.
    # The private project label, impact and proposed edits play no part in selection.
    case = _case({**key, "project": "local", "impact": "standard", "suggestions": []})
    request = author.task("trial", case.brief, case.starter, mode)
    return case, request


def grade(case, mode, reply):
    response = author.adjudicate(author.decode(reply).get("trial"), case.brief, case.starter, mode)
    suites = {"candidate": response["suite"], "optimizer": case.optimizer, "starter": case.starter}
    return {
        "mode": mode,
        "candidate": response,
        "conventional": {"starter": case.starter, "optimizer": case.optimizer},
        "scores": {name: score(rows, case.old, case.new) for name, rows in suites.items()},
    }


def capped(path, size):
    with path.open("rb") as stream:
        raw = stream.read(size + 1)
    require(len(raw) <= size, "input file too large")
    return raw


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    source = cli.add_mutually_exclusive_group(required=True)
    source.add_argument("--key", type=Path, help="private JSON grid with three affected runs")
    source.add_argument("--demo", action="store_true", help="use invented inventory data")
    source.add_argument("--example-key", action="store_true", help="write the synthetic key to stdout")
    cli.add_argument("--mode", choices=author.MODES, default="edit")
    cli.add_argument("--timeout", type=float, default=30)
    cli.add_argument("--save-reply", type=Path, help="new private destination, before --adapter")
    response = cli.add_mutually_exclusive_group()
    response.add_argument(
        "--reply", type=Path, help="a saved author response, without executing a program"
    )
    response.add_argument(
        "--adapter", nargs=argparse.REMAINDER, help="trusted absolute executable plus arguments"
    )
    args = cli.parse_args()
    require(not args.save_reply or args.adapter is not None, "--save-reply requires --adapter")
    if args.example_key:
        require(
            args.reply is None and args.adapter is None, "choose only --example-key to print the fixture"
        )
        print(json.dumps(synthetic(), indent=2))
        return
    require(math.isfinite(args.timeout) and args.timeout > 0, "expected positive finite timeout")
    key = synthetic() if args.demo else parse(capped(args.key, 8 * MAX_BYTES))
    case, request = prepare(key, args.mode)
    prompt = author.prompt([request], args.mode).encode("utf-8")
    if args.reply is None and args.adapter is None:
        sys.stdout.buffer.write(prompt)
        return
    elapsed = None
    if args.reply is not None:
        blob = capped(args.reply, MAX_BYTES)
    else:
        require(args.adapter, "missing adapter executable")
        reserved = nullcontext()
        if args.save_reply:
            # Reserve exclusively before launching. A failed process leaves an empty marker.
            reserved = os.fdopen(
                os.open(args.save_reply, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb"
            )
        with reserved as target:
            blob, elapsed = author.send_to_process(
                args.adapter[0], args.adapter[1:], [request], args.mode, timeout=args.timeout
            )
            if target is not None:
                target.write(blob)
    result = grade(case, args.mode, blob)
    result.update(
        prompt_sha256=digest(prompt),
        reply_sha256=digest(blob),
        canonical_key_sha256=digest(canonical(key)),
        elapsed_ns=elapsed,
        source="synthetic" if args.demo else "user supplied",
    )
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RecursionError) as exc:
        sys.exit(f"Example stopped. {exc}")
