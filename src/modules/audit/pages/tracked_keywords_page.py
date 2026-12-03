"""Tracked keywords: historical search-volume import modal and estimate API."""

from __future__ import annotations

from playwright.sync_api import Locator, Page, Response, expect

from src.core.base_page import BasePage

ESTIMATE_PATH = "/keywords/branded-history/estimate"


class TrackedKeywordsPage(BasePage):
    PATH = "/audit/keywords"

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    @property
    def import_button(self) -> Locator:
        return self.page.get_by_role("button", name="Import historical search volume")

    @property
    def import_modal(self) -> Locator:
        return self.page.get_by_test_id("keyword-import-modal")

    @property
    def confirm_import_button(self) -> Locator:
        return self.import_modal.get_by_role("button", name="Estimate")

    def open(self) -> None:
        self.goto(self.PATH)
        self.wait_for_visible(self.import_button)

    def open_import_modal(self) -> None:
        self.safe_click(self.import_button)
        expect(self.import_modal).to_be_visible()
        self.assert_ui_healthy()

    def submit_estimate(self) -> Response:
        with self.page.expect_response(
            lambda response: ESTIMATE_PATH in response.url
            and response.request.method == "POST",
            timeout=30_000,
        ) as pending:
            self.safe_click(self.confirm_import_button)
        response = pending.value
        self.assert_ui_healthy()
        return response
