"""Page object for manually managed Press records."""

from __future__ import annotations

from playwright.sync_api import Locator, Page, expect

from src.core.base_page import BasePage


class PressPage(BasePage):
    PATH = "/press"

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    @property
    def heading(self) -> Locator:
        return self.page.get_by_role("heading", name="Press", exact=True)

    @property
    def create_button(self) -> Locator:
        return self.page.get_by_role("button", name="Add", exact=True)

    @property
    def create_dialog(self) -> Locator:
        return self.page.get_by_role("dialog")

    def open(self, landing_url: str) -> None:
        self.goto_workspace_path(self.PATH, landing_url)
        expect(self.heading).to_be_visible()

    def open_create_dialog(self) -> Locator:
        self.safe_click(self.create_button)
        expect(self.create_dialog).to_be_visible()
        expect(
            self.create_dialog.get_by_role(
                "heading",
                name="Add New Press",
                exact=False,
            )
        ).to_be_visible()
        return self.create_dialog

    def item_row(self, name: str) -> Locator:
        return self.page.get_by_role("row").filter(has_text=name)

    def add_item(self, name: str, details: str) -> None:
        dialog = self.open_create_dialog()
        dialog.get_by_placeholder("Enter press item name", exact=True).fill(name)
        dialog.locator("#details").fill(details)

        with self.page.expect_response(
            lambda response: (
                "/rest/v1/brand_press" in response.url
                and response.request.method == "POST"
            )
        ) as response_info:
            dialog.get_by_role("button", name="Add Press", exact=True).click()

        response = response_info.value
        self.assert_response_ok(response)
        expect(self.item_row(name)).to_be_visible()
        self.assert_ui_healthy()

    def delete_item(self, name: str) -> None:
        row = self.item_row(name)
        if row.count() == 0:
            return

        self.safe_click(row.get_by_role("button"))
        self.safe_click(self.page.get_by_role("menuitem", name="Delete", exact=True))
        confirmation = self.page.get_by_role("alertdialog")
        expect(confirmation).to_be_visible()

        with self.page.expect_response(
            lambda response: (
                "supabase.co/rest/v1/" in response.url
                and response.request.method in {"DELETE", "PATCH", "POST"}
            )
        ) as response_info:
            confirmation.get_by_role("button", name="Confirm", exact=True).click()

        self.assert_response_ok(response_info.value)
        expect(row).to_have_count(0)
        self.assert_ui_healthy()
