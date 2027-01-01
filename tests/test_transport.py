"""Exercise real transports with inert local fixtures and corrupt receipts."""

import io
import os
import subprocess
import sys
import tarfile
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from verify.archive import extract, fetch, pin, safe_path
from verify.author import send_to_process
from verify.data import digest, save
from verify.example import BRIEF
from verify.runner import run
from verify.targets import evaluate, tables
from verify.trial import confirm, save_lock


class Transport(unittest.TestCase):
    def call(self, code, **kwargs):
        return run([sys.executable, "-I", "-B", "-S", "-c", code], b"{}", **kwargs)

    def test_clean_environment_and_pipe(self):
        with patch.dict(os.environ, {"FIXTURE_PRIVATE": "local"}):
            data, ns = self.call(
                'import os,sys; assert "FIXTURE_PRIVATE" not in os.environ; print(sys.stdin.read())',
                protected=True,
            )
        self.assertEqual(data, b"{}\n")
        self.assertGreater(ns, 0)

    def test_restrict_process(self):
        with self.assertRaises(ValueError):
            run(["relative"], b"")
        with self.assertRaisesRegex(ValueError, "oversized"):
            self.call('print("abc")', limit=3)
        with self.assertRaisesRegex(ValueError, "nonzero"):
            self.call('print("{}");raise SystemExit(1)')
        with self.assertRaises((TimeoutError, subprocess.TimeoutExpired)):
            self.call("import time;time.sleep(1)", timeout=0.04)

    def test_adapter(self):
        data, elapsed = send_to_process(
            sys.executable,
            ["-I", "-S", "-c", 'import sys;assert "blind test author" in sys.stdin.read();print("{}")'],
            [],
            "edit",
        )
        self.assertEqual(data, b"{}\n")
        self.assertGreater(elapsed, 0)

    def test_write_once(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "record.json"
            save(p, {"first": True})
            with self.assertRaises(FileExistsError):
                save(p, {})
            self.assertIn("first", p.read_text())

    def test_inventory_rejects_change(self):
        with tempfile.TemporaryDirectory() as d:
            old = Path.cwd()
            try:
                os.chdir(d)
                path = Path("test.txt")
                path.write_text("data")
                save_lock(Path("lock.json"), [path])
                self.assertEqual(confirm(Path("lock.json")), 1)
                path.write_text("other")
                with self.assertRaises(ValueError):
                    confirm(Path("lock.json"))
            finally:
                os.chdir(old)


class Archives(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)
        self.cache = self.path / "cache"
        self.cache.mkdir()
        self.url = "https://codeload.github.com/fiction/demo/tar.gz/main"

    def info(self, data):
        name = digest(data)
        p = self.cache / name
        p.write_bytes(data)
        return {"root": "package", "license": "LICENSE", "url": self.url, "sha256": name}

    def simple_archive(self, name="package/LICENSE", data=b"ok"):
        content = io.BytesIO()
        with zipfile.ZipFile(content, "w") as z:
            z.writestr(name, data)
        return self.info(content.getvalue())

    def test_checksum_and_network(self):
        record = self.simple_archive()
        path = fetch(record, self.cache)
        path.write_bytes(b"tampered")
        with self.assertRaises(ValueError):
            fetch(record, self.cache, online=True)
        with self.assertRaises(FileNotFoundError):
            fetch(record, self.path / "absent")
        for url in (
            "http://codeload.github.com/x",
            "https://other.example/x",
            "https://x@files.pythonhosted.org/file",
            "https://registry.npmjs.org/a/../b",
        ):
            with self.assertRaises(ValueError):
                pin({**record, "url": url})

    def test_file_boundaries(self):
        for name in ("/x", "..", "a/../x", "C:/x", "A\\B", "\0"):
            with self.assertRaises(ValueError):
                safe_path(name)
        info = self.simple_archive("../outside")
        with self.assertRaisesRegex(ValueError, "unsafe"):
            extract(fetch(info, self.cache), info, self.path / "unpack")
        self.assertFalse((self.path / "outside").exists())

    def test_links_not_materialized(self):
        stream = io.BytesIO()
        with tarfile.open(fileobj=stream, mode="w:gz") as tar:
            normal = tarfile.TarInfo("package/LICENSE")
            normal.size = 2
            tar.addfile(normal, io.BytesIO(b"ok"))
            link = tarfile.TarInfo("package/x")
            link.type = tarfile.SYMTYPE
            link.linkname = "LICENSE"
            tar.addfile(link)
        info = self.info(stream.getvalue())
        out = extract(fetch(info, self.cache), info, self.path / "out")
        self.assertFalse((out / "x").exists())
        self.assertEqual((out / "LICENSE").read_bytes(), b"ok")

    def test_synthetic_proof(self):
        p = self.path
        metadata = {
            "repo": "fiction/demo",
            "project": "demo",
            "fix": "1" * 40,
            "parent": "2" * 40,
            "before": {**self.simple_archive(data=b"earlier"), "url": self.url.replace("main", "2" * 40)},
            "after": {**self.simple_archive(data=b"later"), "url": self.url.replace("main", "1" * 40)},
            "license": "test",
            "impact": "standard",
            "reason": "example",
            "witness": ["A", "1", "2"],
            "wrong": "?",
            "right": "A-3",
            "changed": 4,
            "size": 64,
        }
        save(p / "metadata.json", metadata)
        save(p / "brief.json", BRIEF)
        (p / "history.md").write_text("Demonstration only")
        (p / "rule.py").write_text('def rule(v):return v[0]+"-"+str(int(v[1])+int(v[2]))')
        (p / "worker.py").write_text("""import json,sys,pathlib
flag = (pathlib.Path(sys.argv[1])/"LICENSE").read_text()=="earlier"
print(json.dumps(["?" if flag and [b,c]==["1","2"] else a+"-"+str(int(b)+int(c)) for a,b,c in json.load(sys.stdin)]))
""")
        proof = evaluate(p, self.cache, replicate=True)
        old, new = tables(p, proof)
        self.assertEqual(sum(old[x] != new[x] for x in old), 4)
        proof["before"]["runs"][2]["values"][0] = "different"
        with self.assertRaisesRegex(ValueError, "replicate"):
            tables(p, proof)
