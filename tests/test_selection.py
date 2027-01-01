"""No network, external model or historical build is needed for these tests."""

import copy
import itertools
import math
import os
import unittest
from pathlib import Path

from verify.author import adjudicate, assignment, batches, decode, prompt, task
from verify.data import canonical, domain, legal, parse, read, shape, validate
from verify.design import Design
from verify.example import BRIEF, fixture
from verify.metrics import (
    decision,
    distribution,
    edit_probability,
    mcnemar,
    paired,
    paired_interval,
    score,
)


class Selection(unittest.TestCase):
    def setUp(self):
        self.old, self.truth, self.start = fixture()
        self.free = [x for x in self.truth if list(x) not in [r["x"] for r in self.start]]

    def edit(self, proposals, mode="edit"):
        return adjudicate({"rows": proposals, "recall": ""}, BRIEF, self.start, mode)

    def test_canonical(self):
        self.assertEqual(canonical({"b": None, "a": "ü"}), b'{"a":"\xc3\xbc","b":null}')
        self.assertEqual(parse(b'"ok"'), "ok")
        for broken in (b'{"a":1,"a":2}', b'{"a":Infinity}', b"1e9999", b"NaN", b'"\\ud800"', b"\x81"):
            with self.subTest(broken=broken), self.assertRaises(ValueError):
                parse(broken)

    def test_validation(self):
        self.assertEqual(validate(BRIEF), (4, 4, 4))
        self.assertFalse(legal([False, 2, 1], (4, 4, 4)))
        self.assertFalse(legal([0.0, 2, 1], (4, 4, 4)))
        self.assertFalse(legal([4, 2, 1], (4, 4, 4)))
        self.assertFalse(legal(["0", 2, 1], (4, 4, 4)))
        for mutation in (["0", "0", "1", "2"], list("abc"), [1, 2, 3, 4]):
            copy_brief = copy.deepcopy(BRIEF)
            copy_brief["fields"][0]["values"] = mutation
            with self.assertRaises(ValueError):
                validate(copy_brief)

    def test_assignment(self):
        lock = read(Path("locks/sampling.json"))
        self.assertEqual(len(assignment(lock)), 18)
        self.assertEqual(len(list(batches(lock))), 22)
        self.assertEqual(sum(mode == "edit" and len(batch) == 1 for _, mode, batch in batches(lock)), 18)
        for group in "ABC":
            self.assertEqual(
                sum(
                    lock["primary"][code] == "claude"
                    for key, code in lock["case_order"].items()
                    if key.startswith(group)
                ),
                3,
            )
        lock["primary"]["t01"] = "codex"
        with self.assertRaises(ValueError):
            assignment(lock)

    def test_prompt_disjoint(self):
        draft = task("z01", BRIEF, self.start, "draft")
        edit = task("z01", BRIEF, self.start, "edit")
        sens = task("z01", BRIEF, self.start, "reverse")
        self.assertNotIn("starter", draft)
        self.assertNotIn("starter", prompt([draft], "draft").lower())
        self.assertEqual(edit["starter"][0][1], sens["starter"][0][1][::-1])
        self.assertEqual(edit["fields"], sens["fields"][::-1])
        self.assertEqual(edit["rule"], draft["rule"])
        self.assertNotIn("metadata", prompt([edit], "edit"))

    def test_parse_once(self):
        self.assertEqual(decode(b'```json\n{"ok":true}\n```'), {"ok": True})
        for raw in [b'{"a":1,"a":2}', b"invalid", b"{}{}", b"[{1}]", b"xxx", b"x" * 1048577, b"[[[]]]"]:
            self.assertEqual(decode(raw), {})

    def test_bad_submission(self):
        self.assertEqual(self.edit([])["suite"], self.start)
        self.assertEqual(adjudicate({}, BRIEF, self.start, "edit")["suite"], [])
        self.assertEqual(self.edit([[0, [9, 2, 1], ""]])["suite"], [])
        self.assertEqual(self.edit([[]] * 4)["suite"], [])
        self.assertEqual(self.edit([[2, self.start[1]["x"], ""]])["suite"], [])
        self.assertEqual(self.edit([], "draft")["errors"], ["missing"] * 8)

    def test_mixed_invalid_costs_slot(self):
        valid = [2, self.free[0], "a"]
        for bad in (
            None,
            [],
            [1, [0, 0, 10], "x"],
            [9, [], ""],
            [3, self.free[0], "b"],
            [1, self.free[1], True],
        ):
            result = self.edit([valid, bad])
            self.assertEqual(len(result["suite"]), 7)
            self.assertEqual(result["used"], 1)
            self.assertEqual(result["attempted"], 2)
        dup = self.edit([valid, valid, [1, self.free[1], "b"]])
        self.assertEqual(len(dup["suite"]), 6)
        self.assertEqual(dup["used"], 1)

    def test_nonrectangular_reverse(self):
        brief = copy.deepcopy(BRIEF)
        brief["fields"][0]["values"].append("E")
        replacement = {"rows": [[3, [1, 1, 4], "E-2"]], "recall": ""}
        result = adjudicate(replacement, brief, self.start, "reverse")
        self.assertEqual(result["suite"][2]["x"], [4, 1, 1])
        self.assertEqual(len(result["suite"]), 8)

    def test_separate_selection_and_assertions(self):
        bad = next(x for x in self.free if self.old[x] != self.truth[x])
        suite = self.edit([[1, bad, self.old[bad]]], "draft")["suite"]
        measured = score(suite, self.old, self.truth)
        self.assertEqual(
            (measured["selection"], measured["delivered"], measured["correct"], measured["complete"]),
            (1, 0, 0, 0),
        )
        self.assertEqual(measured["false_slots"], [1])
        suite[0]["expect"] = self.truth[bad]
        self.assertEqual(score(suite, self.old, self.truth)["delivered"], 1)
        self.assertEqual(score(suite, self.old, self.truth)["usable_hit"], 0)
        self.assertEqual(score([], self.old, self.truth)["selection"], 0)

    def test_optimizer(self):
        design = Design(BRIEF, "demo")
        g = design.starter()
        c, stats = design.optimize(g)
        self.assertEqual(g, Design(BRIEF, "demo").starter())
        self.assertEqual(c, design.optimize(g)[0])
        self.assertEqual(stats["evaluated"], 277)
        self.assertGreaterEqual(stats["optimized"], stats["starter"])
        self.assertLessEqual(stats["optimized"], stats["upper_bound"])
        self.assertLessEqual(len(set(c) - set(g)), 3)
        self.assertEqual(len(set(c)), 8)
        self.assertEqual(set(design.extend(c, 64, full=True)), set(domain(shape(BRIEF))))
        for i in range(3):
            self.assertEqual({x[i] for x in g}, set(range(4)))

    @unittest.skipUnless(os.environ.get("VH_TEST_PICT"), "optional PICT executable")
    def test_pict(self):
        design = Design(BRIEF, "demo")
        suite, ns = design.pict(os.environ["VH_TEST_PICT"])
        self.assertGreater(ns, 0)
        self.assertEqual(suite, design.pict(os.environ["VH_TEST_PICT"])[0])
        for i, j in itertools.combinations(range(3), 2):
            self.assertEqual(len({(x[i], x[j]) for x in suite}), 16)


