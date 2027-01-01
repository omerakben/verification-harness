"""Bounded process transport. Only run executables and historical sources you trust."""

import os
import selectors
import signal
import subprocess
import tempfile
import time
from pathlib import Path

from .data import MAX_BYTES, require


def run(
    args: list[str],
    payload: bytes,
    *,
    timeout: float = 25,
    limit: int = MAX_BYTES,
    protected: bool = False,
) -> tuple[bytes, int]:
    """POSIX. No inherited credentials, writable home, terminal, shell or retry."""
    require(os.name == "posix" and timeout > 0 and limit > 0, "expected POSIX and positive bounds")
    require(
        args and all(type(s) is str and s for s in args) and Path(args[0]).is_absolute(),
        "absolute executable required",
    )
    require(len(payload) <= MAX_BYTES, "request too large")
    with tempfile.TemporaryDirectory(prefix="vh-") as directory, tempfile.TemporaryFile() as input_file:
        input_file.write(payload)
        input_file.seek(0)
        env = {
            "HOME": directory,
            "TMPDIR": directory,
            "TZ": "UTC",
            "PATH": os.defpath,
            "LANG": "en_US.UTF-8",
            "LC_ALL": "C",
            "NO_COLOR": "1",
        }
        if protected and Path("/usr/bin/sandbox-exec").exists():
            # Extra local restraint on macOS. This is not a portable code sandbox.
            profile = (
                "(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (subpath "
                + '"'
                + str(Path(directory).resolve())
                + '"))'
            )
            args = ["/usr/bin/sandbox-exec", "-p", profile, *args]
        started = time.monotonic_ns()
        deadline = time.monotonic() + timeout
        with (
            subprocess.Popen(
                args,
                cwd=directory,
                stdin=input_file,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                env=env,
                start_new_session=True,
            ) as child,
            selectors.DefaultSelector() as selector,
        ):
            try:
                chunks = bytearray()
                selector.register(child.stdout, selectors.EVENT_READ)
                while True:
                    left = deadline - time.monotonic()
                    if left <= 0 or not selector.select(left):
                        raise TimeoutError("transport timeout")
                    data = os.read(child.stdout.fileno(), min(65536, limit + 1 - len(chunks)))
                    if not data:
                        break
                    chunks.extend(data)
                    require(len(chunks) <= limit, "oversized reply")
                require(
                    child.wait(timeout=max(0, deadline - time.monotonic())) == 0, "nonzero process exit"
                )
                return bytes(chunks), time.monotonic_ns() - started
            finally:
                if child.poll() is None:
                    try:
                        os.killpg(child.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
