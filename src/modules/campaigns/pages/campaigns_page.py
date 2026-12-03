"""Campaign list and create form page object."""

from __future__ import annotations

from playwright.sync_api import Locator, Page, expect

from src.core.base_page import BasePage


class CampaignsPage(BasePage):
    PATH = "/campaigns"

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    @property
    def heading(self) -> Locator:
        return self.page.get_by_role("heading", name="Campaigns", exact=True)

    @property
    def create_button(self) -> Locator:
        return self.page.get_by_role("button", name="Add Campaign", exact=True)

    @property
    def create_form(self) -> Locator:
        return self.page.get_by_role("dialog")

    @property
    def name_input(self) -> Locator:
        return self.create_form.get_by_placeholder(
            "e.g., Spring Launch Campaign",
            exact=True,
        )

    @property
    def offer_core_input(self) -> Locator:
        return self.create_form.get_by_placeholder(
            "No offer cores available",
            exact=True,
        )

    def open(self, landing_url: str) -> None:
        self.goto_workspace_path(self.PATH, landing_url)
        expect(self.heading).to_be_visible()

    def open_create_form(self) -> None:
        self.safe_click(self.create_button)
        expect(self.create_form).to_be_visible(timeout=15_000)
        # Check for submit button - could be "Create Campaign" or "Save"
        submit_btn = self.create_form.get_by_role("button", name="Create Campaign", exact=True)
        if submit_btn.count() == 0:
            submit_btn = self.create_form.get_by_role("button", name="Save", exact=True)
        expect(submit_btn).to_be_visible(timeout=5_000)

    def close_create_form(self) -> None:
        self.safe_click(
            self.create_form.get_by_role("button", name="Cancel", exact=True)
        )
        expect(self.create_form).to_be_hidden()
