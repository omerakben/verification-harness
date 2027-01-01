"""Generate the HTML source for the four-page research brief. No third-party imports."""

import sys
from html import escape

from verify import seals, trial
from verify.data import digest, require

from .explorer import REPO, WEB, burdens, project_rows


def project_rows_html(projects):
    html = []
    for p in projects:

        def hit(arm, p=p):
            return any(p["points"][i][1] != p["points"][i][2] for i in p["pairLists"][arm])

        label = "Higher" if p["impact"] == "high" else "Standard"
        cls = "" if hit("A") == hit("C") else "gain" if hit("A") else "loss"
        url = f"{REPO}/blob/main/study/cases/{p['id']}/history.md"
        row = (
            f'<tr class="{cls}"><th scope="row"><a href="{url}">{escape(p["project"])}</a></th>'
            f"<td>{label}</td><td>{p['changed']} / {p['count']}</td>"
        )
        row += "".join("<td>" + ("Hit" if hit(arm) else "Miss") + "</td>" for arm in ("A", "C", "D"))
        html.append(row + "</tr>")
    return "\n".join(html)


def curve(projects):
    result = []
    for n in (8, 12, 16, 24, 32):
        count = sum(
            any(p["points"][i][1] != p["points"][i][2] for i in p["pairLists"]["extended"][:n])
            for p in projects
        )
        result.append(
            f'<div>{n} per project<span><i style="inline-size:{count / len(projects):.3%}"></i></span><b>{count} / {len(projects)}</b></div>'
        )
    return "".join(result)


def duration(block):
    if not block:
        return "—"
    if block["timing"]["n"] != block["jobs"]:
        return f"{block['timing']['n']}/{block['jobs']} timed"
    seconds = block["timing"]["seconds"]
    if seconds is None:
        return "Untimed"
    if seconds < 0.001:
        return f"{seconds * 1e6:.0f} µs"
    if seconds < 1:
        return f"{seconds * 1000:.2f} ms"
    return f"{seconds:.2f} s"


def row(title, cells, tint):
    css = "green" if tint else ""
    numbers = "".join(f"<td>{escape(str(item))}</td>" for item in cells)
    return f'<tr class="{css}"><th scope="row">{escape(title)}</th>{numbers}</tr>'


def timings(data):
    def get(key, kind, source="machine"):
        return data[key][kind][source] if data else {}

    reviews, repairs = [], []
    for kind, name, source in (
        ("review", "Direct", "machine"),
        ("recompute", "Recompute", "machine"),
        ("review", "Rule", "control"),
    ):
        for key, label in (("A", "AI"), ("C", "optimizer")):
            block = get(key, kind, source)
            values = [block.get(k, "—") for k in ("accepted", "false_reject", "invalid", "unnecessary")]
            reviews.append(row(f"{name} · {label}", [*values, duration(block)], source == "control"))
    for kind, title in (("M1", "Schema"), ("M2", "Behavior")):
        for source, editor in (("machine", "Model"), ("control", "Script")):
            for key, label in (("A", "AI"), ("C", "optimizer")):
                block = get(key, kind, source)
                values = [
                    editor,
                    f"{block.get('faithful_suite', '—')}/18",
                    f"{block.get('caught_after', '—')}/{block.get('caught_before', '—')}",
                    block.get("stale", "—"),
                    block.get("lost", "—"),
                    duration(block),
                ]
                repairs.append(row(f"{title} · {label}", values, source == "control"))
    direct, other = get("sentinel", "review"), get("sentinel", "recompute")
    referee = get("sentinel", "review", "control")
    return {
        "REVIEW": "".join(reviews),
        "REPAIR": "".join(repairs),
        "DIRECT": direct.get("found", "—"),
        "RECOMPUTE": other.get("found", "—"),
        "EXACT1": direct.get("exact", "—"),
        "EXACT2": other.get("exact", "—"),
        "RULE": f"{referee.get('exact', '—')}/{referee.get('jobs', '—')}",
    }


def build(*, preview=False):
    if not preview:
        for stage in seals.STAGES:
            seals.verify_stage(stage)
    projects = project_rows()
    template = (WEB / "brief.html").read_text(encoding="utf8")
    header = (
        '<header><div class="wordmark"><span class="logo" aria-hidden="true"><i></i><i></i><i></i></span>'
        " Verification Harness</div>Study 03 &nbsp; / &nbsp; Blind authoring &nbsp; · &nbsp; 01 Jan 2027</header>"
    )
    values = {
        "REPO": REPO,
        "HEAD": header,
        "STRIP": "".join(
            f'<i class="{k}"></i>' * n
            for k, n in (("both", 10), ("first", 4), ("second", 1), ("none", 3))
        ),
        "PROJECTS": project_rows_html(projects),
        "CURVE": curve(projects),
        "ANCHOR": "Local layout proof"
        if preview
        else digest((trial.LOCKS / "evidence.json").read_bytes()),
        **timings(None if preview else burdens()),
    }
    for n in range(1, 5):
        values[f"FOOT{n}"] = (
            f'<footer><a href="{REPO}">github.com/omerakben/verification-harness</a>'
            f"<span>Research brief &nbsp; / &nbsp; 0{n} of 04</span></footer>"
        )
    for name, value in values.items():
        tag = f"@@{name}@@"
        require(tag in template, "missing placeholder " + name)
        template = template.replace(tag, str(value))
    require("@@" not in template, "unresolved template tag")
    return template


if __name__ == "__main__":
    sys.stdout.buffer.write(build().encode("utf8"))
