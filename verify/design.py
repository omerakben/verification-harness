"""Conventional suite selection. This module has no access to the historical answers."""

import itertools
import math
import re
import tempfile
from pathlib import Path
from time import perf_counter_ns

from .data import BUDGET, EDITS, Vector, domain, legal, require, stable, validate
from .runner import run

PICT_VERSION = "77dfe5117b8191330f842a21ce8512ed53dde948"
CURVE = (8, 12, 16, 24, 32, 48, 64, 128)
WEIGHTS = (120, 30, 5, 4, 6, 4)


def _kind(label):
    if not label:
        return "empty"
    if not label.strip():
        return "space"
    if re.fullmatch(r"[+-]?\d+(?:\.\d+)?", label, re.ASCII):
        return "zero" if not label.strip("+-.0") else ("negative" if label[0] == "-" else "positive")
    if not label.isascii():
        return "unicode"
    if label.isalpha():
        return "letters"
    if label.isalnum():
        return "mixed"
    return "symbol"


def _span(i, n):
    return 0 if i == 0 else 2 if i == n - 1 else 1


def _features(x: Vector, fields):
    names = [(j, i) for j, i in enumerate(x)]
    edges = []
    types = []
    lengths = []
    for j, i in names:
        values = fields[j]["values"]
        edges.append((j, _span(i, len(values))))
        types.append((j, _kind(values[i])))
        sizes = sorted({len(v) for v in values})
        lengths.append((j, _span(sizes.index(len(values[i])), len(sizes))))
    return (
        names,
        itertools.combinations(names, 2),
        itertools.combinations(edges, 2),
        itertools.combinations(names, 3),
        itertools.combinations(types, 2),
        itertools.combinations(lengths, 2),
    )


class Design:
    """Weighted set coverage, using integers as bit sets of visited interactions."""

    def __init__(self, brief, code):
        self.dims = validate(brief)
        self.grid = domain(self.dims)
        self.code = code
        self.features = {}
        ids = [{} for _ in WEIGHTS]
        for x in self.grid:
            self.features[x] = tuple(
                sum(1 << store.setdefault(key, len(store)) for key in group)
                for group, store in zip(_features(x, brief["fields"]), ids, strict=True)
            )
        self.bound = sum(
            w * min(len(store), BUDGET * bits.bit_count())
            for w, store, bits in zip(WEIGHTS, ids, self.features[self.grid[0]], strict=True)
        )
        self.order = sorted(self.grid, key=lambda x: stable("coverage-03", code, x))
        self.rank = {x: j for j, x in enumerate(self.order)}

    def mask(self, rows):
        covered = [0] * len(WEIGHTS)
        for x in rows:
            for j, b in enumerate(self.features[x]):
                covered[j] |= b
        return covered

    def objective(self, rows):
        return sum(w * bits.bit_count() for w, bits in zip(WEIGHTS, self.mask(rows), strict=True))

    def extend(self, rows, target, pool=None, *, full=False, offset=0):
        """Greedy marginal gains, with a rotated stable order to break exact ties."""
        taken = list(rows)
        ranking = self.order[offset:] + self.order[:offset]
        candidates = [x for x in ranking if (pool is None or x in pool) and x not in taken]
        require(len(taken) <= target <= len(taken) + len(candidates), "invalid design size")
        covered = self.mask(taken)
        while len(taken) < target:
            a, b, c, d, e, f = covered
            best = -1
            for x in candidates:
                i, j, k, p, q, r = self.features[x]
                gain = 120 * (i & ~a).bit_count() + 30 * (j & ~b).bit_count() + 5 * (k & ~c).bit_count()
                if full:
                    gain += 4 * (p & ~d).bit_count() + 6 * (q & ~e).bit_count() + 4 * (r & ~f).bit_count()
                if gain > best:
                    best, winner = gain, x
            taken.append(winner)
            candidates.remove(winner)
            for j, bits in enumerate(self.features[winner]):
                covered[j] |= bits
        return taken

    def starter(self):
        return self.extend([], BUDGET)

    def optimize(self, starter):
        """Search all removable subsets of size 1–3. New cases must be outside G."""
        require(len(starter) == len(set(starter)) == BUDGET, "invalid starter")
        pool = set(self.grid) - set(starter)
        top = tuple(starter)
        best = self.objective(top)
        visited = 1
        for size in range(1, EDITS + 1):
            for slots in itertools.combinations(range(BUDGET), size):
                keep = [x for j, x in enumerate(starter) if j not in slots]
                for turn in range(3):
                    start = int(stable("rotate", self.code, slots, turn)[:12], 16) % len(self.grid)
                    extra = self.extend(keep, BUDGET, pool, full=True, offset=start)[len(keep) :]
                    trial = list(starter)
                    for pos, new in zip(slots, extra, strict=True):
                        trial[pos] = new
                    score = self.objective(trial)
                    visited += 1
                    if score > best:
                        best, top = score, tuple(trial)
        return list(top), {
            "evaluated": visited,
            "starter": self.objective(starter),
            "optimized": best,
            "upper_bound": self.bound,
        }

    def pict(self, executable):
        """PICT on anonymous categorical factors. Re-rank the full cover before capping."""
        rows = [f"F{j}: " + ",".join(map(str, range(n))) for j, n in enumerate(self.dims)]
        with tempfile.TemporaryDirectory() as temp:
            model = Path(temp) / "model.txt"
            model.write_text("\n".join(rows) + "\n", encoding="utf8")
            output, elapsed = run(
                [str(Path(executable).resolve()), str(model), "/o:2", "/r:307", "/b:32", "/t:1"], b""
            )
        lines = output.decode().splitlines()
        require(lines[0].split() == [f"F{j}" for j in range(len(rows))], "PICT header")
        suite = [tuple(map(int, line.split())) for line in lines[1:]]
        require(all(legal(x, self.dims) for x in suite) and len(suite) == len(set(suite)), "PICT domain")
        require(self.mask(suite)[1] == self.mask(self.grid)[1], "PICT left uncovered pairs")
        return suite, elapsed


def timed(fn, *args, **kwargs):
    start = perf_counter_ns()
    value = fn(*args, **kwargs)
    return value, perf_counter_ns() - start


def controls(brief, code, pict):
    design, prepare = timed(Design, brief, code)
    starter, g = timed(design.starter)
    (optimized, objective), c = timed(design.optimize, starter)
    (all_pairs, pict_ns), p = timed(design.pict, pict)
    reduced, rank = timed(design.extend, [], BUDGET, set(all_pairs), full=True)
    curve, expand = timed(design.extend, optimized, min(max(CURVE), math.prod(design.dims)), full=True)
    return {
        "G": starter,
        "C": optimized,
        "P": reduced,
        "full": all_pairs,
        "extended": curve,
        "objective": objective,
        "ns": {
            "prepare": prepare,
            "G": g,
            "C": c,
            "pict_full": p,
            "pict_process": pict_ns,
            "prioritize": rank,
            "extend": expand,
        },
    }
