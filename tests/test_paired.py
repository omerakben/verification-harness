import unittest

from analysis.paired import ARMS, KINDS, REVIEWS, check_panel, decision, identity, intersections, timing


class PairedChecks(unittest.TestCase):
    def test_missing_arm_and_accidental_detection(self):
        assigned = {f"slot-{i}": "claude" for i in range(18)}
        cases = [{"id": code, "primary": name} for code, name in assigned.items()]
        empty = {"caught_after": 0, "retained": 0}
        rows = [
            {"id": code, "arm": arm, "kind": kind, "machine": empty, "control": empty, "noop": empty}
            for code in assigned
            for arm in (*ARMS, "sentinel")
            for kind in (REVIEWS if arm == "sentinel" else KINDS)
        ]
        self.assertEqual(len(check_panel(cases, assigned, assigned, rows)), 540)
        with self.assertRaisesRegex(ValueError, "membership"):
            check_panel(cases, assigned, assigned, [*rows[1:], {**rows[0], "arm": "other"}])
        next(r for r in rows if r["kind"] == "M1")["machine"] = {"caught_after": 1, "retained": 0}
        with self.assertRaisesRegex(ValueError, "accidental"):
            check_panel(cases, assigned, assigned, rows)

    def test_missing_pairs_and_ties(self):
        cases = {"one": (42, 21), "two": (None, 9), "three": (9000, None), "four": (10, 10)}
        kept = timing(cases)
        self.assertEqual(kept["excluded"], ["three", "two"])
        self.assertEqual(kept["paired"], 2)
        self.assertEqual(kept["A_s"], 52 / 1e9)
        self.assertEqual(kept["C_s"], 31 / 1e9)
        self.assertEqual(kept["median_A_minus_C_s"], 10.5 / 1e9)
        self.assertEqual(kept["faster_C"], 1)
        self.assertEqual(kept["ties"], 1)
        missing = timing({"x": (None, 9)})
        for key in ("median_A_minus_C_s", "A_s", "C_s"):
            self.assertIsNone(missing[key])

    def test_same_tests_keep_assertion_and_ignore_order(self):
        rows = [{"slot": 1, "x": [1], "expect": "B"}, {"slot": 2, "x": [2], "expect": "A"}]
        self.assertEqual(identity(rows), identity(rows[::-1]))
        self.assertNotEqual(identity(rows), identity([{**r, "expect": "A"} for r in rows]))

    def test_invalid_reviews_are_distinct(self):
        self.assertEqual(decision("review", {"valid_job": 0, "accepted": 0}), "invalid")
        self.assertEqual(decision("recompute", {"valid_job": 1, "accepted": 0}), "rejected")

    def test_different_losses_can_make_intersection_empty(self):
        def get(code, kind):
            fail = {"M1": "p", "M2": "q", "review": "r", "recompute": "p"}[kind]
            return {"accepted": code != fail, "faithful_suite": code != fail, "usable_suite": False}

        outcomes = intersections({"p", "q", "r"}, get)
        self.assertEqual(outcomes["review"]["and_M1"], ["q"])
        self.assertEqual(outcomes["review"]["and_M2"], ["p"])
        self.assertEqual(outcomes["review"]["and_both"], [])
        self.assertEqual(outcomes["recompute"]["and_both"], ["r"])
        self.assertEqual(outcomes["counts"]["recompute"]["and_both"], 1)
