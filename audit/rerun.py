"""Run the independent closed-panel recount without rewriting the previous snapshot.

Run from the study root with Python 3.12 in isolated mode and bytecode disabled.
Optionally pass a new output directory to retain the generated JSON artifacts.
The companion scripts work in a temporary directory. Pass --jobs --anchor
SHA256 to independently reconstruct review and maintenance from raw receipts. No
historical library, model client, study harness or worker is launched.
"""

import argparse
import json
import shutil
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory


def read(p):
    return json.loads(p.read_text(encoding="utf-8"))


def execute(work, module):
    subprocess.run(
        [sys.executable, "-I", "-B", "-S", str(work / module)], check=True, stdout=subprocess.DEVNULL
    )


def compare_ledger(actual, expected):
    def exact(row):
        return json.dumps(row, sort_keys=True, allow_nan=False, separators=(",", ":"))

    if not isinstance(expected, list) or len(actual) != 540 or len(expected) != len(actual):
        raise ValueError("Expected 540 physical jobs.")
    for index, (new, saved) in enumerate(zip(actual, expected, strict=True), 1):
        if exact(new) != exact(saved):
            raise ValueError(f"Reconstructed job {index} differs from the published record.")


def bound(record, expected):
    if sha256(record).hexdigest() != expected:
        raise ValueError("Evidence digest mismatch.")
    return json.loads(record)


def compare_jobs(source, work, anchor):
    manifest = bound(Path("locks/evidence.json").read_bytes(), anchor)
    bound(Path("locks/submissions.json").read_bytes(), manifest["locks/submissions.json"])
    path = work / "downstream.json"
    with path.open("xb") as output:
        subprocess.run(
            [
                sys.executable,
                "-I",
                "-B",
                "-S",
                str(source / "jobs.py"),
                "--rows",
                str(work / "row-reconstruction.json"),
                "--receipts",
                "study/jobs.jsonl",
            ],
            check=True,
            stdout=output,
        )
    # Hash the independent recount before opening the publisher's job scores.
    fingerprint = sha256(path.read_bytes()).hexdigest()
    recovered = read(path)
    if recovered["receipts_sha256"] != manifest["study/jobs.jsonl"]:
        raise ValueError("Raw receipt digest mismatch.")
    for code, digest in recovered["inputs"]["replay_sha256"].items():
        if digest != manifest[f"study/replay/{code}.json"]:
            raise ValueError(f"Unbound replay for {code}.")
    expected = bound(Path("study/review.json").read_bytes(), manifest["study/review.json"])
    compare_ledger(recovered["ledger"], expected)
    print("Matched 540 physical jobs including measured durations in nanoseconds.")
    print("Recount SHA-256", fingerprint)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Create a new directory for JSON evidence.")
    parser.add_argument(
        "--jobs", action="store_true", help="Reconstruct 540 jobs and compare the ledger."
    )
    parser.add_argument("--anchor", help="External SHA-256 of locks/evidence.json for --jobs.")
    args = parser.parse_args()
    if bool(args.anchor) != args.jobs:
        parser.error("Pass --jobs and --anchor SHA256 together.")
    if args.output and args.output.exists():
        parser.error("Choose a new directory to avoid replacing existing evidence.")
    source = Path(__file__).resolve().parent
    with TemporaryDirectory(prefix="recount-") as temp:
        work = Path(temp)
        for module in ("design.py", "recount.py", "compare.py", "optimizer.py"):
            shutil.copyfile(source / module, work / module)
        execute(work, "recount.py")
        # Commit to the new score files before the comparison sees published scores.
        snapshot = {
            p.name: sha256(p.read_bytes()).hexdigest()
            for p in sorted(work.iterdir())
            if p.suffix == ".json" or p.name in ("design.py", "recount.py")
        }
        (work / "frozen.json").write_text(json.dumps(snapshot, indent=2) + "\n")
        execute(work, "compare.py")
        execute(work, "optimizer.py")
        if args.jobs:
            compare_jobs(source, work, args.anchor)
        result = read(work / "independent.json")
        compared = read(work / "comparison.json")
        controls = read(work / "optimizer.json")
        print(
            "Matched",
            compared["case_scores"],
            "main and",
            compared["superseded_scores"],
            "superseded case scores.",
        )
        print(
            "Verified",
            controls["domains"],
            "optimizer designs after independently evaluating",
            controls["candidates"],
            "candidates.",
        )
        print("A versus C", result["primary_contrasts"]["common"], result["inference"])
        for base, row in result["append"].items():
            print(
                "Append to",
                base,
                row["added"],
                "rows.",
                row["assistant"]["delivered"],
                "assistant detections and",
                row["conventional"]["delivered"],
                "greedy detections.",
            )
        if args.output:
            args.output.mkdir(parents=True, exist_ok=False)
            for p in work.glob("*.json"):
                shutil.copyfile(p, args.output / p.name)


if __name__ == "__main__":
    main()
