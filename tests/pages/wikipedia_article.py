from __future__ import annotations
from playwright.sync_api import Page

class Toc:
    def __init__(self, page: Page):
        self._el = page.locator("#toc")
    def is_visible(self) -> bool:
        return self._el.first.is_visible()

class WikipediaArticlePage:
    def __init__(self, page: Page, url: str):
        self.page = page
        self.url = url
        self.title = page.locator("#firstHeading")
        self.content = page.locator("#mw-content-text")
        self.toc = Toc(page)

    def open(self):
        resp = self.page.goto(self.url, wait_until="domcontentloaded", timeout=60000)
        assert resp and resp.ok, "Failed to load article"
        self.page.wait_for_load_state("networkidle")
        return self

    def main_links(self) -> list[str]:
        return self.page.eval_on_selector_all(
            "#mw-content-text a[href]",
            "as => as.map(a => a.getAttribute('href'))"
        )
