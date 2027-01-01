"""Check reader-facing data and receipt labels without a browser or model runtime."""

import json
import re
import unittest
from collections import Counter
from pathlib import Path

from analysis import downstream, explorer, printable
from verify.data import digest, read
from verify.trial import LOCKS, ROOT


class Publication(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = explorer.build()
        cls.paper = printable.build()
        cls.anchor = digest((LOCKS / "evidence.json").read_bytes())
        block = re.search(r'<script type="application/json" id="data">(.*?)</script>', cls.page, re.S)
        cls.data = json.loads(block[1])
        cls.burden = downstream.report()

    def test_reader_build(self):
        self.assertEqual(Path("results.html").read_bytes(), self.page.encode("utf-8"))
        self.assertEqual(self.anchor, self.data["anchor"])
        self.assertIn(self.anchor, self.paper)
        self.assertEqual(self.paper.count("<article>"), 4)
        ledger = self.paper.split('<table class="ledger">', 1)[1].split("</table>", 1)[0]
        self.assertEqual(
            re.findall(r"/study/cases/(t[0-9]+)/history\.md", ledger),
            [p["id"] for p in self.data["projects"]],
        )
        control = self.burden["per_arm"]["sentinel"]["review"]["control"]
        self.assertIn(f"direct rule check scored {control['exact']}/{control['jobs']} exact", self.paper)
        self.assertEqual(
            printable.duration({"jobs": 18, "timing": {"seconds": 9, "n": 17}}), "17/18 timed"
        )
        for text in (self.paper, self.page):
            self.assertNotIn("@@", text)
            self.assertNotIn("Local layout proof", text)
            self.assertNotIn("undefined/", text)
            for link in re.findall('href="([^"]+)"', text):
                if link.startswith("#"):
                    self.assertIn('id="' + link[1:] + '"', text)
                else:
                    self.assertTrue(link.startswith(self.data["repo"]))

    def test_all_sealed_rows_and_primary_headline(self):
        cases = read(ROOT / "authoring.json")["cases"]
        result = Counter()
        for p, c in zip(self.data["projects"], cases, strict=True):
            self.assertEqual(p["id"], c["id"])
            keys = p["pairLists"]

            def hits(indices, data=p):
                return [
                    j for j, i in enumerate(indices, 1) if data["points"][i][1] != data["points"][i][2]
                ]

            for arm in explorer.ORDINARY:
                if arm == "extended":
                    for n in [8, 12, 16, 24, 32]:
                        self.assertEqual(bool(hits(keys[arm][:n])), c["curve"][str(n)])
                else:
                    self.assertEqual(hits(keys[arm]), c["scores"][arm]["hit_slots"])
            result[bool(hits(keys["A"])), bool(hits(keys["C"]))] += 1
        self.assertEqual(
            result, {(True, True): 10, (True, False): 4, (False, True): 1, (False, False): 3}
        )
        room = self.data["projects"][1]
        self.assertEqual(room["id"], "t02")
        for key, vector, correct in [("C", [5, 0, 2], "reserved"), ("A", [2, 0, 3], "open")]:
            self.assertEqual(room["points"][room["pairLists"][key][7]], [vector, "open", correct])

    def test_aggregate_preserves_groups_and_times(self):
        for arm, row in self.data["burden"].items():
            self.assertEqual(row, self.burden["per_arm"][arm])
            for kind, block in row.items():
                for source, metrics in block.items():
                    self.assertEqual(metrics["jobs"], 18)
                    if source != "noop":
                        self.assertLessEqual(metrics["timing"]["n"], 18)
                    if kind in ("review", "recompute"):
                        self.assertEqual(metrics["wrong"], 18 if arm == "sentinel" else 0)
                        if arm != "sentinel":
                            self.assertEqual(
                                metrics["accepted"] + metrics["false_reject"] + metrics["invalid"], 18
                            )
                    else:
                        self.assertEqual(metrics["valid"] + metrics["lost"], 144)
                        self.assertEqual(metrics["correct"] + metrics["stale"], metrics["valid"])
                        self.assertLessEqual(metrics["exact"], metrics["valid"])
                        self.assertLessEqual(metrics["caught_after"], metrics["caught_before"])
        runtime = self.burden["machine_run"]
        self.assertEqual(sum(stats["jobs"] for stats in runtime.values()), 540)
        for measurements in runtime.values():
            self.assertEqual(
                measurements["measured_ns_present"] + measurements["measured_ns_missing"],
                measurements["jobs"],
            )
