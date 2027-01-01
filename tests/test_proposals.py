"""Falsification and parity checks for the post-disclosure comparison."""

import unittest
from math import comb
from unittest.mock import patch

from analysis import proposals
from verify.data import row


class Proposals(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = proposals.report()

    def test_candidates_preserve_their_own_expectations(self):
        old = {(0,): "x", (1,): "y", (2,): "m"}
        new = {(0,): "x", (1,): "z", (2,): "k"}
        base = [row(1, [0], "x")]
        items = [row(8, [2], "k"), row(1, [0], "wrong"), row(3, [1], "wrong")]
        extra = proposals.novel(base, items)
        self.assertEqual(extra, [items[2], items[0]])
        self.assertEqual(
            proposals.subsets(base, extra, 1, old, new), {"detected": 1, "false": 1, "subsets": 2}
        )
        self.assertEqual(
            proposals.subsets(base, [], 0, old, new), {"detected": 0, "false": 0, "subsets": 1}
        )
        self.assertEqual(
            proposals.subsets(base, extra, 2, old, new), {"detected": 1, "false": 1, "subsets": 1}
        )
        with self.assertRaises(ValueError):
            proposals.novel(base, items + [items[1]])
        with self.assertRaises(ValueError):
            proposals.subsets(base, extra, 3, old, new)

    def test_allocated_drafts_in_original_response_order(self):
        from verify import trial

        originals = trial.submissions(trial.ROOT)
        self.assertEqual(len(originals), 18)
        for packet in originals.values():
            for key in ("claude.draft", "codex.draft"):
                self.assertEqual([r[0] for r in packet[key]["rows"]], list(range(1, 9)))

    def test_exact_draws_and_equal_sizes(self):
        for data in self.results["projects"].values():
            self.assertEqual(len(data["comparisons"]), 13)
            for label, case in data["comparisons"].items():
                source, limit = label.split("/")
                pool = data["pools"][source]
                cap = (
                    min(len(data["pools"]["A"]), len(data["greedy"]))
                    if limit == "matched"
                    else int(limit)
                )
                k = min(len(pool), cap)
                self.assertEqual(case["k"], k)
                self.assertEqual(case["draw"]["subsets"], comb(len(pool), k))
                self.assertEqual(case["first"]["added_slots"], [r["slot"] for r in pool[:k]])
                for key in ("first", "greedy", "edits") if limit == "matched" else ("first", "greedy"):
                    self.assertEqual(len(case[key]["added_slots"]), k)
                    self.assertGreaterEqual(case[key]["delivered"], case["starter"])
                    self.assertEqual(case[key]["false"], 0)

    def test_short_conventional_offer(self):
        base = [row(i + 1, [i], str(i)) for i in range(8)]
        more = [row(i + 1, [8 + i], str(8 + i)) for i in range(3)]
        suites = {key: more for key in (*proposals.SOURCES, "A")}
        table = {(i,): str(i) for i in range(11)}
        with patch.object(proposals, "Design") as design:
            design.return_value.extend.return_value = list(table)[:9]
            data = proposals.project("fixture", {}, {"G": base, **suites}, table, table)
        item = data["comparisons"]["D/matched"]
        self.assertEqual(item["k"], 1)
        for key in ("first", "edits", "greedy"):
            self.assertEqual(len(item[key]["added_slots"]), 1)

    def test_summary(self):
        totals = self.results["summary"]
        for block in totals.values():
            self.assertEqual(block["starter"], 11)
            self.assertEqual(block["checks"], 18 * 8 + block["added"])
            self.assertLessEqual(block["draw"]["minimum"], block["first"]["delivered"])
            self.assertGreaterEqual(block["draw"]["maximum"], block["first"]["delivered"])
            self.assertEqual(block["draw"]["expected_false"], 0)
        match = totals["D/matched"]
        self.assertEqual(match["checks"], 196)
        self.assertEqual([match[k]["delivered"] for k in ("first", "edits", "greedy")], [16, 15, 14])
        self.assertEqual(match["first"]["recovered"], ["t01", "t07", "t10", "t11", "t15"])
        self.assertAlmostEqual(match["draw"]["expected"], 13.946428571428571)
        self.assertEqual([totals["D/" + k]["first"]["delivered"] for k in "123"], [14, 16, 16])
        self.assertEqual([totals["D/" + k]["greedy"]["delivered"] for k in "123"], [11, 13, 14])
