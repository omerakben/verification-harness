"""Study-specific gates built on the generic author, runner and scoring APIs."""

import runpy
from datetime import datetime
from pathlib import Path

from .author import AUTHORS, MODES, adjudicate, assignment, automatic, batches, decode, prompt, task
from .data import BUDGET, canonical, case_path, digest, domain, labels, read, require, save
from .design import CURVE, Design, controls, timed
from .metrics import decision, distribution, edit_probability, score, summarize
from .targets import evaluate, inspect_case, oracle, tables

LOCKS = Path("locks")
ROOT = Path("study")


def lock():
    return read(LOCKS / "sampling.json")


def codes():
    return assignment(lock())


def hash_files(files):
    return {p.as_posix(): digest(p.read_bytes()) for p in sorted(files)}


def save_lock(path, files):
    save(path, hash_files(files), pretty=True)


def confirm(path):
    inventory = read(path)
    require(inventory, "empty inventory")
    for name, expected in inventory.items():
        p = Path(name)
        require(
            not p.is_absolute() and ".." not in p.parts and p.is_file() and not p.is_symlink(),
            f"invalid path {name}",
        )
        require(expected == digest(p.read_bytes()), f"changed {p}")
    return len(inventory)


def assignment_data(root=ROOT):
    alloc = lock()
    cases = []
    for code in assignment(alloc):
        folder = case_path(root, code)
        brief, dims, meta = inspect_case(folder)
        require(read(folder / "initial.json")["fields"] == brief["fields"], "changed fields")
        cases.append((code, brief, dims, meta))
    require(len({m["repo"].casefold() for _, _, _, m in cases}) == len(cases), "duplicate project")
    for group, expected in alloc["pool_sha256"].items():
        start = (root / "sampling" / f"{group}-initial.md").read_bytes()
        require(
            digest(start) == expected
            and (root / "sampling" / f"{group}.md").read_bytes().startswith(start),
            "sampling log",
        )
    return cases


def qualify(root, cache):
    for code, _, _, _ in assignment_data(root):
        proof = evaluate(case_path(root, code), cache)
        save(root / "qualification" / f"{code}.json", proof)
        print(code, "qualified", flush=True)


def generate(root, pict):
    """No earlier build or defect information reaches the conventional generator."""
    for code in codes():
        folder = case_path(root, code)
        brief = read(folder / "brief.json")
        selection = controls(brief, code, pict)
        rule = runpy.run_path(str(folder / "rule.py"))["rule"]
        for arm in ("G", "C", "P"):

            def check(points, rule=rule, brief=brief):
                return [rule(labels(brief, x)) for x in points]

            y, ns = timed(check, selection[arm])
            selection["ns"][arm + "_expectations"] = ns
            selection[arm + "_expected"] = y
        save(root / "controls" / f"{code}.json", selection)
    for key, packet in packets(root):
        target = root / "packets" / f"{key}.txt"
        target.parent.mkdir(exist_ok=True)
        with target.open("xb") as f:
            f.write(packet)


def packets(root):
    data = {}
    for code in codes():
        folder = case_path(root, code)
        brief = read(folder / "brief.json")
        g = read(root / "controls" / f"{code}.json")["G"]
        data[code] = (brief, automatic(g, oracle(folder)))
    for key, mode, group in batches(lock()):
        payload = [task(code, *data[code], mode) for code in group]
        yield key, prompt(payload, mode).encode()


def validate_control(code, brief, data, table):
    design = Design(brief, code)
    g = design.starter()
    c, bound = design.optimize(g)
    require(
        canonical((g, c, bound)) == canonical((data["G"], data["C"], data["objective"])),
        "conventional suite drift",
    )
    full = [tuple(x) for x in data["full"]]
    require(
        len(full) == len(set(full))
        and set(full) <= set(table)
        and design.mask(full)[1] == design.mask(design.grid)[1],
        "PICT coverage",
    )
    reduced = design.extend([], BUDGET, set(full), full=True)
    expanded = design.extend(c, min(max(CURVE), len(table)), full=True)
    require(canonical((reduced, expanded)) == canonical((data["P"], data["extended"])), "priority drift")
    for key in ("G", "C", "P"):
        require(
            [table[tuple(x)] for x in data[key]] == data[key + "_expected"], "wrong conventional check"
        )
    require(all(type(v) is int and v > 0 for v in data["ns"].values()), "conventional time")


def validate_inputs(root):
    for code, brief, dims, meta in assignment_data(root):
        folder = case_path(root, code)
        truth = oracle(folder)
        proof = read(root / "qualification" / f"{code}.json")
        grid = domain(dims)
        require(proof["after"]["runs"][0]["values"] == list(truth.values()), "qualification failed")
        before = proof["before"]["runs"][0]["values"]
        require(
            len(before) == len(grid)
            and 0
            < sum(y != before[i] for i, y in enumerate(truth.values()))
            == meta["changed"]
            <= len(grid) / 5,
            "eligible domain",
        )
        validate_control(code, brief, read(root / "controls" / f"{code}.json"), truth)
    for key, expected in packets(root):
        require((root / "packets" / f"{key}.txt").read_bytes() == expected, "author input drift")


