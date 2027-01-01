"""Run the independent closed-panel recount without rewriting the previous snapshot.

Run from the study root with Python 3.12 in isolated mode and bytecode disabled.
Optionally pass a new output directory to retain the generated JSON artifacts.
Only the four companion audit scripts are copied and executed in a temporary
directory. No historical library, model client, project module or executable
under test is launched.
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Create a new directory for JSON evidence.")
    args = parser.parse_args()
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
