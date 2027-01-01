"""Test a locally built results page in an installed Playwright engine.

Run from the project root. No HTTP server, upstream workers or model calls.
"""

import hashlib
import json
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

LABELS = {
    "A": 14,
    "C": 11,
    "G": 11,
    "P": 11,
    "D": 18,
    "R": 14,
    "claude.edit": 16,
    "codex.edit": 14,
    "claude.draft": 17,
    "codex.draft": 17,
    "relation": 14,
    "c12": 15,
    "c16": 16,
    "c24": 17,
    "c32": 18,
    "full": 18,
}
POLICIES = ("A", "C", "G", "P", "D")


def check(condition, message):
    if not condition:
        raise ValueError(message)


def fits(page):
    check(
        page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth"),
        "document overflow",
    )
    if page.locator("#detail").is_visible():
        check(
            page.eval_on_selector("#detail", "el => el.scrollWidth <= el.clientWidth"), "dialog overflow"
        )


def session(browser, width, path):
    issues = []
    page = browser.new_page(
        viewport={"width": width, "height": 900}, offline=True, reduced_motion="reduce"
    )
    page.set_default_timeout(5000)
    page.on("pageerror", lambda e: issues.append(str(e)))
    page.on("request", lambda r: issues.append(r.url) if not r.url.startswith("file:") else None)
    page.goto(path.resolve().as_uri())
    locked = Path(__file__).resolve().parents[1] / "locks" / "evidence.json"
    expected_anchor = hashlib.sha256(locked.read_bytes()).hexdigest()
    check(page.locator("#anchor").inner_text() == expected_anchor, "wrong evidence digest")
    fits(page)
    check(page.locator(".tile").count() == 18, "project count")
    page.locator("#loss").focus()
    page.keyboard.press("Enter")
    check(page.locator("#detail").is_visible(), "dialog")
    check(page.locator("#detail button").evaluate("e => e === document.activeElement"), "dialog focus")
    check(page.locator("#name").inner_text() == "just-is-empty", "active case")
    check(
        page.locator("#suites table").count() == 2 and page.locator("#suites tr.hit").count() == 1,
        "one lost hit",
    )
    check(
        "reserved" in page.locator("#suites table").nth(1).locator("tbody tr").nth(7).inner_text(),
        "staff hold",
    )
    check(
        page.locator("#lost-pair code").nth(1).inner_text() == 'booked="AS", first="A", second="S"',
        "replacement",
    )
    check(page.locator("#sources a").count() == 5, "source links")
    check(
        all(
            link.get_attribute("href").startswith("https://github.com/")
            for link in page.locator("#sources a").all()
        ),
        "source URI",
    )
    fits(page)
    page.keyboard.press("Escape")
    check(page.evaluate("document.activeElement.id") == "loss", "focus return")
    check(not page.locator("#detail").is_visible(), "closed")
    page.locator("#only").check()
    check(page.locator(".tile").count() == 5, "discordances")
    page.locator("#left").select_option("R")
    page.locator("#right").select_option("A")
    check(
        page.locator(".tile").count() == 0 and "No differences" in page.locator("#tiles").inner_text(),
        "tie filter",
    )
    page.locator("#reset").click()
    for group, n, a, c in [("high", 9, 7, 6), ("strict", 10, 7, 6), ("all", 18, 14, 11)]:
        page.locator("#subset").select_option(group)
        status = page.locator("#status").inner_text()
        check(
            page.locator(".tile").count() == n and f"{a}/{n}" in status and f"{c}/{n}" in status,
            "group totals",
        )
    for key, total in LABELS.items():
        page.locator("#left").select_option(key)
        status = page.locator("#status").inner_text()
        check(re.findall(r"(\d+)/18\b", status) == [str(total), "11"], f"wrong total for {key}")
        fits(page)
    page.locator("#reset").click()
    page.locator("#bar-c12").click()
    check(
        page.locator("#right").input_value() == "c12" and "216" in page.locator("#caveat").inner_text(),
        "12 test comparison",
    )
    page.locator("#bar-full").click()
    check(page.evaluate("document.activeElement.id") == "right", "bar focus")
    check("499" in page.locator("#caveat").inner_text(), "full PICT")
    page.locator("#tile-t02").click()
    check(page.locator("#suites table").nth(1).locator("tbody tr").count() == 24, "PICT size")
    fits(page)
    page.locator("#detail button").click()
    page.locator("#reset").click()
    # Match all rendered A and C values to the embedded viewer data.
    # tests/test_publication.py separately checks the payload against the study.
    if width == 390:
        data = json.loads(page.locator("#data").text_content())
        for p in data["projects"]:
            page.locator("#tile-" + p["id"]).click()
            check(page.locator("#name").inner_text() == p["project"], "project identity")
            check(page.locator("#detail").evaluate("el=>el.scrollTop") < 5, "open at top")
            for j, key in enumerate(("A", "C")):
                expected = []
                for i in p["pairLists"][key]:
                    vector, old, new = p["points"][i]
                    named = ", ".join(
                        f"{field['name']}={json.dumps(field['values'][index], ensure_ascii=False)}"
                        for field, index in zip(p["fields"], vector, strict=True)
                    )
                    expected.append(
                        [named, json.dumps(old, ensure_ascii=False), json.dumps(new, ensure_ascii=False)]
                    )
                actual = (
                    page.locator("#suites table")
                    .nth(j)
                    .evaluate(
                        "table=>Array.from(table.tBodies[0].rows,r=>Array.from(r.querySelectorAll('code'),c=>c.textContent))"
                    )
                )
                check(actual == expected, f"display drift on {p['id']} {key}")
            fits(page)
            page.keyboard.press("Escape")
    for key in POLICIES:
        page.locator("#work").select_option(key)
        counts = page.locator("#tasks table").evaluate_all("ts=>ts.map(t=>t.tBodies[0].rows.length)")
        check(counts == [4, 2, 6], "incomplete workload tables")
        text = page.locator("#tasks").inner_text()
        check(not any(word in text for word in ["NaN", "undefined", "null"]), "missing workload cell")
        check(f"/{LABELS[key]}" in text and "/18" in text and "Untimed" in text, "denominators")
        fits(page)
        holders = page.locator("#tasks .scroller").all()
        check(len(holders) == 3, "missing table regions")
        for holder in holders:
            check(
                holder.evaluate(
                    """el=>{
                        const cells=Array.from(el.querySelectorAll("tr th:first-child"));
                        return cells.length > 0 && cells.every(cell =>
                          cell.clientWidth >= 120 && cell.scrollWidth <= cell.clientWidth);
                    }"""
                ),
                "collapsed row label",
            )
    page.locator("#work").focus()
    for scroller in page.locator("#tasks .scroller").all():
        page.keyboard.press("Alt+Tab" if browser.browser_type.name == "webkit" else "Tab")
        check(scroller.evaluate("e => e === document.activeElement"), "table focus")
        if not scroller.evaluate("e=>e.scrollWidth>e.clientWidth"):
            continue
        scroller.evaluate("e=>{e.scrollLeft=0}")
        check(scroller.evaluate("e=>e.scrollLeft===0"), "initial scroll position")
        page.keyboard.press("ArrowRight", delay=100)
        check(
            scroller.evaluate("""e => new Promise(resolve => {
            const test = n => {
                if (e.scrollLeft > 0 || n === 0) resolve(e.scrollLeft > 0)
                else requestAnimationFrame(() => test(n - 1))
            }
            test(60)
        })"""),
            "keyboard scrolling",
        )
    check(not issues, str(issues))
    page.close()


def main():
    engine = sys.argv[1] if len(sys.argv) > 1 else "chromium"
    check(engine in ("chromium", "firefox", "webkit"), "unknown engine")
    path = Path(sys.argv[2] if len(sys.argv) > 2 else "results.html")
    with sync_playwright() as pw:
        browser = getattr(pw, engine).launch()
        for width in (320, 390, 720, 1440):
            session(browser, width, path)
            print(engine, browser.version, width, "passed", flush=True)
        browser.close()


if __name__ == "__main__":
    main()
