import unittest

from analysis.diagnostics import add_tests, append_results
from verify import example
from verify.author import automatic
from verify.data import row
from verify.design import Design


class AppendTest(unittest.TestCase):
    def setUp(self):
        _, self.new, self.g = example.fixture()
        self.design = Design(example.BRIEF, "demo")
        self.grid = [tuple(r["x"]) for r in self.g]
        self.novel = [x for x in self.new if x not in self.grid]
        self.old = dict(self.new)
        self.old[self.novel[0]] = "wrong"

    def compare(self, edits):
        return add_tests(example.BRIEF, "demo", {"G": self.g, "A": edits}, "G", self.old, self.new)

    def test_no_new_points(self):
        result = self.compare(self.g)
        self.assertEqual(result["added"], 0)
        self.assertEqual(result["chance"], 0)
        self.assertEqual(result["base"], result["hybrid"])
        self.assertEqual(result["base"], result["greedy"])

    def test_false_failure_is_preserved(self):
        point = self.novel[0]
        result = self.compare([row(2, point, "bogus")])
        self.assertAlmostEqual(result["chance"], 1 / 56)
        self.assertEqual(result["hybrid"]["selection"], 1)
        self.assertEqual(result["hybrid"]["delivered"], 0)
        self.assertEqual(result["hybrid"]["false_slots"], [9])
        self.assertEqual(result["greedy"]["valid"], 9)
        total = append_results({"test": result})["totals"]
        self.assertEqual(total["hybrid"]["new_false"], ["test"])
        self.assertEqual(total["hybrid"]["rescued"]["selection"], ["test"])

    def test_overlap_keeps_optimizer_expectation(self):
        c = self.grid[1:] + [self.novel[0]]
        extended = self.design.extend(c, 11, full=True)
        suites = {
            "G": self.g,
            "C": automatic(c, self.new),
            "extended": automatic(extended, self.new),
            "A": [row(1, self.novel[0], "incorrect"), row(2, self.novel[1], self.new[self.novel[1]])],
        }
        result = add_tests(example.BRIEF, "demo", suites, "C", self.old, self.new)
        self.assertEqual(result["added"], 1)
        self.assertEqual(result["chance"], 1)
        self.assertEqual(result["hybrid"]["usable_hit"], 1)
        self.assertEqual(result["greedy"]["valid"], 9)
