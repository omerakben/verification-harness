"""Opt-in download and extraction of explicitly pinned, upstream public archives."""

import http.client
import re
import tarfile
import zipfile
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit

from .data import digest, require

HOSTS = {"codeload.github.com", "registry.npmjs.org", "files.pythonhosted.org"}
PACKED = 128 << 20
UNPACKED = 512 << 20


def pin(info):
    require(set(info) == {"url", "sha256", "root", "license"}, "archive fields")
    require(re.fullmatch("[a-f0-9]{64}", info["sha256"]), "archive digest")
    url = urlsplit(info["url"])
    require(
        url.scheme == "https" and url.netloc in HOSTS and not (url.query or url.fragment),
        "archive origin",
    )
    require(url.path.startswith("/") and ".." not in PurePosixPath(url.path).parts, "archive path")
    if info["root"] != ".":
        safe_path(info["root"])
    safe_path(info["license"])
    return url


def fetch(info, cache: Path, *, online=False) -> Path:
    url = pin(info)
    path = cache / info["sha256"]
    if not path.exists():
        if not online:
            raise FileNotFoundError(f"missing {path.name}, run fetch first")
        conn = http.client.HTTPSConnection(url.netloc, timeout=60)
        try:
            conn.request("GET", url.path, headers={"User-Agent": "Verification-Harness/0.3"})
            response = conn.getresponse()
            require(response.status == 200, f"archive HTTP status {response.status}")
            body = response.read(PACKED + 1)
        finally:
            conn.close()
        require(len(body) <= PACKED and digest(body) == path.name, "download size or checksum mismatch")
        cache.mkdir(exist_ok=True, parents=True)
        with path.open("xb") as fd:
            fd.write(body)
    require(
        path.is_file()
        and not path.is_symlink()
        and path.stat().st_size <= PACKED
        and digest(path.read_bytes()) == path.name,
        "cached archive mismatch",
    )
    return path


def safe_path(name):
    p = PurePosixPath(name)
    require(
        p.parts
        and not p.is_absolute()
        and ".." not in p.parts
        and "\\" not in name
        and ":" not in name
        and "\0" not in name,
        "unsafe path",
    )
    return p


def _entries(path):
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            for item in z.infolist():
                if not item.is_dir() and (item.external_attr >> 16 & 0o170000) in (0, 0o100000):
                    with z.open(item) as handle:
                        yield item.filename, item.file_size, handle
    else:
        with tarfile.open(path, "r|*") as t:
            for item in t:
                if item.isfile():
                    with t.extractfile(item) as handle:
                        yield item.name, item.size, handle


def extract(archive, info, destination):
    """Copy regular files only into a fresh tree. Ignore links, modes and ownership."""
    pin(info)
    require(
        archive.stat().st_size <= PACKED and digest(archive.read_bytes()) == info["sha256"],
        "extraction checksum mismatch",
    )
    destination.mkdir(exist_ok=False)
    total = 0
    for count, (name, size, stream) in enumerate(_entries(archive), 1):
        total += size
        require(count <= 100_000 and total <= UNPACKED and size >= 0, "archive limits")
        p = safe_path(name)
        if any(
            part.lower() in {".git", "node_modules", ".env", "auth.json", ".npmrc", ".netrc"}
            or part.lower().startswith(".env.")
            for part in p.parts
        ):
            continue
        target = destination / p
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as out:
            while data := stream.read(1 << 20):
                out.write(data)
        require(target.stat().st_size == size, "archive member length")
    root = destination / info["root"]
    require(root.is_dir() and (root / info["license"]).is_file(), "source or license missing")
    return root
