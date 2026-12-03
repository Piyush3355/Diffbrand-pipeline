"""Social media presence audit surface."""

from __future__ import annotations

from playwright.sync_api import Locator, Page, expect

from src.core.base_page import BasePage


class SocialMediaPresencePage(BasePage):
    PATH = "/audit/social"

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    @property
    def refresh_button(self) -> Locator:
        return self.page.get_by_test_id("social-presence-refresh")

    @property
    def network_grid(self) -> Locator:
        return self.page.get_by_test_id("social-presence-grid")

    def open(self) -> None:
        self.goto(self.PATH)
        self.wait_for_visible(self.network_grid)

    def refresh(self) -> None:
        self.click_and_expect_response(
            self.refresh_button,
            lambda response: "/social" in response.url,
        )
        expect(self.network_grid).to_be_visible()
        self.assert_ui_healthy()
