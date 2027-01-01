"""Exercise the same /zero/ path the Pages artifact will serve."""

import shutil
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from playwright.sync_api import expect, sync_playwright


def smoke():
    handler = partial(SimpleHTTPRequestHandler, directory="_site")
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, sync_playwright() as p:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        root = f"http://127.0.0.1:{server.server_port}/zero/"
        chrome = shutil.which("google-chrome") or shutil.which("chromium")
        browser = p.chromium.launch(executable_path=chrome)
        try:
            page = browser.new_page()
            errors = []
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.route("**/*", lambda route: route.continue_()
                       if route.request.url.startswith(root) else route.abort())
            page.goto(root)
            expect(page.locator("#status")).to_contain_text("Offline library ready", timeout=30000)
            page.context.set_offline(True)
            response = page.reload()
            assert response and response.from_service_worker
            page.locator("#prompt").fill("Tell me about the letter")
            page.locator("#send").click()
            expect(page.locator("article").last).to_contain_text("I wrote to Maud")
            page.reload()
            expect(page.get_by_text("Tell me about the letter", exact=True)).to_be_visible()
            page.goto(root + "classic.html")
            expect(page.locator("#statusText")).to_contain_text("awake", timeout=30000)
            assert not errors, errors
        finally:
            browser.close()
            server.shutdown()


if __name__ == "__main__":
    smoke()
