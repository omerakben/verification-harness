"""Synthetic unit tests for the offline receipt audit. No study data, receipts or services."""

import copy
import json
import unittest
from collections import Counter
from dataclasses import replace
from unittest.mock import Mock

from analysis.downstream import record_runtime
from audit import jobs as r
from audit.rerun import bound, compare_ledger

FIELDS = [{"name": "first", "values": ["a", "b"]}, {"name": "second", "values": ["0", "1", "2"]}]
CASE = r.Case(
    "toy",
    {"fields": FIELDS, "rule": "Toy rule."},
    (2, 3),
    {
        (0, 0): ("X", "A"),
        (0, 1): ("B", "B"),
        (0, 2): ("Y", "C"),
        (1, 0): ("D", "D"),
        (1, 1): ("E", "E"),
        (1, 2): ("F", "F"),
    },
)
ROWS = {1: ((0, 0), "A"), 2: ((0, 1), "bad"), 3: ((1, 2), "F")}


def job(kind="review", rows=ROWS, arm="claude.edit"):
    return r.Job("a" * 20, CASE, arm, kind, tuple(rows), rows)


def fixture(task, number=1, previous="0" * 64):
    # Invented clock values and model replies are used only inside unit tests.
    return {
        "start": {
            "number": number,
            "token": task.token,
            "previous": previous,
            "started": f"2001-01-01T00:00:{number * 2:02}+00:00",
            "request": r.request_digest(task),
        },
        "end": f"2001-01-01T00:00:{number * 2 + 1:02}+00:00",
        "control": {
            "ok": True,
            "raw": r.wire(r.expected_control(task)).decode(),
            "elapsed_ns": 5,
            "min_ns": 4,
            "max_ns": 8,
        },
        "machine": {
            "ok": True,
            "raw": '{"bad":[2]}',
            "elapsed_ns": 97,
            "stats": {
                "done_reason": "stop",
                "prompt_eval_count": 10,
                "eval_count": 2,
                "total_duration": 93,
                "load_duration": 7,
            },
        },
    }


def line(record):
    return r.wire(record) + b"\n"


class Inputs(unittest.TestCase):
    def test_json(self):
        self.assertEqual(r.response('```json\n{"bad":[]}\n```'), {"bad": []})
        for text in (
            '{"bad":[],"bad":[1]}',
            '{"x":{"a":2,"a":3}}',
            '{"bad":NaN}',
            '{"x":1e999}',
            '{"x":"\\ud800"}',
            "[]",
            "{} plus",
            "",
        ):
            self.assertIsNone(r.response(text))

    def test_balanced(self):
        ids, assigned = r.allocate()
        for label in "ABC":
            for author in r.AUTHORS:
                self.assertEqual(
                    sum(assigned[t] == author and code[0] == label for t, code in ids.items()), 3
                )

    def test_partial_identifiers(self):
        partial = r.read_suite([None, [[0, 0], "A"]] + [None] * 6, CASE)
        masked = next(r.schedule(CASE, {"G": partial}))
        self.assertEqual(masked.source_slots, (2,))
        self.assertEqual(masked.rows[1], ((0, 0), "A"))
        with self.assertRaises(ValueError):
            r.read_suite([[[0, 0], "A"]], CASE)
        with self.assertRaises(ValueError):
            r.read_suite([[[0, 0], "A"], [[0, 0], "A"]] + [None] * 6, CASE)

    def test_replay(self):
        def run(order, first):
            return {"order": r.sha(r.wire(order)), "values": [first] + list("BCDEF")}

        forward = list(range(6))
        replay = {
            "before": {
                "single": "X",
                "runs": [run(forward, "X"), run(forward[::-1], "X"), run([1, 3, 5, 0, 2, 4], "X")],
            },
            "after": {"single": "A", "runs": [run(forward, "A")]},
        }
        metadata = {"witness": ["a", "0"], "wrong": "X", "right": "A", "changed": 1, "size": 6}
        recovered = r.recover_case("toy", CASE.brief, metadata, replay)
        self.assertEqual(recovered.outputs[0, 0], ("X", "A"))
        replay["before"]["runs"][2]["values"][2] = "mutated"
        with self.assertRaisesRegex(ValueError, "unstable"):
            r.recover_case("toy", CASE.brief, metadata, replay)

    def test_sentinel(self):
        starter = {i: (x, y) for i, (x, (_, y)) in enumerate(CASE.outputs.items(), 1)}
        poisoned = r.plant(CASE, starter)
        changed = [i for i in starter if starter[i] != poisoned[i]]
        self.assertEqual(len(changed), 1)
        i = changed[0]
        x, replacement = poisoned[i]
        self.assertEqual(x, starter[i][0])
        self.assertTrue(
            any(
                s == replacement and sum(a != b for a, b in zip(x, p, strict=True)) == 1
                for p, (_, s) in CASE.outputs.items()
            )
        )
        tasks = list(r.schedule(CASE, {"G": starter, "sentinel": poisoned}))
        self.assertEqual(len(tasks), 6)
        self.assertEqual(len({t.token for t in tasks}), 6)
        for task in tasks:
            self.assertEqual(sorted(task.source_slots), list(range(1, 7)))

    def test_masking(self):
        changed = {**ROWS, 1: ((0, 0), "hidden")}
        for kind in ("review", "recompute", "M1", "M2"):
            same = r.request_digest(job(kind)) == r.request_digest(job(kind, changed))
            self.assertEqual(same, kind == "recompute")


