"""Run public, inert historical examples in fresh processes and qualify whole grids."""

import re
import runpy
import shutil
import sys
import tempfile
from pathlib import Path

from .archive import extract, fetch, pin
from .data import (
    Table,
    canonical,
    digest,
    domain,
    labels,
    live_dimensions,
    parse,
    read,
    require,
    text,
    validate,
)
from .runner import run


def inspect_case(folder: Path):
    brief = read(folder / "brief.json")
    dims = validate(brief)
    meta = read(folder / "metadata.json")
    require(
        set(meta)
        == {
            "repo",
            "project",
            "fix",
            "parent",
            "before",
            "after",
            "license",
            "impact",
            "reason",
            "witness",
            "wrong",
            "right",
            "changed",
            "size",
        },
        "metadata fields",
    )
    require(meta["impact"] in ("standard", "high") and meta["reason"], "severity")
    require(re.fullmatch(r"[\w.-]+/[\w.-]+", meta["repo"]), "repository")
    for key in ["parent", "fix"]:
        require(re.fullmatch("[0-9a-f]{40}", meta[key]), "git commit")
    require(
        meta["parent"] != meta["fix"] and meta["before"]["sha256"] != meta["after"]["sha256"],
        "distinct revisions",
    )
    for key in ["before", "after"]:
        pin(meta[key])
        commit = meta["parent" if key == "before" else "fix"]
        require(
            meta[key]["url"] == f"https://codeload.github.com/{meta['repo']}/tar.gz/{commit}",
            "revision URL mismatch",
        )
    require(
        (folder / "history.md").is_file()
        and (folder / "worker.py").is_file() != (folder / "worker.cjs").is_file(),
        "expected one worker and an attribution",
    )
    return brief, dims, meta


def oracle(folder: Path) -> Table:
    brief = read(folder / "brief.json")
    dims = validate(brief)
    rule = runpy.run_path(str(folder / "rule.py"))["rule"]
    table = {x: rule(labels(brief, x)) for x in domain(dims)}
    require(all(text(y) for y in table.values()), "rule must return short strings")
    require(live_dimensions(table, dims), "redundant field")
    require(all(rule(labels(brief, x)) == table[x] for x in reversed(table)), "unstable rule")
    return table


def worker(folder, root, vectors):
    if (folder / "worker.py").exists():
        args = [sys.executable, "-I", "-B", "-S", str((folder / "worker.py").resolve())]
    else:
        node = shutil.which("node")
        require(node is not None, "Node.js required")
        args = [str(Path(node).resolve()), str((folder / "worker.cjs").resolve())]
    output, elapsed = run([*args, str(root.resolve())], canonical(vectors), protected=True)
    data = parse(output)
    require(
        type(data) is list and len(data) == len(vectors) and all(text(y) for y in data),
        "malformed worker output",
    )
    return data, elapsed


def evaluate(folder: Path, cache: Path, *, replicate=False):
    """Run every input on both builds. Reproduction adds two differently ordered old runs."""
    brief, dims, meta = inspect_case(folder)
    grid = domain(dims)
    vectors = [labels(brief, x) for x in grid]
    expected = list(oracle(folder).values())
    proof = {}
    for version in ("before", "after"):
        info = meta[version]
        path = fetch(info, cache)
        with tempfile.TemporaryDirectory(prefix="vh-source-") as d:
            root = extract(path, info, Path(d) / "tree")
            rounds = []
            orders = [list(range(len(grid)))]
            if replicate and version == "before":
                orders.extend([orders[0][::-1], orders[0][1::2] + orders[0][::2]])
            for order in orders:
                data, ns = worker(folder, root, [vectors[i] for i in order])
                values = [None] * len(data)
                for i, v in zip(order, data, strict=True):
                    values[i] = v
                if version == "after" and values != expected:
                    diffs = [i for i, v in enumerate(values) if v != expected[i]]
                    raise ValueError(f"rule disagrees on {len(diffs)} cells, first indices {diffs[:4]}")
                if rounds:
                    require(rounds[0]["values"] == values, "nonreproducible earlier output")
                rounds.append({"order": digest(canonical(order)), "elapsed_ns": ns, "values": values})
            witness, ns = worker(folder, root, [meta["witness"]])
            require(
                witness == [meta["wrong" if version == "before" else "right"]],
                "standalone witness mismatch",
            )
            proof[version] = {
                "runs": rounds,
                "single": witness[0],
                "single_ns": ns,
                "license_sha256": digest((root / info["license"]).read_bytes()),
            }
    changed = [i for i, y in enumerate(proof["before"]["runs"][0]["values"]) if y != expected[i]]
    require(
        len(grid) == meta["size"] and 0 < len(changed) == meta["changed"] <= len(grid) / 5,
        "eligibility mismatch",
    )
    require(
        vectors.index(meta["witness"]) in changed and meta["wrong"] != meta["right"],
        "witness outside affected set",
    )
    require(
        proof["before"]["runs"][0]["values"][vectors.index(meta["witness"])] == meta["wrong"],
        "witness order dependence",
    )
    return proof


def tables(folder, proof) -> tuple[Table, Table]:
    """Recount trusted saved observations without executing any historical worker."""
    brief, dims, meta = inspect_case(folder)
    grid = domain(dims)
    orders = [list(range(len(grid)))]
    orders += [orders[0][::-1], orders[0][1::2] + orders[0][::2]]
    tables = []
    for key, count in (("before", 3), ("after", 1)):
        record = proof[key]
        runs = record["runs"]
        require(len(runs) == count and record["single_ns"] > 0, "incomplete proof")
        for run_info, order in zip(runs, orders[:count], strict=True):
            require(
                run_info["order"] == digest(canonical(order)) and run_info["elapsed_ns"] > 0,
                "process order or time",
            )
            require(
                run_info["values"] == runs[0]["values"] and all(text(v) for v in run_info["values"]),
                "replicate mismatch",
            )
        table = dict(zip(grid, runs[0]["values"], strict=True))
        x = next(x for x in grid if labels(brief, x) == meta["witness"])
        require(
            table[x] == record["single"] == meta["wrong" if key == "before" else "right"],
            "inconsistent witness",
        )
        tables.append(table)
    old, repaired = tables
    changed = sum(old[x] != repaired[x] for x in grid)
    require(
        0 < changed == meta["changed"] <= len(grid) / 5 and meta["size"] == len(grid), "incorrect count"
    )
    require(repaired == oracle(folder), "expected result mismatch")
    return old, repaired
