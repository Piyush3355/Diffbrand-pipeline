"""Brand Core identity: core values editor (duplication guard)."""

from __future__ import annotations

from playwright.sync_api import Locator, Page, expect

from src.core.base_page import BasePage


class IdentityPage(BasePage):
    PATH = "/brand-core/identity"

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    @property
    def add_value_button(self) -> Locator:
        return self.page.get_by_test_id("core-value-add")

    @property
    def value_rows(self) -> Locator:
        return self.page.get_by_test_id("core-value-row")

    def open(self) -> None:
        self.goto(self.PATH)
        self.wait_for_visible(self.add_value_button)

    def add_value(self, label: str) -> None:
        self.safe_click(self.add_value_button)
        last_input = self.value_rows.last.get_by_role("textbox")
        self.safe_fill(last_input, label)

    def labels(self) -> list[str]:
        return [text.strip() for text in self.value_rows.all_inner_texts()]

    def assert_no_duplicate_labels(self) -> None:
        labels = self.labels()
        duplicates = {item for item in labels if labels.count(item) > 1 and item}
        assert not duplicates, f"Duplicate core values rendered: {sorted(duplicates)}"
        expect(self.value_rows).to_have_count(len(set(labels)))
        self.assert_ui_healthy()
