"""Exercise real packet-to-download flows on invented data, without a server.

Optional lab tool. Pass the Python interpreter used by the coordinator as the first
argument, then a Playwright engine name. Only the runner needs Playwright installed.
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
URI = (ROOT / "human-trial.html").as_uri()


def run_kit(command, work, *args):
    result = subprocess.run(
        [sys.argv[1], "-m", "kit", command, str(work), *args],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
        timeout=60,
    )
    return json.loads(result.stdout)


def click(page, name):
    page.get_by_role("button", name=name, exact=True).click()


def enroll(page, path):
    page.goto(URI)
    page.locator("#packet").set_input_files(path)
    page.locator('[name="consent"]').check()
    page.locator('[name="eligible"]').check()
    click(page, "Continue to practice")
    page.locator('[name="practice"][value="1"]').check()
    click(page, "Check answer")


def answers(page, job):
    kind = job["kind"]
    if kind in ("hand", "assisted"):
        for keep in page.locator('input[value="keep"]').all():
            keep.check()
    if kind == "assisted":
        for r in job["suggestions"]:
            page.locator(f'[name="decision{r["slot"]}"][value="adopt"]').check()
    elif kind == "review":
        page.locator('[name="clear"]').check()
    elif kind in ("M1", "M2"):
        # Exercise edits through visible HTML controls. No study files or score keys.
        for row in job["rows"]:
            n = row["slot"]
            if kind == "M1":
                dims = [len(f["values"]) for f in job["brief"]["fields"]]
                new = [d - v - 1 for d, v in zip(dims, row["x"], strict=True)][::-1]
                for i, value in enumerate(new):
                    page.locator(f'[name="slot{n}field{i}"]').select_option(str(value))
            elif row["x"][0] == 0:
                page.locator(f'[name="expected{n}"]').fill(json.dumps("REVIEW:" + row["expect"]))
    click(page, "Submit task")
    page.locator('[name="workload"][value="3"]').check()
    page.locator('[name="recognized"][value="no"]').check()
    if kind not in ("hand", "assisted"):
        page.locator('[name="guess"][value="unsure"]').check()
    click(page, "Save survey")


def one_packet(browser, path, work):
    packet = json.loads(path.read_bytes())
    page = browser.new_page(accept_downloads=True, offline=True, viewport={"width": 390, "height": 844})
    page.set_default_timeout(6000)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on(
        "request", lambda r: errors.append(r.url) if not r.url.startswith(("file:", "blob:")) else None
    )
    enroll(page, path)
    for job in packet["jobs"]:
        click(page, "Start task")
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        answers(page, job)
    with page.expect_download() as capture:
        click(page, "Save response file")
    download = capture.value
    assert download.suggested_filename == path.name
    target = work / "returns" / path.parent.name / path.name
    assert not target.exists()
    download.save_as(target)
    response = json.loads(target.read_bytes())
    assert response["token"] == packet["token"]
    assert all(j["status"] == "submitted" for j in response["jobs"])
    assert not errors, errors
    page.close()
    return len(response["jobs"])


def main():
    engine_name = sys.argv[2]
    with tempfile.TemporaryDirectory() as root, sync_playwright() as tools:
        work = Path(root) / "rehearsal"
        browser = getattr(tools, engine_name).launch()
        cases = packets = 0
        run_kit("init", work, "--rehearsal", "--seed", "23")
        for role in ("authors", "reviewers", "maintainers"):
            for path in sorted((work / role).glob("*.json")):
                cases += one_packet(browser, path, work)
                packets += 1
            if role == "authors":
                run_kit("prepare", work)
            print(role, cases, "tasks so far", flush=True)
        assert (packets, cases) == (15, 69)
        proof = run_kit("score", work)
        assert proof == run_kit("score", work)
        print(engine_name, browser.version, packets, "packets", cases, "tasks", proof)
        browser.close()


if __name__ == "__main__":
    main()
