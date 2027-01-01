"""Small model-independent offline author example."""

import json
import subprocess
import sys
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

from examples.compare import grade, prepare, synthetic
from verify.author import prompt
from verify.data import canonical, digest


class OwnCase(unittest.TestCase):
    def test_prompt_is_restricted_to_contract_and_starters(self):
        key = synthetic()
        case, packet = prepare(key, "edit")
        self.assertEqual(set(packet), {"title", "id", "rule", "fields", "starter"})
        self.assertEqual(len(packet["starter"]), 8)
        _, draft = prepare(key, "draft")
        self.assertEqual(set(draft), set(packet) - {"starter"})
        other = deepcopy(key)
        other["affected"] = [other["repaired"].copy() for _ in range(3)]
        for run in other["affected"]:
            run[0] = "different"
        alternate, packet2 = prepare(other, "edit")
        self.assertEqual(packet, packet2)
        self.assertEqual(case.optimizer, alternate.optimizer)

    def test_delivered_vs_selection(self):
        case, _ = prepare(synthetic(), "edit")
        raw = Path("examples/reveal.json").read_bytes()
        grades = grade(case, "edit", raw)["scores"]
        self.assertEqual(grades["candidate"]["usable_hit"], 1)
        self.assertEqual(grades["optimizer"]["selection"], 0)
        self.assertEqual(grades["starter"]["selection"], 0)
        false = grade(case, "edit", raw.replace(b"A-3", b"A-4"))["scores"]["candidate"]
        self.assertEqual((false["selection"], false["delivered"], false["false_slots"]), (1, 0, [1]))
        bad = grade(case, "edit", b"malformed")["scores"]["candidate"]
        self.assertEqual((bad["missing"], bad["selection"]), (8, 0))

    def test_unstable_unsupported_or_wrong_reference_fails(self):
        for change in ("affected", "repaired", "extra", "oracle"):
            key = synthetic()
            if change == "affected":
                key[change][1][0] = "different"
            elif change == "extra":
                key["project"] = "not requested"
            else:
                key[change][0] = "bad"
            with self.assertRaises(ValueError):
                prepare(key, "edit")

    def test_cli_packet_replay_and_process(self):
        with tempfile.TemporaryDirectory() as folder:
            key_path = Path(folder) / "grid.json"
            base = [sys.executable, "-m", "examples.compare"]
            key_path.write_bytes(subprocess.check_output([*base, "--example-key"]))
            args = [*base, "--key", str(key_path)]
            public = subprocess.check_output(args)
            result = json.loads(subprocess.check_output([*args, "--reply", "examples/reveal.json"]))
            self.assertEqual(result["prompt_sha256"], digest(public))
            self.assertEqual(result["canonical_key_sha256"], digest(canonical(synthetic())))
            self.assertIsNone(result["elapsed_ns"])
            self.assertEqual(result["scores"]["candidate"]["usable_hit"], 1)
            _, task = prepare(synthetic(), "edit")
            self.assertEqual(prompt([task], "edit").encode(), public)
            reply = Path(folder) / "private-reply.txt"
            command = [
                *args,
                "--save-reply",
                str(reply),
                "--adapter",
                sys.executable,
                "-I",
                "-S",
                str(Path("examples/keep.py").resolve()),
            ]
            out = subprocess.check_output(command)
            run = json.loads(out)
            self.assertEqual(digest(reply.read_bytes()), run["reply_sha256"])
            self.assertEqual(reply.stat().st_mode & 0o077, 0)
            self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)
            self.assertEqual(digest(reply.read_bytes()), run["reply_sha256"])
            self.assertGreater(run["elapsed_ns"], 0)
            self.assertEqual(run["prompt_sha256"], digest(public))
            self.assertEqual(run["scores"]["candidate"], run["scores"]["starter"])
