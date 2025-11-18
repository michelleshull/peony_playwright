from playwright.sync_api import Page, Locator

class BasePage:
    def __init__(self, page: Page):
        self.page = page

    def by_testid(self, tid: str) -> Locator:
        return self.page.get_by_test_id(tid)