class Reviews(unittest.TestCase):
    def test_wrong_flag_can_have_right_decision(self):
        g, ev = r.review(job(), {"bad": [1]})
        self.assertEqual(ev["wrong"], [2])
        self.assertEqual(ev["unnecessary"], [1])
        self.assertEqual((g["exact"], g["correct_disposition"], g["false_reject"]), (0, 1, 0))
        g, _ = r.review(job(), {"bad": []})
        self.assertEqual(g["false_accept"], 1)

    def test_clean_errors(self):
        clean = {1: ROWS[1]}
        g, _ = r.review(job(rows=clean), {"bad": [1]})
        self.assertEqual((g["false_reject"], g["clean"], g["unnecessary"]), (1, 1, 1))
        g, ev = r.review(job(rows={}), {"bad": []})
        self.assertEqual(g["available"] + g["valid_job"] + g["accepted"] + g["exact"], 0)
        self.assertIsNone(ev["flags"])

    def test_no_credit_for_invalid_flags(self):
        for reply in (
            None,
            {},
            {"bad": [True]},
            {"bad": [2, 2]},
            {"bad": ["2"]},
            {"bad": [0]},
            {"bad": [4]},
            {"bad": [], "x": 1},
        ):
            g, ev = r.review(job(), reply)
            self.assertEqual((g["valid_job"], g["accepted"], g["false_accept"]), (0, 0, 0))
            self.assertEqual(g["missed"], 1)
            self.assertIsNone(ev["flags"])

    def test_prediction_and_flagging_are_distinct(self):
        task = job("recompute")
        g, ev = r.review(task, {"predictions": ["A", "different error", "F"]})
        self.assertEqual((g["exact"], g["prediction_correct"], g["found"]), (1, 2, 1))
        self.assertEqual(ev["flagged_wrong_with_wrong_answer"], [2])
        g, _ = r.review(task, {"predictions": ["A ", "bad", "F"]})
        self.assertEqual((g["unnecessary"], g["missed"], g["prediction_correct"]), (1, 1, 1))
        for predictions in ([], ["A", False, "F"], ["A", "B", "F", "extra"]):
            g, _ = r.review(task, {"predictions": predictions})
            self.assertEqual((g["valid_job"], g["prediction_correct"], g["missed"]), (0, 0, 1))


