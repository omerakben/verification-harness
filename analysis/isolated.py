"""Optional direct suite-level verification using locally cached historical sources.

Run after 'python3 -m verify fetch' and 'python3 -m verify fetch --original'.
Inspect sources before running. Requires Python 3.12+, a recent Node.js and POSIX.
No network fetches or inference here. Only deterministic comparisons are emitted.
"""

import ast
import sys
import tempfile
from pathlib import Path

from verify import archive, prescreen, targets, trial
from verify.data import canonical, case_path, digest, labels, parse, read, require, stable
from verify.runner import run

# The unmodified Python worker gets its actual arguments. Inspect the module it
# loaded in that same process after running a standalone example. Nothing about
# the output path is persisted except the path relative to the extracted tree.
INSPECT = """
import json, pathlib, runpy, sys
worker, root, module = sys.argv[1:]
sys.argv = [worker, root]
runpy.run_path(worker,run_name="__main__")
p = pathlib.Path(sys.modules[module].__file__).resolve()
print()
print(json.dumps(p.relative_to(pathlib.Path(root).resolve()).as_posix()))
"""


def imported(folder, root, meta, which):
    worker = folder / "worker.py"
    tree = ast.parse(worker.read_text())
    modules = []
    for node in tree.body:
        if isinstance(node, ast.ImportFrom):
            modules.append(node.module)
        elif isinstance(node, ast.Import):
            modules.extend(a.name for a in node.names)
    external = [n for n in modules if n.split(".")[0] not in sys.stdlib_module_names]
    require(len(external) == 1, "one primary library expected")
    raw, _ = run(
        [
            sys.executable,
            "-I",
            "-B",
            "-S",
            "-c",
            INSPECT,
            str(worker.resolve()),
            str(root.resolve()),
            external[0],
        ],
        canonical([meta["witness"]]),
        protected=True,
    )
    result, entry = raw.splitlines()
    require(parse(result) == [meta["wrong" if which == "before" else "right"]], "single example drift")
    path = parse(entry)
    require((root / path).resolve().is_relative_to(root.resolve()), "module origin")
    return {"file": path, "sha256": digest((root / path).read_bytes())}


def check(root, code, suites, cache):
    folder = case_path(root, code)
    brief, _, meta = targets.inspect_case(folder)
    proof = read(root / "replay" / (code + ".json"))
    observed = targets.tables(folder, proof)
    results = {}
    for version, values in zip(("before", "after"), observed, strict=True):
        info = meta[version]
        source = archive.fetch(info, cache)
        record = {"suites": {}}
        with tempfile.TemporaryDirectory(prefix="vh-check-") as tmp:
            lib = archive.extract(source, info, Path(tmp) / "source")
            if (folder / "worker.py").exists():
                record["module"] = imported(folder, lib, meta, version)
            for arm in sorted(suites, key=lambda arm: stable("isolation", code, arm, version)):
                rows = suites[arm]
                points = [tuple(r["x"]) for r in rows]
                actual, _ = targets.worker(folder, lib, [labels(brief, point) for point in points])
                require(actual == [values[x] for x in points], "suite order changed a result")
                record["suites"][arm] = {"observations": len(actual), "sha256": digest(canonical(actual))}
        results[version] = record
    return results


def isolated(cache=Path(".cache")):
    work = trial.suites(trial.ROOT)
    output = {}
    for code, (_, tests, _, _) in work.items():
        arms = {k: tests[k] for k in ("G", "C", "A", "D", "R", "P", "full")}
        arms["C32"] = tests["extended"][:32]
        output[code] = check(trial.ROOT, code, arms, cache)
    prior = trial.ROOT / "original"
    for code in prescreen.SUPERSEDED:
        output["original-" + code] = check(prior, code, {}, cache)
    return output


if __name__ == "__main__":
    print(canonical(isolated()).decode())
