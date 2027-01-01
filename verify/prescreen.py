"""Reconstruct the pre-enrollment snapshot and run the four superseded edit tasks."""

from .author import AUTHORS, adjudicate, automatic, decode, prompt, task
from .data import canonical, case_path, digest, read, require, save
from .design import controls
from .metrics import paired, score
from .targets import evaluate, oracle, tables
from .trial import LOCKS, codes, lock, validate_control

SUPERSEDED = ("t01", "t11", "t12", "t16")


def initial_files(root):
    source = root / "original"
    paths = {name + ".md": source / (name + ".md") for name in "ABC"}
    for code in codes():
        q = f"qualification/{code}.json"
        paths[q] = source / q
        folder = case_path(source if code in SUPERSEDED else root, code)
        worker = "worker.py" if (folder / "worker.py").is_file() else "worker.cjs"
        for name in (
            "brief.json",
            "initial.json",
            "history.md",
            "reading.md",
            "metadata.json",
            "rule.py",
            worker,
        ):
            paths[f"cases/{code}/{name}"] = folder / name
    return paths


def audit(root):
    data = read(LOCKS / "prescreen.json")
    files = initial_files(root)
    values = {name: digest(file.read_bytes()) for name, file in files.items()}
    require(
        len(values) == data["files"] and digest(canonical(values)) == data["root"],
        "prescreen data changed",
    )
    for group in "ABC":
        require(values[group + ".md"] == data["logs"][group], "prescreen chronology")
        require(
            (root / "sampling" / (group + ".md"))
            .read_bytes()
            .startswith(files[group + ".md"].read_bytes()),
            "changed log",
        )
    return len(files)


def packet(root):
    source = root / "original"
    requests = []
    for code in SUPERSEDED:
        folder = case_path(source, code)
        brief = read(folder / "brief.json")
        table = oracle(folder)
        record = read(source / "controls" / (code + ".json"))
        validate_control(code, brief, record, table)
        requests.append(task(code, brief, automatic(record["G"], table), "edit"))
    return prompt(requests, "edit").encode()


def generate_original(root, pict):
    source = root / "original"
    for code in SUPERSEDED:
        folder = case_path(source, code)
        brief = read(folder / "brief.json")
        table = oracle(folder)
        data = controls(brief, code, pict)
        for arm in ("C", "G", "P"):
            data[arm + "_expected"] = [table[tuple(x)] for x in data[arm]]
        save(source / "controls" / (code + ".json"), data)
    with (root / "packets" / "original.txt").open("xb") as fd:
        fd.write(packet(root))


def reproduce_original(root, cache, destination):
    for code in SUPERSEDED:
        folder = case_path(root / "original", code)
        proof = evaluate(folder, cache, replicate=True)
        tables(folder, proof)
        save(destination / (code + ".json"), proof)


def results(root, cases):
    source = root / "original"
    receipts = read(root / "submissions" / "receipts.json")
    raw = packet(root)
    require((root / "packets" / "original.txt").read_bytes() == raw, "superseded request")
    replies = {}
    for author in AUTHORS:
        name = author + "-original"
        output = (root / "submissions" / (name + ".txt")).read_bytes()
        meta = receipts[name]
        require(meta["request"] == digest(raw) and meta["reply"] == digest(output), "superseded receipt")
        replies[author] = decode(output) if meta["status"] == "returned" else {}
    initial = {c["id"]: c["scores"] for c in cases}
    extra = {}
    for code in SUPERSEDED:
        folder = case_path(source, code)
        proof = read(source / "replay" / (code + ".json"))
        old, new = tables(folder, proof)
        for key in ("before", "after"):
            prev = read(source / "qualification" / (code + ".json"))[key]["runs"][0]["values"]
            require(proof[key]["runs"][0]["values"] == prev, "original qualification drift")
        record = read(source / "controls" / (code + ".json"))
        starter = automatic(record["G"], new)
        brief = read(folder / "brief.json")
        lanes = {"C": automatic(record["C"], new), "G": starter}
        edits = {}
        for author in AUTHORS:
            result = adjudicate(replies[author].get(code), brief, starter, "edit")
            lanes[author] = result["suite"]
            edits[author] = result
        lanes["A"] = lanes[lock()["primary"][code]]
        initial[code] = {k: score(v, old, new) for k, v in lanes.items()}
        extra[code] = {"scores": initial[code], "edits": edits}
    return {
        "replacements": extra,
        "initial": {
            field: paired(
                [c["A"][field] for c in initial.values()], [c["C"][field] for c in initial.values()]
            )
            for field in ("selection", "delivered", "usable_hit")
        },
    }