class Migrations(unittest.TestCase):
    def test_full_budget_and_swapped_hits(self):
        points = [(a, b) for a in range(2) for b in range(4)]
        outcomes = {x: ("old" if i < 2 else str(i), str(i)) for i, x in enumerate(points)}
        suite = {i + 1: (p, str(i)) for i, p in enumerate(points)}
        case = replace(CASE, sizes=(2, 4), outputs=outcomes)
        task = replace(job("M2", suite), case=case)
        reply = r.expected_control(task)
        g, _ = r.migration(task, reply)
        self.assertEqual((g["usable_suite"], g["retained"], g["caught_after"]), (1, 2, 1))
        reply["rows"][0]["slot"], reply["rows"][1]["slot"] = 2, 1
        g, _ = r.migration(task, reply)
        self.assertEqual((g["correct"], g["accidental"], g["caught_after"]), (8, 2, 0))
        self.assertEqual((g["usable_suite"], g["retained"], g["weakened"]), (0, 0, 2))

    def test_m1_unequal_sizes(self):
        task = job("M1")
        self.assertEqual(r.transform("M1", (4, 5, 6), (0, 2, 4), "x"), ((1, 2, 3), "x"))
        reply = {"rows": r.numbered({3: ((0, 0), "F"), 1: ((2, 1), "A"), 2: ((1, 1), "bad")})}
        g, _ = r.migration(task, reply)
        self.assertEqual(g["faithful_suite"], 1)
        self.assertEqual((g["correct"], g["stale"], g["retained"], g["usable_suite"]), (2, 1, 1, 0))
        self.assertEqual((g["edited_indices"], g["edited_expectations"]), (5, 0))
        # The original last coordinate 2 is out of bounds in the new last field.
        noop, ev = r.migration(task, {"rows": r.numbered(task.rows)})
        self.assertEqual(ev["lost"], [3])
        self.assertEqual((noop["invalid_job"], noop["rejected"]), (1, 1))

    def test_preserve_preexisting_error(self):
        task = job("M2")
        reply = r.expected_control(task)
        self.assertEqual(reply["rows"][1]["expect"], "REVIEW:bad")
        g, _ = r.migration(task, reply)
        self.assertEqual((g["triggered"], g["faithful_suite"], g["stale"]), (2, 1, 1))
        reply["rows"][1]["expect"] = "REVIEW:B"
        g, ev = r.migration(task, reply)
        self.assertEqual((g["faithful_suite"], g["correct"], g["unsolicited"]), (0, 3, 1))
        self.assertEqual(ev["retained"], [1])

    def test_lost_hit_categories(self):
        task = job("M2", {1: ROWS[1]})
        for candidate, category in (
            (None, "invalidated_hit"),
            (((0, 0), "A"), "stale_hit"),
            (((1, 0), "D"), "silent_pass"),
            (((0, 2), "REVIEW:C"), "accidental"),
        ):
            rows = {} if candidate is None else {1: candidate}
            g, _ = r.migration(task, {"rows": r.numbered(rows)})
            self.assertEqual(g[category], 1)
            self.assertEqual((g["weakened"], g["caught_before"], g["caught_after"]), (1, 1, 0))

    def test_bad_migrations(self):
        task = job("M2")
        one, two, three = r.expected_control(task)["rows"]
        for invalid in (
            dict(two, slot=True),
            dict(two, x=[True, 0]),
            dict(two, expect="a" * 264),
            dict(two, slot=8),
            dict(two, x=[0]),
            dict(two, extra=0),
            None,
        ):
            g, ev = r.migration(task, {"rows": [one, invalid, three]})
            self.assertEqual((g["rejected"], g["invalid_job"], g["valid"]), (1, 1, 2))
            self.assertEqual(ev["lost"], [2])
        g, ev = r.migration(task, {"rows": [one, one, three]})
        self.assertEqual((g["rejected"], g["invalidated_hit"]), (2, 1))
        self.assertEqual(ev["lost"], [1, 2])
        for bad in (None, {"rows": [one, two, three, three]}, {"rows": None}):
            g, _ = r.migration(task, bad)
            self.assertEqual((g["invalid_job"], g["rejected"], g["lost"]), (1, 0, 3))

    def test_empty_and_unchanged(self):
        g, _ = r.migration(job("M2", {}), {"rows": []})
        self.assertEqual((g["faithful_suite"], g["no_trigger"]), (0, 1))
        g, _ = r.migration(job("M2", {1: ROWS[3]}), {"rows": r.numbered({1: ROWS[3]})})
        self.assertEqual((g["faithful_suite"], g["no_trigger"], g["usable_suite"]), (1, 1, 0))


