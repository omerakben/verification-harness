import copy
import itertools
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from verify import local
from verify.data import canonical, domain, shape
from verify.example import BRIEF, fixture, rule
from verify.jobs import (
    ARMS,
    benchmark,
    execute,
    grade_job,
    grade_review,
    masked_job,
    parse_review,
    schedule,
    sentinel,
)
from verify.migrate import check_migration, codemod, compact, reverse, transform


class Review(unittest.TestCase):
    def test_empty_review_unavailable(self):
        outcome = grade_review([], {"bad": []}, {})
        for k in ("valid_job", "available", "clean", "exact", "accepted", "correct_disposition"):
            self.assertEqual(outcome[k], 0)

    def test_recomputation_detecting_without_predicting(self):
        job = masked_job("demo", "arm", "recompute", BRIEF, self.fake)
        values = [
            self.new[tuple(r["x"])] if self.new[tuple(r["x"])] == r["expect"] else "wrong-again"
            for r in job["input"]["rows"]
        ]
        record = {"ok": True, "raw": canonical({"predictions": values}).decode()}
        stats = grade_job(job, record, self.old, self.new, self.shape)
        self.assertEqual((stats["exact"], stats["prediction_correct"]), (1, 7))

    def setUp(self):
        self.old, self.new, self.s = fixture()
        self.shape = shape(BRIEF)
        self.fake = sentinel("demo", self.s, self.new)

    def test_sentinel(self):
        self.assertEqual(sum(left != right for left, right in zip(self.fake, self.s, strict=True)), 1)
        self.assertEqual([r["x"] for r in self.fake], [r["x"] for r in self.s])
        s = grade_review(self.fake, {"bad": []}, self.new)
        self.assertEqual((s["wrong"], s["missed"], s["false_accept"]), (1, 1, 1))
        against = grade_review(self.s, {"bad": [3, 4]}, self.new)
        self.assertEqual((against["unnecessary"], against["false_reject"]), (2, 1))
        excessive = grade_review(self.fake, {"bad": list(range(1, 9))}, self.new)
        self.assertEqual((excessive["found"], excessive["unnecessary"], excessive["exact"]), (1, 7, 0))

    def test_invalid_review(self):
        for answer in (
            {"bad": [True]},
            {"bad": [9]},
            {"bad": [1, 1]},
            {"bad": 3},
            {"bad": [], "extra": 1},
            {},
        ):
            self.assertIsNone(parse_review(answer, self.s))
            grade = grade_review(self.s, answer, self.new)
            self.assertEqual(grade["valid_job"], 0)
            self.assertEqual(grade["accepted"], 0)

    def test_masked(self):
        for kind in ("review", "recompute", "M1", "M2"):
            job = masked_job("t04", "claude", kind, BRIEF, self.s)
            payload = canonical(local.request(job)).decode()
            for hidden in ("claude", "t04", "eligibility", "starter", "affected", "severity"):
                self.assertNotIn(hidden, payload)
            if kind == "recompute":
                self.assertTrue(all("expect" not in x for x in job["display"]["rows"]))
            if kind.startswith("M"):
                self.assertNotIn(BRIEF["rule"], payload)

    def test_grade_automation(self):
        items = [("demo", BRIEF, {k: self.s for k in ARMS}, self.new)]
        tasks = schedule(items)
        self.assertEqual(len(tasks), 30)
        self.assertEqual(tasks, schedule(items))
        for _code, _arm, job in tasks:
            control = benchmark(job, rule)
            result = grade_job(job, control, self.old, self.new, self.shape)
            self.assertGreater(control["elapsed_ns"], 0)
            if job["kind"] in ("review", "recompute"):
                self.assertEqual(result["exact"], 1)
            else:
                self.assertEqual((result["exact"], result["weakened"]), (8, 0))
            corrupted = grade_job(job, {**control, "ok": False}, self.old, self.new, self.shape)
            self.assertEqual(corrupted["exact"], 0)

    def test_once_only(self):
        job = masked_job("demo", "arm", "review", BRIEF, self.s)
        tasks = [("demo", "arm", job)]
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.object(local, "identity", return_value={"mock": True}),
            patch.object(local, "call", side_effect=TimeoutError) as call,
        ):
            base = Path(tmp)
            seal = execute(tasks, {"demo": rule}, base)
            self.assertEqual(seal, execute(tasks, {"demo": rule}, base))
            self.assertEqual(call.call_count, 1)
            (base / "receipts" / (job["token"] + ".json")).unlink()
            with self.assertRaisesRegex(ValueError, "unresolved"):
                execute(tasks, {"demo": rule}, base)
            self.assertEqual(call.call_count, 1)

    def test_runtime_change(self):
        with (
            patch.object(
                local,
                "_http",
                side_effect=[
                    {"version": local.ENGINE},
                    {"models": [{"name": local.MODEL, "digest": "different"}]},
                ],
            ),
            self.assertRaises(ValueError),
        ):
            local.identity()


