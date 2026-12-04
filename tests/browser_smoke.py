"""Exercise the published search and a saved result at the project subpath."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import shutil
import tempfile
import threading
from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SLUG = ROOT.name


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    screenshots = ROOT / "browser-checks"
    screenshots.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as api:
        shutil.copytree(ROOT / "dist", Path(tmp) / SLUG)
        server = ThreadingHTTPServer(
            ("127.0.0.1", 0), partial(QuietHandler, directory=tmp)
        )
        threading.Thread(target=server.serve_forever, daemon=True).start()
        browser = api.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
        try:
            for width in (1280, 390, 320):
                page = browser.new_page(viewport={"width": width, "height": 844})
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                base = f"http://127.0.0.1:{server.server_port}/{SLUG}/"
                page.goto(base)
                page.screenshot(path=str(screenshots / f"{width}.png"))
                expect(page.locator("#status")).to_contain_text("31 of 31")
                expect(page.locator("#ratio")).to_contain_text("twice as wide")
                page.locator('[data-a="montagnais"][data-b="whitecourt"]').click()
                expect(page.locator("#width-b")).to_have_text("36 m")
                expect(page.locator("#tiny")).to_be_visible()
                expect(page.locator("#ratio")).to_contain_text("1,250")
                page.select_option("#unit", "0.1")
                expect(page.locator("#lengths")).to_contain_text("0.36")
                page.locator("#permalink").click()
                assert "/compare/#a=montagnais&b=whitecourt&km=0.1" in page.url
                expect(page.locator("#row-b")).to_have_text("Table 1, row 8")
                expect(page.locator("#unit")).to_have_value("0.1")
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                page.locator("#jump-rank").click()
                page.locator('[data-against="manicouagan"]').click()
                expect(page.locator("#tiny")).to_be_hidden()
                expect(page.locator("#shape-a")).to_have_attribute("transform", "scale(0.45)")
                page.select_option("#first", "steen-river")
                page.select_option("#second", "tunnunik-prince-albert")
                expect(page.locator("#ratio")).to_contain_text("same listed diameter")
                page.locator("#profile-a").click()
                assert page.url.endswith("/results/steen-river/")
                page.goto(base)
                page.select_option("#place", label="Halifax")
                expect(page.locator("#matches tr").first).to_contain_text("Montagnais")
                page.fill("#q", "xxzero")
                page.get_by_role("button", name="Find structures").click()
                expect(page.locator("#status")).to_contain_text("No matching")
                page.locator("#reset-search").click()
                page.goto(base + "results/montagnais/")
                expect(page.get_by_role("heading", level=1)).to_contain_text(
                    "Montagnais"
                )
                expect(page.locator("main")).to_contain_text("51.1 ± 1.6")
                assert page.evaluate(
                    "document.documentElement.scrollWidth <= window.innerWidth"
                )
                assert not errors, errors
                page.close()
        finally:
            browser.close()
            server.shutdown()


if __name__ == "__main__":
    main()