class Numbers(unittest.TestCase):
    def test_mcnemar(self):
        for wins, losses, p in [(0, 0, 1), (6, 0, 0.03125), (0, 5, 0.0625), (7, 1, 0.0703125), (3, 3, 1)]:
            self.assertAlmostEqual(mcnemar(wins, losses), p)
        comparison = paired([1] * 18, [1] * 13 + [0] * 5)
        self.assertEqual(comparison["best_p"], 0.0625)
        self.assertEqual(comparison["both"], 13)

    def test_bootstrap(self):
        for n in range(1, 6):
            for w in range(n + 1):
                for losses in range(n - w + 1):
                    effects = [1] * w + [-1] * losses + [0] * (n - w - losses)
                    results = sorted(sum(a) / n for a in itertools.product(effects, repeat=n))
                    self.assertEqual(
                        paired_interval(w, losses, n),
                        [results[math.ceil(q * len(results)) - 1] for q in (0.025, 0.975)],
                    )

    def test_random_matches_enumerated_edits(self):
        self.assertEqual(edit_probability(64, 8, 3, 0, 8), 0)
        self.assertAlmostEqual(edit_probability(64, 1, 1, 0, 3), 5 / 8)
        selected = set(range(8))
        other = set(range(8, 13))
        for k in range(4):
            for affected in ({0, 1, 8}, {1}, {8, 9, 10}, set(), set(range(13))):
                outcomes = [
                    bool(((selected - set(drop)) | set(add)) & affected)
                    for drop in itertools.combinations(selected, k)
                    for add in itertools.combinations(other, k)
                ]
                self.assertAlmostEqual(
                    edit_probability(13, len(affected), len(selected & affected), k),
                    sum(outcomes) / len(outcomes),
                )
        self.assertEqual(distribution([0, 1, 0.5, 0.5]), [0.0, 0.25, 0.5, 0.25, 0.0])

    def test_decision_is_conjunctive(self):
        def entry(i, hit):
            return {
                "valid": 8,
                "correct": 8,
                "missing": 0,
                "selection": int(hit),
                "delivered": int(hit),
                "complete": 1,
                "usable_hit": int(hit),
                "false_slots": [],
            }

        cases = [
            {"id": str(i), "impact": "high", "scores": {"A": entry(i, True), "C": entry(i, i >= 10)}}
            for i in range(18)
        ]
        self.assertTrue(decision(cases)["benefit"])
        cases[0]["scores"]["A"]["false_slots"] = [1]
        self.assertFalse(decision(cases)["benefit"])
        cases[0]["scores"]["A"]["false_slots"] = []
        cases[12]["scores"]["A"] = entry(12, False)
        self.assertFalse(decision(cases)["benefit"])
        self.assertEqual(decision(cases)["lost_high"], ["12"])
