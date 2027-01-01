"""Human kit regression tests. Every case and every return here is synthetic."""

import subprocess
import sys
import tempfile
import unittest
from collections import Counter, defaultdict
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

from kit.assignment import ARMS, CHANGES, CONTROL, HUMAN, allocate, packets, suites
from kit.cases import calibration, load_cases, rehearsal_cases, starter
from kit.responses import actions, validate_response
from kit.scoring import analyze
from kit.simulate import example_return
from kit.workspace import Pilot
from verify.data import canonical, domain, parse, read, row, save, shape, stable
from verify.example import BRIEF, fixture


def _temporary(test):
    base = Path(".local/kit-engine")
    base.mkdir(parents=True, exist_ok=True)
    directory = tempfile.TemporaryDirectory(dir=base)
    test.addCleanup(directory.cleanup)
    return Path(directory.name) / "study"


def _synthetic_source():
    # Exercise real-mode validation on independent synthetic inputs, never on trial data.
    source = rehearsal_cases()
    source["fresh"] = True
    for j, item in enumerate(source["cases"]):
        fields = [{"name": name, "values": [str(i) for i in range(4)]} for name in ("a", "b", "c")]
        item["brief"] = {
            "title": f"Running total {j}",
            "fields": fields,
            "rule": f"Return the sum of a, b, c and {j} as a decimal string.",
        }
        values = [str(sum(x) + j) for x in domain((4, 4, 4))]
        item["oracle"] = values
        item["repaired"] = values.copy()
        item["affected"] = [["?", *values[1:]] for _ in range(3)]
        item["suggestions"] = []
    return source


def _learning_times(plan):
    """Artificial seconds depend on position and practice alone, never on source."""
    counts, times = Counter(), {}
    for job in plan:
        if job.role == "author":
            seconds = 180
        elif job.role == "reviewer":
            seconds = (180, 150, 120, 120, 120, 120, 120)[job.period - 1]
        else:
            curve = (300, 120, 90) if job.kind == "M1" else (180, 60, 45)
            seconds = curve[counts[job.token, job.kind]]
            counts[job.token, job.kind] += 1
        times[job.id] = seconds * 1000
    return times