class Receipts(unittest.TestCase):
    def test_migration_controls_and_output(self):
        task = job("M1")
        record = fixture(task)
        record["machine"]["raw"] = record["control"]["raw"]
        path = Mock()
        path.is_dir.return_value = False
        path.read_bytes.return_value = line(record)
        result = r.recount([task], {"assignment": {"toy": "claude"}}, path)
        saved = json.loads(json.dumps(result, sort_keys=True))
        entry = saved["ledger"][0]
        self.assertEqual(entry["machine"]["retained"], 1)
        self.assertEqual(entry["control"]["retained"], 1)
        self.assertEqual(entry["noop"]["lost"], 1)
        self.assertNotIn("ns", entry["noop"])
        self.assertEqual(saved["evidence"][task.token]["machine"]["retained"], [1])

    def test_token_bounds(self):
        machine = fixture(job())["machine"]
        for key, bad in (
            ("prompt_eval_count", 0),
            ("prompt_eval_count", True),
            ("eval_count", 1025),
            ("done_reason", "length"),
        ):
            with self.assertRaises(ValueError):
                r.machine_check(dict(machine, stats={**machine["stats"], key: bad}))

    def test_chain(self):
        task = job()
        valid = fixture(task)
        _, last = r.validate(task, 1, line(valid), "0" * 64, None)
        for key, value in (
            ("request", "changed"),
            ("token", "changed"),
            ("previous", "changed"),
            ("number", True),
        ):
            record = copy.deepcopy(valid)
            record["start"][key] = value
            with self.assertRaises(ValueError):
                r.validate(task, 1, line(record), "0" * 64, None)
        with self.assertRaisesRegex(ValueError, "clock"):
            r.validate(task, 1, line(valid), "0" * 64, last)
        with self.assertRaisesRegex(ValueError, "noncanonical"):
            r.validate(task, 1, b" " + line(valid), "0" * 64, None)
        for key, value in (("raw", "{}"), ("elapsed_ns", 100)):
            record = copy.deepcopy(valid)
            record["control"][key] = value
            with self.assertRaisesRegex(ValueError, "control"):
                r.validate(task, 1, line(record), "0" * 64, None)

    def test_invalid_and_missing(self):
        task = job()
        base = fixture(task)["machine"]
        for machine, status in (
            ({"ok": False, "failure": "OSError", "raw": "", "elapsed_ns": None}, "provider_failure"),
            (
                dict(base, ok=False, stats=dict(base["stats"], done_reason="length")),
                "unfinished_generation",
            ),
            (dict(base, raw=""), "empty_reply"),
            (dict(base, raw="oops"), "unparseable_reply"),
            (dict(base, raw="{}"), "invalid_review"),
        ):
            r.machine_check(machine)
            entry, ev = r.count_job(task, 1, dict(fixture(task), machine=machine))
            self.assertEqual(ev["status"], status)
            self.assertEqual(entry["machine"]["missed"], 1)
            self.assertEqual(entry["machine"]["accepted"], 0)

    def test_summaries(self):
        jobs = [
            replace(job(arm=arm), token=f"{i:020x}")
            for i, arm in enumerate(("claude.edit", "codex.edit", "claude.draft", "sentinel", "C"), 1)
        ]
        chain = []
        for i, task in enumerate(jobs, 1):
            record = fixture(task, i, r.sha(chain[-1]) if chain else "0" * 64)
            if task.arm == "codex.edit":
                record["machine"] = {"failure": "OSError", "ok": False, "raw": "", "elapsed_ns": None}
            chain.append(line(record))
        path = Mock()
        path.is_dir.return_value = False
        path.read_bytes.return_value = b"".join(chain)
        result = r.recount(jobs, {"assignment": {"toy": "claude"}}, path)
        totals, times = result["totals"], result["downstream_times"]
        self.assertEqual(totals["ordinary"]["review"]["jobs"], 4)
        self.assertEqual(totals["ordinary"]["review"]["machine"]["untimed_jobs"], 1)
        for group in ("A", "C", "D", "sentinel"):
            self.assertEqual(times[group]["machine"]["ns"], 97)
            self.assertEqual(times[group]["control"]["ns"], 5)
        self.assertEqual(times["ordinary"]["machine"]["ns"], 291)
        self.assertEqual(totals["ordinary"]["review"]["machine_stats"]["eval_count"]["sum"], 6)
        path.read_bytes.return_value = b"".join(chain[:-1])
        with self.assertRaisesRegex(ValueError, "expected 5"):
            r.receipt_lines(path, jobs)


class CompareLedgerTests(unittest.TestCase):
    def test_anchors_bytes_before_opening_rows(self):
        content = b'["abc"]'
        digest = r.sha(content)
        self.assertEqual(bound(content, digest), ["abc"])
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            bound(content + b" ", digest)

    def test_unavailable_is_distinct_from_zero(self):
        counts = Counter()
        record = {
            "control": {"elapsed_ns": 90},
            "machine": {"ok": False, "stats": None, "elapsed_ns": None, "failure": "OSError"},
        }
        record_runtime(counts, record)
        self.assertNotIn("measured_ns", counts)
        self.assertNotIn("load_duration", counts)
        record["machine"] = {"ok": True, "stats": {"load_duration": 0}, "elapsed_ns": 11}
        record_runtime(counts, record)
        self.assertIn("load_duration", counts)
        self.assertEqual(counts["load_duration"], 0)
        self.assertEqual(counts["load_duration_present"], 1)
        self.assertEqual(counts["load_duration_missing"], 1)
        self.assertEqual(counts["measured_ns"], 11)
        self.assertEqual(counts["measured_ns_missing"], 1)
        self.assertEqual(counts["control_ns"], 180)

    def test_requires_540_and_type_strict_values(self):
        rows = [{"n": n, "caught": 1} for n in range(540)]
        expected = [{"caught": 1, "n": n} for n in range(540)]
        compare_ledger(rows, expected)
        with self.assertRaisesRegex(ValueError, "540 physical jobs"):
            compare_ledger(rows[:-1], expected[:-1])
        expected[20]["caught"] = True
        with self.assertRaisesRegex(ValueError, "job 21"):
            compare_ledger(rows, expected)


if __name__ == "__main__":
    unittest.main()
