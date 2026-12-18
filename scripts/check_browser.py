"""Optional browser smoke test. Requires Chrome, Playwright and a built docs folder."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright

DOCS = Path(__file__).resolve().parents[1] / "docs"


def check(page, url):
    page.goto(url, wait_until="domcontentloaded")
    page.evaluate("sdBest(250)")
    page.evaluate("sdBest(500, 'NORMAL')")
    page.reload(wait_until="domcontentloaded")
    assert page.evaluate("sdBest(-1)") == "250"
    assert page.evaluate("sdBest(-1, 'NORMAL')") == "500"
    assert page.evaluate("sdBest(-1, 'HARD')") == "0"
    page.locator("#sd-normal").tap()
    page.wait_for_selector("#sd-load", state="hidden")
    page.wait_for_function("document.querySelector('#sd-normal').ariaPressed === 'true'")
    page.keyboard.press("ArrowRight")
    page.wait_for_function("document.querySelector('#sd-hard').ariaPressed === 'true'")
    def wait_state(state):
        page.wait_for_function("s => document.querySelector('#sd-tools').dataset.state === s", arg=state)
    page.locator("#sd-guide").tap()
    wait_state("HELP")
    page.locator("#sd-next").tap()
    page.locator("#sd-back").tap()
    wait_state("MENU")
    page.locator("#sd-options").tap()
    wait_state("SETTINGS")
    page.locator("#sd-lang").tap()
    page.wait_for_function("document.documentElement.lang === 'en'")
    page.locator("#sd-back").tap()
    wait_state("MENU")
    page.locator("#sd-easy").tap()
    page.locator("#sd-play").tap()
    page.wait_for_function("document.querySelector('#sd-play').textContent === 'Pause'")
    assert page.locator("#sd-easy").is_hidden()
    page.locator("#sd-auto").tap()
    page.locator("#sd-full").tap()
    page.wait_for_function("!!document.fullscreenElement")
    page.locator("#sd-full").tap()
    page.wait_for_function("!document.fullscreenElement")
    page.locator("#sd-play").tap()
    page.wait_for_function("document.querySelector('#sd-play').textContent === 'Resume'")
    page.locator("#sd-options").tap()
    wait_state("SETTINGS")
    page.locator("#sd-back").tap()
    wait_state("PAUSED")
    page.locator("#sd-play").tap()
    wait_state("PLAYING")
    for width, height in [(320, 568), (390, 844), (568, 320), (844, 390), (1280, 720)]:
        page.set_viewport_size({"width": width, "height": height})
        canvas = page.locator("#canvas").bounding_box()
        assert abs(canvas["width"] / canvas["height"] - 1.5) < .01
        for selector in ("#sd-pad", "#sd-fire", "#sd-tools"):
            box = page.locator(selector).bounding_box()
            assert (box["x"] + box["width"] <= canvas["x"] or
                    canvas["x"] + canvas["width"] <= box["x"] or
                    box["y"] + box["height"] <= canvas["y"] or
                    canvas["y"] + canvas["height"] <= box["y"]), (width, selector)


    page.reload(wait_until="domcontentloaded")
    page.touchscreen.tap(40, 100)
    wait_state("MENU")
    assert page.locator("html").get_attribute("lang") == "en"


if __name__ == "__main__":
    handler = partial(SimpleHTTPRequestHandler, directory=str(DOCS))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(channel="chrome")
        try:
            check(browser.new_page(viewport={"width": 844, "height": 390},
                                   has_touch=True, is_mobile=True),
                  f"http://127.0.0.1:{server.server_port}")
        finally:
            browser.close()
            server.shutdown()
