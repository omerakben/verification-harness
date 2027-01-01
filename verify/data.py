"""File formats and finite domains. No model or implementation access."""

import hashlib
import itertools
import json
import math
import re
from pathlib import Path

BUDGET = 8
EDITS = 3
MAX_BYTES = 1_048_576
type Vector = tuple[int, ...]
type Suite = list[dict]
type Table = dict[Vector, str]


def require(ok: bool, message: str) -> None:
    if not ok:
        raise ValueError(message)


def _pairs(items):
    result = dict(items)
    require(len(result) == len(items), "duplicate JSON key")
    return result


def _reject_constant(string):
    raise ValueError(f"unexpected JSON constant {string}")


def parse(data: str | bytes):
    if isinstance(data, bytes):
        data = data.decode("utf-8")
    result = json.loads(data, object_pairs_hook=_pairs, parse_constant=_reject_constant)
    canonical(result)  # check for invalid Unicode, infinities
    return result


def canonical(obj) -> bytes:
    return json.dumps(
        obj, ensure_ascii=False, allow_nan=False, separators=(",", ":"), sort_keys=True
    ).encode()


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def stable(*values) -> str:
    return digest(canonical(values))


def read(path: Path):
    return parse(path.read_bytes())


def save(path: Path, obj, *, pretty=False):
    """Write once. Refuse to overwrite an earlier run or incomplete attempt."""
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (
        json.dumps(obj, indent=2, sort_keys=True, allow_nan=False, ensure_ascii=False).encode()
        if pretty
        else canonical(obj)
    )
    with path.open("xb") as fp:
        fp.write(data + b"\n")


def text(value, limit=256):
    return type(value) is str and len(value) <= limit


def shape(brief: dict) -> Vector:
    return tuple(len(f["values"]) for f in brief["fields"])


def validate(brief: dict) -> Vector:
    require(type(brief) is dict and set(brief) == {"title", "rule", "fields"}, "brief shape")
    require(text(brief["title"], 160) and brief["title"].strip(), "title")
    require(text(brief["rule"], 3000) and brief["rule"].strip(), "rule")
    fields = brief["fields"]
    require(type(fields) is list and 3 <= len(fields) <= 4, "field count")
    names = set()
    for f in fields:
        require(type(f) is dict and set(f) == {"name", "values"}, "field shape")
        name, values = f["name"], f["values"]
        require(text(name, 64) and name.strip() and name not in names, "field name")
        names.add(name)
        require(type(values) is list and 4 <= len(values) <= 6, "option count")
        require(all(text(v, 128) for v in values) and len(set(values)) == len(values), "options")
    dims = shape(brief)
    require(64 <= math.prod(dims) <= 625, "domain size")
    return dims


def domain(dims: Vector) -> list[Vector]:
    return list(itertools.product(*(range(n) for n in dims)))


def legal(x, dims: Vector) -> bool:
    return (
        type(x) in (list, tuple)
        and len(x) == len(dims)
        and all(type(i) is int and 0 <= i < n for i, n in zip(x, dims, strict=True))
    )


def labels(brief, x: Vector) -> list[str]:
    return [f["values"][i] for f, i in zip(brief["fields"], x, strict=True)]


def live_dimensions(table: Table, dims: Vector) -> bool:
    """Each dimension must change the contract somewhere with the rest fixed."""
    return all(
        any(y != table[x[:i] + (0,) + x[i + 1 :]] for x, y in table.items()) for i in range(len(dims))
    )


def case_path(root: Path, code: str) -> Path:
    require(re.fullmatch(r"[a-z][0-9]{2}", code) is not None, "case code")
    return root / "cases" / code


def row(slot: int, x, expected: str) -> dict:
    return {"slot": slot, "x": list(x), "expect": expected}


def proper(item, dims) -> bool:
    return (
        type(item) is dict
        and set(item) == {"slot", "x", "expect"}
        and type(item["slot"]) is int
        and 1 <= item["slot"] <= BUDGET
        and legal(item["x"], dims)
        and text(item["expect"])
    )