class Maintenance(unittest.TestCase):
    def setUp(self):
        self.old, self.new, self.suite = fixture()
        self.shape = shape(BRIEF)

    def test_bijection(self):
        for dims in itertools.product(range(4, 7), repeat=3):
            grid = domain(dims)
            self.assertEqual(set(domain(dims[::-1])), {reverse(x, dims) for x in grid})
            for x in grid:
                self.assertEqual(reverse(reverse(x, dims), dims[::-1]), x)

    def test_gold_migration(self):
        for dims in ((4, 5, 6), (4, 4, 4, 5)):
            for x in domain(dims):
                for e in ("", "a\nb", "REVIEW:", "α"):
                    for change in ("M1", "M2"):
                        target = codemod(change, [{"x": x, "expect": e, "slot": 3}], dims)[0]
                        self.assertEqual(
                            (tuple(target["x"]), target["expect"]), transform(change, x, e, dims)
                        )

    def test_incorrect_expectation_never_becomes_detection(self):
        x = next(x for x in self.new if self.old[x] != self.new[x])
        wrong = [{"slot": 1, "x": list(x), "expect": self.old[x]}]
        for mode in ("M1", "M2"):
            fixed = codemod(mode, wrong, self.shape)
            result = check_migration(mode, wrong, compact(fixed), self.shape, self.old, self.new)
            self.assertEqual(
                [result[k] for k in ("stale", "exact", "retained", "accidental")], [1, 1, 0, 0]
            )
            fixed[0]["expect"] = transform(mode, x, self.new[x], self.shape)[1]
            result = check_migration(mode, wrong, compact(fixed), self.shape, self.old, self.new)
            self.assertEqual([result[k] for k in ("unsolicited", "retained", "accidental")], [1, 0, 1])

    def test_dropped_or_duplicate(self):
        gold = compact(codemod("M1", self.suite, self.shape))
        for modified in (gold[:-1], gold[:7] + gold[:1], gold * 2, [None] * 8, None):
            check = check_migration("M1", self.suite, modified, self.shape, self.old, self.new)
            self.assertEqual(check["invalid_job"], 1)
            self.assertGreater(check["lost"], 0)
            self.assertEqual(check["faithful_suite"], 0)

    def test_noop_stale_not_hit(self):
        x = [0, 1, 2]
        old = [{"x": x, "expect": self.new[tuple(x)], "slot": 1}]
        noop = check_migration("M2", old, compact(old), self.shape, self.old, self.new)
        self.assertEqual(noop["stale_hit"], 1)
        self.assertEqual(noop["caught_after"], 0)
        self.assertEqual(noop["old_hits"], 1)
        altered = copy.deepcopy(old)
        altered[0]["x"] = [1, 0, 0]
        altered[0]["expect"] = self.new[(1, 0, 0)]
        dropped = check_migration("M2", old, compact(altered), self.shape, self.old, self.new)
        self.assertEqual((dropped["silent_pass"], dropped["weakened"]), (1, 1))