def submissions(root):
    receipts = read(root / "submissions" / "receipts.json")
    answers = {code: {} for code in codes()}
    seen = set()
    for key, mode, group in batches(lock()):
        packet = (root / "packets" / f"{key}.txt").read_bytes()
        for author in AUTHORS:
            name = f"{author}-{key}"
            seen.add(name)
            info = receipts[name]
            output = (root / "submissions" / f"{name}.txt").read_bytes()
            before = datetime.fromisoformat(info["start"])
            after = datetime.fromisoformat(info["end"])
            require(before <= after and before.tzinfo and after.tzinfo, "unusable clock")
            require(
                info["request"] == digest(packet) and info["reply"] == digest(output), "receipt mismatch"
            )
            response = decode(output) if info["status"] == "returned" else {}
            require(info["status"] in ("returned", "failed", "absent"), "delivery state")
            for code in group:
                answers[code][f"{author}.{mode}"] = response.get(code)
    require(set(receipts) == seen | {a + "-original" for a in AUTHORS}, "missing or extra receipt")
    return answers


def suites(root):
    """Build all suites using only released contracts and sealed author packets."""
    allocation = lock()["primary"]
    inputs = submissions(root)
    result = {}
    for code in codes():
        folder = case_path(root, code)
        brief = read(folder / "brief.json")
        selection = read(root / "controls" / f"{code}.json")
        table = oracle(folder)
        tests = {arm: automatic(selection[arm], table) for arm in ("G", "C", "P", "full", "extended")}
        actions = {}
        for author in AUTHORS:
            for mode in MODES:
                key = f"{author}.{mode}"
                record = adjudicate(inputs[code][key], brief, tests["G"], mode)
                tests[key] = record.pop("suite")
                actions[key] = record
        for primary, mode in zip("ADR", MODES, strict=True):
            key = f"{allocation[code]}.{mode}"
            tests[primary] = tests[key]
            actions[primary] = actions[key]
        result[code] = (brief, tests, table, actions)
    return result


def reproduce(root, cache, destination):
    """Fresh process, reverse and interleaved checks plus a separate standalone witness."""
    for code in codes():
        folder = case_path(root, code)
        proof = evaluate(folder, cache, replicate=True)
        previous = read(root / "qualification" / f"{code}.json")
        for key in ("before", "after"):
            require(
                previous[key]["runs"][0]["values"] == proof[key]["runs"][0]["values"],
                "qualification drift",
            )
        tables(folder, proof)
        save(destination / f"{code}.json", proof)
        print(code, "reproduced", flush=True)


def observations(root):
    all_suites = suites(root)
    result = []
    for code, _brief, _dims, meta in assignment_data(root):
        proof = read(root / "replay" / f"{code}.json")
        earlier, later = tables(case_path(root, code), proof)
        for key in ("before", "after"):
            qual = read(root / "qualification" / f"{code}.json")[key]
            require(qual["runs"][0]["values"] == proof[key]["runs"][0]["values"], "build drift")
        _, tests, table, actions = all_suites[code]
        require(table == later, "rule mismatch")
        scores = {
            arm: score(s, earlier, later, budget=len(s) if arm in ("full", "extended") else BUDGET)
            for arm, s in tests.items()
        }
        counts = {
            str(n): score(tests["extended"][:n], earlier, later, budget=n)["selection"]
            for n in CURVE
            if n <= len(earlier)
        }
        random = {}
        for arm in ("A", "R", "claude.edit", "codex.edit"):
            random[arm] = edit_probability(
                len(earlier),
                meta["changed"],
                len(scores["G"]["selected_slots"]),
                actions[arm]["used"],
                scores[arm]["missing"],
            )
        result.append(
            {
                "id": code,
                "project": meta["project"],
                "impact": meta["impact"],
                "primary": lock()["primary"][code],
                "count": len(earlier),
                "changed": meta["changed"],
                "actions": actions,
                "scores": scores,
                "random": random,
                "curve": counts,
            }
        )
    return result


def report(cases):
    totals = {arm: summarize([c["scores"][arm] for c in cases]) for arm in cases[0]["scores"]}
    random = {}
    for arm in cases[0]["random"]:
        probabilities = [c["random"][arm] for c in cases]
        mass = distribution(probabilities)
        random[arm] = {
            "expected": sum(probabilities),
            "mass": mass,
            "at_least_observed": sum(mass[totals[arm]["selection"] :]),
        }
    curve = {}
    for n in CURVE:
        curve[str(n)] = sum(c["curve"].get(str(n), 1) for c in cases)
    return {
        "decision": decision(cases),
        "totals": totals,
        "random": random,
        "curve": curve,
        "complete_grid": sum(c["count"] for c in cases),
        "cases": cases,
    }


def prelock_paths(root):
    paths = []
    for code in codes():
        folder = case_path(root, code)
        paths.extend(
            [
                folder / name
                for name in (
                    "brief.json",
                    "initial.json",
                    "metadata.json",
                    "rule.py",
                    "reading.md",
                    "history.md",
                )
            ]
        )
        paths.append(folder / ("worker.py" if (folder / "worker.py").is_file() else "worker.cjs"))
        paths.extend([root / name / f"{code}.json" for name in ("qualification", "controls")])
    paths.extend(root / "packets" / f"{name}.txt" for name, _, _ in batches(lock()))
    paths.extend(
        root / "sampling" / f"{group}{suffix}.md" for group in "ABC" for suffix in ("-initial", "")
    )
    return paths


def submission_paths(root):
    return [
        root / "submissions" / "receipts.json",
        *(root / "submissions" / f"{author}-original.txt" for author in AUTHORS),
    ] + [
        root / "submissions" / f"{author}-{name}.txt"
        for name, _, _ in batches(lock())
        for author in AUTHORS
    ]