class CaseTests(unittest.TestCase):
    def test_starter_data_minimization_and_controls(self):
        source = rehearsal_cases()
        cases = load_cases(source, True)
        for raw, case in zip(source["cases"], cases, strict=True):
            public = starter({key: raw[key] for key in ("brief", "oracle")})
            self.assertEqual(public, {"brief": case.brief, "rows": case.starter})
            self.assertLessEqual(
                sum(x != y for x, y in zip(case.starter, case.optimizer, strict=True)), 3
            )
            for r in case.starter + case.optimizer:
                self.assertEqual(case.new[tuple(r["x"])], r["expect"])
        with self.assertRaises(ValueError):
            starter(source["cases"][0])

    def test_preflight_rejects_bad_observations_and_suggestions(self):
        for problem in (
            "oracle",
            "repair",
            "constant",
            "no_bug",
            "too_many",
            "run_count",
            "unstable",
            "repeated",
            "unknown",
            "starter",
            "same_slot",
            "same_input",
            "budget",
        ):
            source = rehearsal_cases()
            item = source["cases"][0]
            proposals = item["suggestions"]
            if problem == "oracle":
                item["oracle"].pop()
            if problem == "repair":
                item["repaired"][0] += "!"
            if problem == "constant":
                item["oracle"] = ["a"] * len(item["oracle"])
            if problem == "no_bug":
                item["affected"] = [item["oracle"]] * 3
            if problem == "too_many":
                item["affected"] = [["?"] * len(item["oracle"])] * 3
            if problem == "run_count":
                item["affected"].pop()
            if problem == "unstable":
                item["affected"][1][0] += "!"
            if problem == "repeated":
                item["project"] = source["cases"][1]["project"].upper()
            if problem == "unknown":
                item["brief"]["solution"] = "private"
            if problem == "starter":
                item["suggestions"] = starter({k: item[k] for k in ("brief", "oracle")})["rows"][:1]
            if problem == "same_slot":
                proposals[0]["slot"] = proposals[1]["slot"]
            if problem == "same_input":
                proposals[0]["x"] = proposals[1]["x"]
            if problem == "budget":
                item["suggestions"] *= 2
            with self.subTest(problem=problem), self.assertRaises(ValueError):
                load_cases(source, True)

    def test_rehearsal_cannot_be_enrolled_or_simulation_used_in_real_mode(self):
        root = _temporary(self)
        source = rehearsal_cases()
        with self.assertRaises(ValueError):
            Pilot.create(root, source=source)
        source["fresh"] = True
        with self.assertRaises(ValueError):
            Pilot.create(root, source=source)
        source = _synthetic_source()
        with self.assertRaises(ValueError):
            Pilot.create(root, source=source, seed=42)
        pilot = Pilot.create(root, source=source)
        self.assertFalse(pilot.rehearsal)
        with self.assertRaises(ValueError):
            pilot.simulate("authors")
        with self.assertRaises(FileExistsError):
            Pilot.create(root)

    def test_shared_practice_case_cannot_be_renamed_and_enrolled(self):
        source = _synthetic_source()
        old, new, _ = fixture()
        source["cases"][0].update(
            brief={**BRIEF, "title": "Different name"},
            oracle=list(new.values()),
            repaired=list(new.values()),
            affected=[list(old.values())] * 3,
        )
        with self.assertRaisesRegex(ValueError, "practice case"):
            load_cases(source, False)

    def test_rewording_practice_is_not_fresh(self):
        source = rehearsal_cases()
        source["fresh"] = True
        for case in source["cases"]:
            case["brief"]["rule"] += " Preserve punctuation."
            case["brief"]["fields"][0]["name"] = "changed"
            case["suggestions"] = []
        with self.assertRaisesRegex(ValueError, "practice case"):
            load_cases(source, False)

    def test_retired_examples_are_blocked_without_loading_study_data(self):
        source = _synthetic_source()
        with (
            patch("kit.cases.read", return_value={"example": "matched"}),
            patch(
                "kit.cases.behavior_id",
                side_effect=["matched", "b", "c", "d", "e", "f"] + ["practice"] * 8,
            ),
        ):
            with self.assertRaisesRegex(ValueError, "retired study"):
                load_cases(source, False)

    def test_coordinator_only_values_never_reach_files_for_participants(self):
        source = _synthetic_source()
        for item in source["cases"]:
            item["project"] = "HIDDEN-PROJECT-" + item["project"]
            for run in item["affected"]:
                for i, y in enumerate(run):
                    if y != item["oracle"][i]:
                        run[i] = "HIDDEN-OUTPUT"
        root = _temporary(self)
        pilot = Pilot.create(root, source=source)
        pilot.prepare(allow_missing=True)
        for group in ("authors", "reviewers", "maintainers"):
            for f in (root / group).glob("*.json"):
                data = f.read_bytes()
                for forbidden in (b"HIDDEN-", b'"oracle"', b'"impact"', b'"seed"', b'"affected"'):
                    self.assertNotIn(forbidden, data)


