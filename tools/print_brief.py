"""Render the repository's own HTML brief from stdin. Requires Playwright and pypdf."""

import io
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright
from pypdf import PdfReader


def check(condition, message):
    if not condition:
        raise ValueError(message)


def render(source):
    with sync_playwright() as driver:
        browser = driver.chromium.launch()
        page = browser.new_page(offline=True, java_script_enabled=False)
        page.emulate_media(media="print")
        page.set_content(source)
        dimensions = page.locator("article>div").evaluate_all(
            "els => els.map(e=>[e.clientHeight-e.scrollHeight,e.clientWidth-e.scrollWidth])"
        )
        check(dimensions == [[0, 0]] * 4, f"content overflow in pixels {dimensions}")
        pdf = page.pdf(print_background=True, prefer_css_page_size=True, tagged=True, outline=True)
        browser.close()

    reader = PdfReader(io.BytesIO(pdf))
    check(len(reader.pages) == 4, "expected exactly four pages")
    check(reader.metadata.title.startswith("What did eight tests catch"), "missing document title")
    pointers = []
    for index, page in enumerate(reader.pages, 1):
        body = page.extract_text()
        check(
            "Verification Harness" in body and f"0{index} OF 04" in body, f"page {index} footer or title"
        )
        for entry in page.get("/Annots", []):
            url = entry.get_object().get("/A", {}).get("/URI")
            if url:
                check(
                    url.startswith("https://github.com/omerakben/verification-harness"), "unexpected link"
                )
                pointers.append(url)
    check(len(set(pointers)) >= 25, "missing PDF links")
    print(f"4 pages, {len(set(pointers))} distinct public links", file=sys.stderr)
    return pdf


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Specify a new PDF path.")
    data = render(sys.stdin.buffer.read().decode("utf-8"))
    with Path(sys.argv[1]).open("xb") as output:
        output.write(data)
