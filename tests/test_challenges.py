"""Offline checks on released historical data. No source execution or model access."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from analysis import challenges
from kit.cases import behavior_id
from verify import prescreen, trial
from verify.data import case_path, read
from verify.targets import tables


class ReleasedChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = challenges.report()

    def test_assignment_and_one_point(self):
        for mode in ("edit", "draft", "reverse"):
            self.assertEqual(sum(self.report["assignment_counts"][mode].values()), 8000)
        self.assertEqual(self.report["assignment_counts"]["draft"], {"16": 2000, "17": 4000, "18": 2000})
        self.assertEqual(self.report["one_point"]["totals"]["delivered"], 9)
        self.assertEqual(self.report["relations"]["totals"]["delivered"], 14)
        for choice in ("uniform_eight", "uniform_one"):
            data = self.report[choice]
            self.assertAlmostEqual(sum(data["mass"]), 1)
            self.assertAlmostEqual(data["perfect"], data["mass"][-1])
            self.assertAlmostEqual(data["expected"], sum(i * p for i, p in enumerate(data["mass"])))

    def test_coverage_record_and_retired_fingerprints(self):
        guard = read(Path("kit/retired.json"))
        validated = {}
        for root, codes in [(trial.ROOT, trial.codes()), (trial.ROOT / "original", prescreen.SUPERSEDED)]:
            for code in codes:
                path = case_path(root, code)
                _, new = tables(path, read(root / "replay" / (code + ".json")))
                validated[root.name + "-" + code] = behavior_id(read(path / "brief.json"), new)
        self.assertEqual(guard, validated)
        self.assertEqual(len(set(guard.values())), 22)

    def test_independent_runner(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "once"
            args = [sys.executable, "-I", "-B", "audit/rerun.py", "--output", str(path)]
            subprocess.run(args, capture_output=True, check=True, timeout=120)
            comparison = read(path / "comparison.json")
            self.assertEqual(comparison["problems"], [])
            self.assertEqual(comparison["case_scores"], 252)
            prior = (path / "independent.json").read_bytes()
            self.assertNotEqual(subprocess.run(args, capture_output=True, timeout=30).returncode, 0)
            self.assertEqual(prior, (path / "independent.json").read_bytes())
