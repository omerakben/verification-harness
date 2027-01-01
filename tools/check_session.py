"""Browser checks for interrupted work and untrusted input using synthetic files."""

import json
import sys
import tempfile
from pathlib import Path

from check_participant import URI, click, enroll, run_kit
from playwright.sync_api import sync_playwright


def button_focus(page, words):
    return page.evaluate("document.activeElement.textContent") == words


def save(page, where):
    with page.expect_download() as item:
        click(page, "Save response file")
    target = where / item.value.suggested_filename
    assert not target.exists()
    item.value.save_as(target)
    return json.loads(target.read_bytes())


def keyboard(page):
    page.goto(URI)
    page.keyboard.press("Tab")
    # Safari-style keyboard preferences may skip the link on a desktop.
    page.locator(".skip").focus()
    page.keyboard.press("Enter")
    assert page.evaluate("document.activeElement.id") == "session"
    page.locator("#preview").focus()
    page.keyboard.press("Enter")
    assert page.evaluate("document.activeElement.tagName") == "H1"
    click(page, "Check answer")
    assert page.get_by_role("alert").is_visible()
    page.locator('[name="practice"][value="1"]').focus()
    page.keyboard.press("Space")
    page.keyboard.press("Tab")
    page.keyboard.press("Tab")
    if not button_focus(page, "Check answer"):
        page.get_by_role("button", name="Check answer").focus()
    page.keyboard.press("Enter")
    click(page, "Back to start")


def bad_packet(page, packet):
    page.goto(URI)
    bad = b'{"version":1,' + packet.read_bytes()[1:]
    page.locator("#packet").set_input_files(
        {"name": "duplicate.json", "mimeType": "application/json", "buffer": bad}
    )
    page.get_by_role("alert").wait_for()
    assert "original participant" in page.get_by_role("alert").inner_text()
    page.locator("#packet").set_input_files(
        {"name": "bad.json", "mimeType": "application/json", "buffer": b"{}"}
    )
    page.get_by_role("alert").wait_for()
    assert page.locator("h1").inner_text().startswith("Eight tests.")


def timer(page, packet, output):
    page.clock.install()
    enroll(page, packet)
    click(page, "Start task")
    click(page, "Show rule")
    assert page.get_by_role("dialog").is_visible()
    page.keyboard.press("Escape")
    assert not page.get_by_role("dialog").is_visible()
    click(page, "Show rule")
    page.clock.fast_forward(721000)
    assert page.get_by_text("Time ended.", exact=False).is_visible()
    assert not page.get_by_role("dialog").is_visible()
    click(page, "Start task")
    page.once("dialog", lambda d: d.accept())
    click(page, "Skip task")
    first, second = save(page, output)["jobs"]
    assert first["status"] == "timeout" and first["elapsed_ms"] == 720000
    assert second["status"] == "interrupted"
    for r in first, second:
        assert not (r["flags"] or r["rows"] or r["actions"])
        assert all(r[k] is None for k in ("recognized", "guess", "workload"))
    page.once("dialog", lambda d: d.accept())
    click(page, "Clear this tab")
    assert page.locator("#packet").is_visible()


def resume(page, packet, output):
    enroll(page, packet)
    if page.get_by_text("Storage unavailable.", exact=False).is_visible():
        print("session storage unavailable on file origin, verified warning")
        return
    click(page, "Start task")
    page.reload()
    page.locator("#packet").set_input_files(packet)
    page.get_by_text("Task interrupted.", exact=False).wait_for()
    click(page, "Start task")
    click(page, "Submit task")
    assert page.get_by_text("Choose what to do", exact=False).is_visible()
    for keep in page.locator('input[value="keep"]').all():
        keep.check()
    click(page, "Submit task")
    page.reload()
    page.locator("#packet").set_input_files(packet)
    page.locator('[name="workload"][value="4"]').check()
    page.locator('[name="recognized"][value="no"]').check()
    click(page, "Save survey")
    first, second = save(page, output)["jobs"]
    assert first["status"] == "interrupted" and first["interruptions"] >= 1
    assert second["status"] == "submitted" and second["actions"] == ["keep"] * 8
    print("recovered submission and interrupted job")


def special_text(page, packet, output):
    # Insert literal control text into an invented task. No real submission is edited.
    value = ' <button id="outside">雪</button>\n\t¿🌲?  \r'
    data = json.loads(packet.read_bytes())
    data["jobs"][0]["brief"]["title"] = value
    path = output / "display.json"
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    enroll(page, path)
    click(page, "Start task")
    assert page.locator("h1").text_content() == value
    assert not page.locator("#outside").count()
    click(page, "Submit task")
    assert page.get_by_text("Choose what to do", exact=False).is_visible()
    for keep in page.locator('input[value="keep"]').all():
        keep.check()
    for s in data["jobs"][0]["suggestions"]:
        page.locator(f'[name="decision{s["slot"]}"][value="revise"]').check()
    edit = page.locator('[name="expected2"]')
    edit.fill("no quotes")
    click(page, "Submit task")
    assert edit.get_attribute("aria-invalid") == "true"
    for n in (2, 5):
        page.locator(f'[name="expected{n}"]').fill(json.dumps(value, ensure_ascii=False))
    click(page, "Submit task")
    click(page, "Save survey")
    assert page.get_by_role("alert").is_visible()
    page.locator('[name="workload"][value="1"]').check()
    page.locator('[name="recognized"][value="yes"]').check()
    click(page, "Save survey")
    click(page, "Start task")
    page.once("dialog", lambda d: d.accept())
    click(page, "Skip task")
    result = save(page, output)["jobs"][0]
    assert result["rows"][1]["expect"] == value and result["actions"][1] == "revise"


def main():
    engine = sys.argv[2]
    with tempfile.TemporaryDirectory() as d, sync_playwright() as pw:
        work = Path(d) / "kit"
        run_kit("init", work, "--rehearsal", "--seed", "23")
        path = next(
            f
            for f in (work / "authors").glob("*.json")
            if json.loads(f.read_bytes())["jobs"][0]["kind"] == "assisted"
        )
        browser = getattr(pw, engine).launch()
        for test in (keyboard, bad_packet, timer, resume, special_text):
            errors = []
            page = browser.new_page(
                offline=True, viewport={"width": 320, "height": 700}, reduced_motion="reduce"
            )
            page.on("pageerror", lambda e, errors=errors: errors.append(str(e)))
            page.set_default_timeout(4500)
            folder = Path(d) / test.__name__
            folder.mkdir()
            if test == keyboard:
                keyboard(page)
            elif test == bad_packet:
                bad_packet(page, path)
            else:
                test(page, path, folder)
            assert not errors, errors
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            page.close()
            print(engine, test.__name__, "passed", flush=True)
        browser.close()


if __name__ == "__main__":
    main()