class DesignTests(unittest.TestCase):
    def test_sentinel_is_one_plausible_error_without_a_duplicate_cue(self):
        case = calibration()
        values = [r["expect"] for r in case.starter]
        self.assertEqual(len(set(values)), 8)
        wrong = [r for r in case.starter if case.new[tuple(r["x"])] != r["expect"]]
        self.assertEqual(len(wrong), 1)
        neighbor = next(x for x, y in case.new.items() if y == wrong[0]["expect"])
        self.assertEqual(sum(a != b for a, b in zip(neighbor, wrong[0]["x"], strict=True)), 1)

    def test_position_change_exposure_and_learning_balance(self):
        calibration_positions = set()
        for seed in range(512):
            plan = allocate(stable("exercise", seed))
            times = _learning_times(plan)
            # The first two enrolled maintainers have especially slow initial attempts.
            slow = set(sorted({j.token for j in plan if j.role == "maintainer"})[:2])
            heterogeneous = Counter()
            periods, exposures, sources = defaultdict(Counter), defaultdict(Counter), defaultdict(Counter)
            counts, totals = Counter(), Counter()
            tasks, projects = defaultdict(list), defaultdict(set)
            control_at = {j.period for j in plan if j.arm == CONTROL}
            self.assertEqual(len(control_at), 1)
            calibration_positions.update(control_at)
            for j in plan:
                if j.arm in HUMAN:
                    if j.role == "author":
                        heterogeneous[j.arm] += 180
                    else:
                        heterogeneous[j.arm] += 390 if j.token in slow and j.period <= 2 else 90
                if j.role == "author" or j.arm == CONTROL:
                    continue
                tasks[j.token].append(j)
                projects[j.role, j.period].add(j.project)
                periods[j.period, j.kind][j.arm] += 1
                sources[j.token][j.arm] += j.period
                totals[j.arm] += times[j.id]
                if j.kind in CHANGES:
                    counts[j.token, j.kind] += 1
                    exposures[j.kind, counts[j.token, j.kind]][j.arm] += 1
            self.assertEqual(len(periods), 18)
            self.assertTrue(all(len(p) == 1 for p in projects.values()))
            self.assertTrue(all(c == dict.fromkeys(ARMS, 1) for c in periods.values()))
            self.assertEqual(len(exposures), 6)
            self.assertTrue(all(c == dict.fromkeys(ARMS, 2) for c in exposures.values()))
            self.assertTrue(all(len(set(c.values())) == 1 for c in sources.values()))
            self.assertEqual(len(set(totals.values())), 1)
            self.assertGreater(5 * heterogeneous["assisted"], 4 * heterogeneous["hand"])
            if seed == 60:
                self.assertEqual(heterogeneous, dict.fromkeys(HUMAN, 3300))
            for jobs in tasks.values():
                if jobs[0].role == "maintainer":
                    self.assertEqual({jobs[0].kind, jobs[1].kind}, set(CHANGES))
                    self.assertNotEqual(jobs[0].arm, jobs[1].arm)
        self.assertEqual(calibration_positions, {1, 4, 7})

    def test_balanced_randomization_for_different_seeds(self):
        for seed in range(32):
            plan = allocate(str(seed))
            people, cell_counts = defaultdict(list), Counter()
            self.assertEqual(len(plan), 69)
            self.assertEqual(len({j.id for j in plan}), 69)
            for job in plan:
                people[job.token].append(job)
                cell_counts[job.project, job.arm, job.kind] += 1
                self.assertEqual(sorted(job.slots), list(range(1, 9)))
            self.assertEqual(len(people), 15)
            for tasks in people.values():
                self.assertEqual(len({j.role for j in tasks}), 1)
                self.assertEqual(len({j.project for j in tasks}), len(tasks))
                if tasks[0].role == "author":
                    self.assertEqual({j.kind for j in tasks}, set(HUMAN))
                elif tasks[0].role == "reviewer":
                    self.assertEqual(
                        Counter(j.arm for j in tasks), {**dict.fromkeys(ARMS, 2), "calibration": 1}
                    )
                else:
                    self.assertEqual(
                        {(j.arm, j.kind) for j in tasks}, {(a, k) for a in ARMS for k in CHANGES}
                    )
            self.assertEqual(cell_counts.pop((6, "calibration", "review")), 3)
            self.assertEqual(len(cell_counts), 66)
            self.assertTrue(all(v == 1 for v in cell_counts.values()))
            for i in range(6):
                a, b = [j for j in plan if j.project == i and j.role == "author"]
                self.assertEqual(a.period, b.period)
                self.assertNotEqual(a.kind, b.kind)
        self.assertNotEqual(allocate("seed"), allocate("another"))
        self.assertEqual(allocate("seed"), allocate("seed"))


class ResponseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = load_cases(rehearsal_cases(), True)
        cls.plan = allocate("test")
        cls.author = packets(cls.cases, cls.plan, True)[0]
        cls.response = example_return(cls.author, cls.cases)
        cls.manual = next(i for i, j in enumerate(cls.author["jobs"]) if j["kind"] == "hand")
        cls.ai = 1 - cls.manual
        cls.suites = {
            (n, a): c.optimizer if a == "optimizer" else c.starter
            for n, c in enumerate(cls.cases)
            for a in ARMS
        }
        cls.batch = packets(cls.cases, cls.plan, True, cls.suites)

    def test_consent_and_closed_schema(self):
        validate_response(self.author, self.response)
        for key, value in (
            ("consent", False),
            ("eligible", 1),
            ("practice_passed", None),
            ("name", "person"),
            ("token", "0" * 32),
            ("version", True),
            ("jobs", self.response["jobs"][::-1]),
        ):
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_response(self.author, {**self.response, key: value})

    def test_clock_and_questionnaire(self):
        for key, value in (
            ("elapsed_ms", -2),
            ("interruptions", True),
            ("interruptions", -1),
            ("ended_ms", 1),
            ("workload", True),
            ("workload", 8),
            ("recognized", "yes"),
            ("unknown", 0),
            ("guess", "unsure"),
            ("status", "timeout"),
            ("rows", []),
        ):
            response = deepcopy(self.response)
            response["jobs"][0][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_response(self.author, response)
        response = deepcopy(self.response)
        second = response["jobs"][1]
        second["started_ms"] = response["jobs"][0]["started_ms"]
        second["ended_ms"] = second["started_ms"] + second["elapsed_ms"]
        with self.assertRaises(ValueError):
            validate_response(self.author, response)

    def test_timeout_and_interruption(self):
        for status, elapsed, valid in (
            ("timeout", 720000, True),
            ("timeout", 719999, False),
            ("interrupted", 0, True),
            ("interrupted", 720001, False),
        ):
            response = deepcopy(self.response)
            reply = response["jobs"][-1]
            reply.update(
                status=status,
                rows=[],
                actions=[],
                flags=[],
                elapsed_ms=elapsed,
                interruptions=1,
                ended_ms=reply["started_ms"] + elapsed,
                workload=None,
                recognized=None,
                guess=None,
            )
            if valid:
                validate_response(self.author, response)
                reply["recognized"] = False
            with self.assertRaises(ValueError):
                validate_response(self.author, response)

    def test_reject_revise_adopt_and_manual(self):
        response = deepcopy(self.response)
        job = self.author["jobs"][self.ai]
        reply = response["jobs"][self.ai]
        self.assertEqual(reply["actions"].count("adopt"), 2)
        reply["rows"][1] = job["rows"][1]
        reply["rows"][4]["expect"] = "  ✓  "
        with self.assertRaises(ValueError):
            validate_response(self.author, response)
        reply["actions"][1] = "reject"
        reply["actions"][4] = "revise"
        validate_response(self.author, response)
        job = self.author["jobs"][self.manual]
        reply = response["jobs"][self.manual]
        taken = {tuple(r["x"]) for r in job["rows"]}
        fresh = [x for x in domain(shape(job["brief"])) if x not in taken]
        for i, expected in enumerate(["", " ", "ü" * 256]):
            reply["rows"][i] = row(i + 1, fresh[i], expected)
            reply["actions"][i] = "manual"
        validate_response(self.author, response)
        reply["rows"][3] = row(4, fresh[3], "more")
        reply["actions"][3] = "manual"
        with self.assertRaises(ValueError):
            validate_response(self.author, response)

    def test_duplicate_input_existing_starter_invalid_values_and_slots(self):
        for issue in ("expect_only", "swap", "duplicate", "slot", "index", "expect", "length", "extra"):
            response = deepcopy(self.response)
            reply = response["jobs"][self.manual]
            first, second = reply["rows"][:2]
            if issue == "expect_only":
                first["expect"] += "x"
            if issue == "swap":
                first["x"], second["x"] = second["x"], first["x"]
            if issue == "duplicate":
                first["x"] = second["x"]
            if issue == "slot":
                first["slot"] = True
            if issue == "index":
                first["x"][0] = False
            if issue == "expect":
                first["expect"] = 5
            if issue == "length":
                first["expect"] = "Z" * 257
            if issue == "extra":
                first["comment"] = "extra"
            with self.subTest(issue=issue), self.assertRaises(ValueError):
                validate_response(self.author, response)

    def test_downstream_masking_reviews_and_independent_changes(self):
        self.assertEqual(len(self.batch), 9)
        by_id = {j.id: j for j in self.plan}
        for packet in self.batch:
            self.assertEqual(set(packet), {"version", "role", "rehearsal", "token", "jobs"})
            self.assertRegex(packet["token"], r"^[0-9a-f]{32}$")
            response = example_return(packet, self.cases)
            validate_response(packet, response)
            for job in packet["jobs"]:
                self.assertEqual(set(job), {"id", "kind", "limit_s", "brief", "rows", "suggestions"})
                self.assertFalse(job["suggestions"])
                self.assertEqual(set(job["brief"]), {"rule", "fields", "title"})
                mapping = by_id[job["id"]]
                if mapping.arm in ARMS:
                    suite = self.suites[mapping.project, mapping.arm]
                    for r in job["rows"]:
                        old = suite[mapping.slots[r["slot"] - 1] - 1]
                        self.assertEqual(r, {**old, "slot": r["slot"]})
            first = response["jobs"][0]
            if packet["role"] == "reviewer":
                for flags in ([1, 1], [True], [9], ["1"]):
                    first["flags"] = flags
                    with self.assertRaises(ValueError):
                        validate_response(packet, response)
            else:
                first["rows"][0]["expect"] = "a" * 263
                validate_response(packet, response)
                first["rows"][0]["expect"] += "a"
                with self.assertRaises(ValueError):
                    validate_response(packet, response)

    def _equal_author_inputs(self, plan, times, *, faulty=()):
        replies = {}
        assigned_by_id = {j.id: j for j in plan}
        downstream = packets(self.cases, plan, True, self.suites)
        for packet in [*packets(self.cases, plan, True), *downstream]:
            response = example_return(packet, self.cases)
            start = response["jobs"][0]["started_ms"]
            for job, reply in zip(packet["jobs"], response["jobs"], strict=True):
                assigned = assigned_by_id[job["id"]]
                if assigned.kind == "assisted":
                    reply["rows"] = job["rows"]
                    reply["actions"] = actions(job, reply["rows"])
                elif assigned.arm in faulty and assigned.kind == "review":
                    reply["flags"] = [] if assigned.arm == CONTROL else list(range(1, 9))
                elif assigned.arm in faulty and assigned.kind in CHANGES:
                    for r in reply["rows"]:
                        r["expect"] = "incorrect migration"
                reply["started_ms"] = start
                reply["elapsed_ms"] = times[assigned.id]
                reply["ended_ms"] = start + reply["elapsed_ms"]
                start = reply["ended_ms"] + 5000
                replies[assigned.id] = reply
            validate_response(packet, response)
        return self.cases, plan, replies, suites(self.cases, plan, replies)

    def test_gate_exact_threshold_and_rehearsal_exclusion(self):
        times = {j.id: 800 if j.arm == "assisted" else 1000 for j in self.plan}
        inputs = self._equal_author_inputs(self.plan, times)
        real_gate = analyze(*inputs, False)["gate"]
        self.assertEqual(real_gate["reduction_percent"], 20)
        self.assertTrue(real_gate["meets_numeric_thresholds"])
        self.assertTrue(real_gate["requires_quality_review"])
        self.assertFalse(any(real_gate["quality_warnings"].values()))
        self.assertFalse(analyze(*inputs, True)["gate"]["meets_numeric_thresholds"])
        job = next(j for j in self.plan if j.arm == "assisted")
        times[job.id] += 1
        inputs = self._equal_author_inputs(self.plan, times)
        self.assertFalse(analyze(*inputs, False)["gate"]["meets_numeric_thresholds"])

    def test_seed_353_learning_alone_cannot_generate_savings(self):
        plan = allocate(stable("exercise", 353))
        inputs = self._equal_author_inputs(plan, _learning_times(plan))
        report = analyze(*inputs, False)
        self.assertEqual(report["gate"]["reduction_percent"], 0)
        self.assertEqual(report["first_period"]["reduction_percent"], 0)
        self.assertFalse(report["gate"]["meets_numeric_thresholds"])

    def test_carryover_sensitivity_uses_projects_authored_in_first_period(self):
        times = {}
        for j in self.plan:
            if j.role == "author":
                times[j.id] = 630000 if j.arm == "hand" and j.period == 2 else 180000
            else:
                times[j.id] = 90000
        report = analyze(*self._equal_author_inputs(self.plan, times), False)
        self.assertTrue(report["gate"]["meets_numeric_thresholds"])
        self.assertTrue(report["gate"]["quality_warnings"]["time_threshold_only_in_full_sample"])
        self.assertEqual(report["first_period"]["combined_ms"], dict.fromkeys(HUMAN, 1350000))
        self.assertEqual(report["first_period"]["reduction_percent"], 0)

    def test_fast_perfect_authors_do_not_authorize_expansion_with_failed_downstream_work(self):
        times = {j.id: 700 if j.arm == "assisted" else 1000 for j in self.plan}
        failed = self._equal_author_inputs(self.plan, times, faulty=(*ARMS, CONTROL))
        report = analyze(*failed, False)
        gate = report["gate"]
        self.assertTrue(gate["meets_numeric_thresholds"])
        self.assertTrue(gate["requires_quality_review"])
        self.assertNotIn("eligible_for_expansion", gate)
        self.assertEqual(report["calibration"]["review"]["exact"], 0)
        self.assertEqual(report["downstream"]["review"]["hand"]["unnecessary"], 48)
        self.assertEqual(report["downstream"]["M2"]["assisted"]["exact"], 0)
        for key in (
            "calibration_incomplete_or_inexact",
            "review_incomplete_or_inexact",
            "maintenance_incomplete_or_unfaithful",
            "maintenance_detection_lost",
        ):
            self.assertTrue(gate["quality_warnings"][key])
        failed = self._equal_author_inputs(self.plan, times, faulty=("assisted",))
        warnings = analyze(*failed, False)["gate"]["quality_warnings"]
        self.assertTrue(warnings["additional_assisted_review_errors"])
        self.assertTrue(warnings["additional_assisted_maintenance_losses"])


class WorkspaceTests(unittest.TestCase):
    def test_no_socket_or_subprocess_needed(self):
        root = _temporary(self)
        with (
            patch("socket.socket", side_effect=AssertionError("network")),
            patch("subprocess.Popen", side_effect=AssertionError("external process")),
        ):
            pilot = Pilot.create(root, seed=7)
            pilot.simulate("authors")
            pilot.prepare()
            pilot.simulate("downstream")
            _, report = Pilot.open(root).score()
        self.assertTrue(report["gate"]["complete_primary_jobs"])

    def test_cli_rehearsal_reproducible_scoring_and_redaction(self):
        root = _temporary(self)

        def command(name, *args):
            raw = subprocess.check_output([sys.executable, "-B", "-m", "kit", name, root, *args])
            return parse(raw)

        self.assertTrue(command("init", "--rehearsal", "--seed", "23")["rehearsal"])
        self.assertEqual(command("simulate", "authors")["examples_created"], 6)
        self.assertEqual(command("simulate", "authors")["examples_created"], 0)
        self.assertEqual(command("prepare"), command("prepare"))
        self.assertEqual(command("simulate", "downstream")["examples_created"], 9)
        first = command("score")
        self.assertEqual(first, command("score"))
        report = read(root / "report.json")
        self.assertEqual(report["status"], {"submitted": 66})
        self.assertEqual(report["calibration"]["review"]["found"], 3)
        self.assertEqual(report["scores"]["hand"], report["scores"]["starter"])
        self.assertEqual(report["scores"]["assisted"]["false_failures"], 3)
        self.assertEqual(report["downstream"]["review"]["assisted"]["found"], 3)
        self.assertEqual(report["assistance"]["adopt"], 12)
        self.assertEqual(report["first_period"]["selection"]["projects"], 3)
        for kind in CHANGES:
            migrated = report["downstream"][kind]["assisted"]
            self.assertEqual(migrated["faithful_suite"], 6)
            self.assertEqual(migrated["stale"], 3)
            self.assertEqual(migrated["caught_after"], report["scores"]["assisted"]["delivered"])
        raw = canonical(report)
        for field in (b"started_ms", b"ended_ms", b"exercise-", b"token", b"expect"):
            self.assertNotIn(b'"' + field + b'"', raw)
        for f in (root / "returns").glob("*/*.json"):
            self.assertNotIn(f.stem.encode(), raw)

    def test_missing_author_and_downstream_never_count_as_saved_time(self):
        root = _temporary(self)
        pilot = Pilot.create(root, seed=3)
        with self.assertRaises(ValueError):
            pilot.prepare()
        pilot.prepare(allow_missing=True)
        with self.assertRaises(ValueError):
            pilot.score()
        _, report = pilot.score(allow_missing=True)
        self.assertEqual(report["status"], {"missing": 30, "unavailable": 36})
        self.assertEqual(report["gate"]["combined_ms"], dict.fromkeys(HUMAN))
        self.assertIsNone(report["gate"]["reduction_percent"])
        self.assertIsNone(report["work"]["hand"]["author"]["observed_ms"])
        self.assertEqual(report["scores"]["assisted"]["missing"], 48)
        self.assertFalse(report["gate"]["meets_numeric_thresholds"])

    def test_author_timeout_never_restores_starter_or_leaks_an_empty_suite(self):
        root = _temporary(self)
        pilot = Pilot.create(root, seed=4)
        packet = pilot.authors[0]
        response = example_return(packet, pilot.cases)
        final = response["jobs"][-1]
        arm = packet["jobs"][-1]["kind"]
        final.update(
            status="timeout",
            elapsed_ms=720000,
            ended_ms=final["started_ms"] + 720000,
            rows=[],
            actions=[],
            workload=None,
            recognized=None,
        )
        save(root / "returns" / "authors" / (packet["token"] + ".json"), response)
        self.assertEqual(pilot.simulate("authors"), 5)
        pilot.prepare()
        self.assertEqual(sum(len(read(f)["jobs"]) for f in (root / "maintainers").glob("*")), 34)
        pilot.simulate("downstream")
        _, report = pilot.score()
        self.assertEqual(report["status"], {"submitted": 62, "timeout": 1, "unavailable": 3})
        self.assertGreaterEqual(report["work"][arm]["author"]["observed_ms"], 720000)
        self.assertIsNone(report["gate"]["combined_ms"][arm])
        self.assertEqual(report["scores"][arm]["missing"], 8)

    def test_duplicates_and_mismatched_returns_rejected_before_sealing(self):
        root = _temporary(self)
        pilot = Pilot.create(root, seed=5)
        pilot.simulate("authors")
        inbox = root / "returns/authors"
        a, b = list(inbox.glob("*.json"))[:2]
        extra = inbox / (a.stem + " (1).json")
        extra.write_bytes(a.read_bytes())
        with self.assertRaises(ValueError):
            pilot.prepare(allow_missing=True)
        extra.unlink()
        b.write_bytes(a.read_bytes())
        with self.assertRaises(ValueError):
            pilot.prepare()
        b.write_bytes(b'{"token":0,"token":1}')
        with self.assertRaises(ValueError):
            pilot.prepare()
        b.unlink()
        b.symlink_to(a.name)
        with self.assertRaises(ValueError):
            pilot.prepare()
        self.assertFalse((root / "private/authors.json").exists())

    def test_frozen_receipts_packets_and_report_are_checked(self):
        root = _temporary(self)
        pilot = Pilot.create(root, seed=6)
        pilot.simulate("authors")
        pilot.prepare()
        pilot.simulate("downstream")
        pilot.score()
        for file in (
            root / "private/allocation.json",
            next((root / "authors").glob("*.json")),
            next((root / "returns/authors").glob("*.json")),
            next((root / "maintainers").glob("*.json")),
            next((root / "returns/reviewers").glob("*.json")),
            root / "report.json",
        ):
            content = file.read_bytes()
            file.write_bytes(content + b" ")
            with self.subTest(file=file), self.assertRaises(ValueError):
                Pilot.open(root).score()
            file.write_bytes(content)
        self.assertTrue(Pilot.open(root).score()[1]["rehearsal"])

    def test_copied_payload_with_replaced_identifiers_fails(self):
        root = _temporary(self)
        pilot = Pilot.create(root, seed=8)
        pilot.simulate("authors")
        pilot.prepare()
        pilot.simulate("downstream")
        a, b = list((root / "returns/reviewers").glob("*.json"))[:2]
        source, copy = read(a), read(b)
        for original, target in zip(source["jobs"], copy["jobs"], strict=True):
            target.update({**original, "id": target["id"]})
        b.write_bytes(canonical(copy))
        with self.assertRaisesRegex(ValueError, "duplicate response content"):
            pilot.score()
        self.assertFalse((root / "report.json").exists())
