# Eight-case relation and boundary control

This post hoc exploratory control was designed by a separate Codex agent using only the input contract and synthetic examples. The agent had no access to task descriptions, implementations, model choices or outcomes. The agent sent the SHA-256 of the one frozen algorithm to the evaluator before matching.

`control.py` SHA-256 is `602c4b935b5cae67940f1c75cff68e3f5c5834a83698f40f8ed03b204c77b131`.

## Rule

Treat each field's first option as the reference. Start at the all-reference row. At each of seven further steps score **new** coverage only. Add the following integer weights.

- Give 3 points to each previously unused field index.
- Give each new concrete pair of indices 2 points plus both indices' risk scores. An index gets one point for being first or last, one for any of non-ASCII text, non-alphanumeric text or a signed decimal value of −1, 0 or 1, and one for empty or all-whitespace text.
- Give 8 points per new relation within a field pair. Compare nonempty literals for identity, equality after NFKC, trimming and case folding, or raw containment, in that order. Separately check differences of −1, 0 and 1 between two integers, or between an integer and the other literal's code-point length. Distinguish signs and the side holding the integer for length checks. Recognize optional ASCII signs and 1–32 ASCII digits. This bounds integer conversion.
- Give 2 points to each new combination of first, interior or last positions in a triple of fields.

Require an unused option wherever the count of missing options equals the remaining budget. Break ties by lexicographically smallest index tuple. Remove the selected row. The constraint guarantees full one-way coverage because the missing count can never exceed the remaining budget. If any field is constrained, every feasible combination of the required choices is new. Otherwise any remaining row works. This depends on every combination being legal.

A single relation is worth as much as the highest-weight exact pair. Pair coverage alone treats matching strings and off-by-one inputs just like arbitrary pairs. The coarser triple term rewards combinations of boundaries even when exact triples never repeat. The weights encode judgment. They were fixed without any application feedback. First and last need not correspond to real boundaries. The reference may be atypical, coincidences may be meaningless, and combined changes can mask faults. Full pair coverage is impossible in eight rows for the specified field sizes. The guarantee concerns indices, so duplicated literal values can produce identical rendered inputs.

## Synthetic verification

Python 3.12.16 passed all 77 ordered size combinations in each of six families. Each run checked 462 synthetic grids twice for repeatability, input preservation, anchoring, eight distinct index tuples, types, bounds and full one-way coverage. The all-empty family deliberately tests duplicate literals. The two mixed families are successive draws from one seeded generator. Hash seeds 0 and 777 gave identical results, including the concatenated suite digest `21fae0b5cba3eb9e82363f01d443033e0165a2177c175be3cffdd2f82452a7a2`.

| Family | Distinct exact pairs / 3,048 slots | Distinct boundary triples / 1,816 slots | Relations reached / available |
| --- | ---: | ---: | ---: |
| Opaque | 3,039 | 1,808 | 0 / 0 |
| Numbers | 3,047 | 1,731 | 1,905 / 1,905 |
| Text | 3,045 | 1,641 | 1,092 / 1,143 |
| Duplicates | 3,048 | 1,799 | 0 / 0 |
| Mixed 1 | 3,025 | 1,714 | 1,516 / 1,716 |
| Mixed 2 | 3,023 | 1,708 | 1,544 / 1,779 |

Count distinct features within each grid and each field group, then sum across grids. A slot means one projection of a chosen row, so pair and triple denominators measure repetition among selected rows. The relation denominator counts labels available in the entire product under the algorithm's own definition. These are construction checks. They cannot establish fault detection.

Run the Python block below with Python 3.12 in the same directory as control.py.

```python
from hashlib import sha256
from itertools import combinations, product
from math import prod
from random import Random
from pathlib import Path
from control import choose, _relations, _number

assert sha256(Path("control.py").read_bytes()).hexdigest() == (
    "602c4b935b5cae67940f1c75cff68e3f5c5834a83698f40f8ed03b204c77b131"
)
assert _number("9" * 32) == 10**32 - 1
assert _number("9" * 33) is None
assert _number("１") is None
assert _number(" 1") is None
assert _number("+001") == 1
assert _number("-0") == 0
assert _number("-") is None
assert set(_relations("Ab", "Ab")) == {"equal"}
assert set(_relations(" A ", "a")) == {"fold"}
assert set(_relations("e\u0301", "é")) == {"fold"}
assert set(_relations("ab", "abc")) == {"substring"}
assert set(_relations("2", "a")) == {("length", False, 1)}
assert set(_relations("🚀", "1")) == {("length", True, 0)}
assert set(_relations("1", "2")) == {("neighbor", -1)}
assert set(_relations("", "")) == set()

shapes = [s for n in (3, 4) for s in product(range(4, 7), repeat=n) if prod(s) <= 625]
rng = Random(314159)
pool = [
    "",
    " ",
    "0",
    "-1",
    "+1",
    "2",
    "03",
    "4",
    "a",
    "A",
    " a ",
    "aa",
    "ab",
    "\n",
    "\x00",
    "é",
    "e\u0301",
    "Ｆ",
    "f",
    "１",
    "🚀",
    "9" * 5000,
]
digest = sha256()
assert len(shapes) == 77
for family in ("opaque", "numbers", "text", "duplicates", "mixed1", "mixed2"):
    pairs = triples = relations = possible = 0
    for shape in shapes:
        fields = []
        for i, size in enumerate(shape):
            if family == "opaque":
                f = [f"{i}x{j}" for j in range(size)]
            elif family == "numbers":
                f = ["-1", "0", "1", "02", "+3", "4"][:size]
            elif family == "text":
                f = ["", "a", " A ", "aa", "Å", "Å"][:size]
            elif family == "duplicates":
                f = [""] * size
            else:
                f = rng.sample(pool, size)
            fields.append(f)
        original = [f[:] for f in fields]
        rows = choose(fields)
        assert fields == original and choose(fields) == rows and fields == original
        assert type(rows) is list and len(rows) == len(set(rows)) == 8
        assert rows[0] == (0,) * len(shape)
        assert all(
            type(r) is tuple and len(r) == len(shape) and all(type(x) is int for x in r) for r in rows
        )
        assert all({r[i] for r in rows} == set(range(n)) for i, n in enumerate(shape))
        digest.update(repr(rows).encode("ascii"))
        for i, j in combinations(range(len(shape)), 2):
            pairs += len({(r[i], r[j]) for r in rows})
            possible += len({rel for a, b in product(fields[i], fields[j]) for rel in _relations(a, b)})
            relations += len({rel for r in rows for rel in _relations(fields[i][r[i]], fields[j][r[j]])})
        for group in combinations(range(len(shape)), 3):
            triples += len({tuple((r[i] == shape[i] - 1) - (r[i] == 0) for i in group) for r in rows})
    print(family, pairs, triples, relations, possible)
print(digest.hexdigest())
assert digest.hexdigest() == "21fae0b5cba3eb9e82363f01d443033e0165a2177c175be3cffdd2f82452a7a2"
```
