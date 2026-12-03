"""Brand Core workspace page object."""

from __future__ import annotations

from playwright.sync_api import Locator, Page, expect

from src.core.base_page import BasePage


class BrandCorePage(BasePage):
    PATH = "/brand-core"

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    @property
    def heading(self) -> Locator:
        return self.page.get_by_role("heading", name="Brand Core", exact=True)

    def open(self, landing_url: str) -> None:
        self.goto_workspace_path(self.PATH, landing_url)
        expect(self.heading).to_be_visible()