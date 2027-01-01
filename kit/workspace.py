"""Coordinator-only folders and write-once receipts for the two pilot stages."""

import secrets
from pathlib import Path

from verify.data import MAX_BYTES, canonical, digest, parse, require, save, stable

from .assignment import ROLES, allocate, packets, suites
from .cases import calibration, load_cases, rehearsal_cases
from .responses import validate_response

PRIVATE_LIMIT = 40 * MAX_BYTES


def _bytes(path, limit=MAX_BYTES):
    require(path.is_file() and not path.is_symlink(), "regular file required")
    with path.open("rb") as stream:
        content = stream.read(limit + 1)
    require(len(content) <= limit, "file too large")
    return content


def source_file(path):
    return parse(_bytes(path, PRIVATE_LIMIT))


def _same(path, content):
    require(_bytes(path) == canonical(content) + b"\n", "frozen material has changed")


def _seal(path, content):
    if path.exists():
        _same(path, content)
    else:
        save(path, content)


def _directory(path):
    require(path.is_dir() and not path.is_symlink(), "expected an ordinary study directory")
    return path


def _names(path):
    # Ignore the Finder directory index. Never process subdirectories or aliases as returns.
    return {f.name for f in _directory(path).iterdir() if f.name != ".DS_Store"}


def _groups(batch):
    for role in ROLES:
        files = {p["token"] + ".json": p for p in batch if p["role"] == role}
        if files:
            yield role + "s", files


def _packet_files(root, batch, *, create=False):
    for group, files in _groups(batch):
        folder = root / group
        if create:
            folder.mkdir(mode=0o700, exist_ok=True)
        require(_names(folder) <= files.keys(), "unexpected file in packet directory")
        for name, packet in files.items():
            if create:
                _seal(folder / name, packet)
            else:
                _same(folder / name, packet)


def _returns(root, batch, allow_missing):
    answers, receipts, seen = {}, {}, set()
    for group, files in _groups(batch):
        folder = _directory(root / "returns") / group
        names = _names(folder)
        require(names <= files.keys(), "duplicate, renamed or unknown return")
        require(allow_missing or names == files.keys(), "missing returns, collection is still open")
        for name, packet in files.items():
            token = packet["token"]
            require(token not in receipts, "duplicate participant")
            if name not in names:
                receipts[token] = None
                continue
            content = _bytes(folder / name)
            response = parse(content)
            validate_response(packet, response)
            # Also catch a copied return whose token and job IDs alone were changed.
            fingerprint = stable(
                [{k: v for k, v in entry.items() if k != "id"} for entry in response["jobs"]]
            )
            require(fingerprint not in seen, "duplicate response content")
            seen.add(fingerprint)
            receipts[token] = digest(content)
            answers.update({entry["id"]: entry for entry in response["jobs"]})
    return answers, receipts


class Pilot:
    """One sealed allocation. No packet or human return is overwritten."""

    def __init__(self, root, state):
        require(
            type(state) is dict
            and set(state) == {"seed", "rehearsal", "source"}
            and type(state["seed"]) is str
            and type(state["rehearsal"]) is bool,
            "invalid study state",
        )
        self.root = Path(root)
        self.private = self.root / "private"
        self.rehearsal = state["rehearsal"]
        self.cases = load_cases(state["source"], self.rehearsal)
        self.plan = allocate(state["seed"])
        self.authors = packets(self.cases, self.plan, self.rehearsal)
        self.commitment = stable(
            state,
            self.plan,
            self.authors,
            [c.optimizer for c in self.cases],
            calibration().brief,
            calibration().starter,
        )

    @classmethod
    def create(cls, root, *, source=None, seed=None):
        rehearsal = source is None
        require(rehearsal or seed is None, "a fixed seed is for rehearsal only")
        state = {
            "seed": secrets.token_hex(32) if seed is None else stable("exercise", seed),
            "rehearsal": rehearsal,
            "source": rehearsal_cases() if rehearsal else source,
        }
        pilot = cls(root, state)
        pilot.root.mkdir(mode=0o700, parents=True, exist_ok=False)
        pilot.private.mkdir(mode=0o700)
        save(pilot.private / "state.json", state)
        save(pilot.private / "allocation.json", pilot.commitment)
        for role in ROLES:
            (pilot.root / "returns" / (role + "s")).mkdir(mode=0o700, parents=True)
        _packet_files(pilot.root, pilot.authors, create=True)
        return pilot

    @classmethod
    def open(cls, root):
        private = _directory(_directory(Path(root)) / "private")
        pilot = cls(root, source_file(private / "state.json"))
        _same(private / "allocation.json", pilot.commitment)
        _packet_files(pilot.root, pilot.authors)
        return pilot

    def _stage(self, *, prepare=False, allow_missing=False):
        answers, receipts = _returns(self.root, self.authors, allow_missing)
        submitted = suites(self.cases, self.plan, answers)
        downstream = packets(self.cases, self.plan, self.rehearsal, submitted)
        seal = stable(self.commitment, receipts, downstream)
        path = self.private / "authors.json"
        if prepare:
            _seal(path, seal)
        else:
            _same(path, seal)
        ready = self.private / "prepared.json"
        _packet_files(self.root, downstream, create=prepare and not ready.exists())
        if prepare:
            _seal(ready, seal)
        else:
            _same(ready, seal)
        return answers, submitted, downstream, seal

    def prepare(self, *, allow_missing=False):
        _, _, _, seal = self._stage(prepare=True, allow_missing=allow_missing)
        return seal

    def score(self, *, allow_missing=False):
        from .scoring import analyze

        authors, submitted, downstream, seal = self._stage(allow_missing=True)
        responses, receipts = _returns(self.root, downstream, allow_missing)
        report = analyze(self.cases, self.plan, authors | responses, submitted, self.rehearsal)
        final = stable(seal, receipts, report)
        _seal(self.private / "scored.json", final)
        _seal(self.root / "report.json", report)
        return final, report

    def simulate(self, phase):
        from .simulate import example_return

        require(self.rehearsal, "synthetic responses are disabled in a real pilot")
        require(phase in ("authors", "downstream"), "unknown simulation phase")
        marker = "authors.json" if phase == "authors" else "scored.json"
        require(not (self.private / marker).exists(), "collection is already sealed")
        if phase == "authors":
            batch = self.authors
        else:
            _, _, batch, _ = self._stage(allow_missing=True)
        _, receipts = _returns(self.root, batch, True)
        for group, files in _groups(batch):
            for name, packet in files.items():
                if receipts[packet["token"]] is None:
                    response = example_return(packet, self.cases)
                    validate_response(packet, response)
                    save(self.root / "returns" / group / name, response)
        _returns(self.root, batch, False)
        return sum(value is None for value in receipts.values())
