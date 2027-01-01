"""Build the standalone results page without network calls or historical code."""

import json
import sys
from pathlib import Path

from verify import seals, trial
from verify.data import case_path, digest, labels, read, require
from verify.targets import tables

from . import challenges, downstream

WEB = Path(__file__).with_name("web")
ORDINARY = (
    "G",
    "C",
    "A",
    "P",
    "D",
    "R",
    "claude.edit",
    "codex.edit",
    "claude.draft",
    "codex.draft",
    "full",
    "extended",
)
REPO = "https://github.com/omerakben/verification-harness"


def project_rows():
    """Retain all asserted data for the displayed suites, de-duplicated by point."""
    root = trial.ROOT
    cases = read(root / "authoring.json")["cases"]
    assignments = read(root / "sampling/decision.json")
    suites = trial.suites(root)
    additional = challenges.independent(root, cases)
    projects = []
    for c in cases:
        code = c["id"]
        folder = case_path(root, code)
        meta = read(folder / "metadata.json")
        brief, tests, _, _ = suites[code]
        old, new = tables(folder, read(root / "replay" / (code + ".json")))
        points = {}

        def ident(item, points=points, old=old, new=new):
            x = tuple(item["x"])
            require(item["expect"] == new[x], "viewer assumes exact assertions in this panel")
            if x not in points:
                points[x] = (len(points), old[x], new[x])
            return points[x][0]

        lists = {
            arm: [ident(item) for item in (tests[arm][:32] if arm == "extended" else tests[arm])]
            for arm in ORDINARY
        }
        lists["relation"] = [ident(item) for item in additional["cases"][code]["rows"]]
        witness = next(x for x in new if labels(brief, x) == meta["witness"])
        w = ident({"x": witness, "expect": new[witness]})
        projects.append(
            {
                **{k: c[k] for k in ("id", "project", "count", "changed", "primary", "impact")},
                "title": brief["title"],
                "rule": brief["rule"],
                "fields": brief["fields"],
                "reason": meta["reason"],
                "repo": meta["repo"],
                "fix": meta["fix"],
                "witness": w,
                "strict": code in assignments["strict"],
                "pairLists": lists,
                "points": [[list(x), a, b] for x, (_, a, b) in points.items()],
            }
        )
    return projects


def burdens():
    report = downstream.report()
    slim = {}
    for arm in ("C", "A", "G", "P", "D", "sentinel"):
        slim[arm] = report["per_arm"][arm]
    return slim


def build(*, preview=False):
    anchor = None
    if not preview:
        for stage in seals.STAGES:
            seals.verify_stage(stage)
        anchor = digest((trial.LOCKS / "evidence.json").read_bytes())
    data = {
        "repo": REPO,
        "projects": project_rows(),
        "burden": None if preview else burdens(),
        "anchor": anchor,
    }
    blob = json.dumps(data, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    # Escape script delimiters even inside text from an upstream source.
    blob = blob.replace("<", r"\u003c").replace(">", r"\u003e").replace("&", r"\u0026")
    template = (WEB / "page.html").read_text()
    for key, value in [
        ("CSS", (WEB / "page.css").read_text()),
        ("JS", (WEB / "page.js").read_text()),
        ("DATA", blob),
    ]:
        placeholder = "@@" + key + "@@"
        require(template.count(placeholder) == 1, "template marker")
        template = template.replace(placeholder, value.rstrip())
    return template


if __name__ == "__main__":
    sys.stdout.buffer.write(build().encode())
