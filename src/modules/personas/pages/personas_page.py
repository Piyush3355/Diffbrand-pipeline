"""Personas list and questionnaire modal page object."""

from __future__ import annotations

from playwright.sync_api import Locator, Page, expect

from src.core.base_page import BasePage


class PersonasPage(BasePage):
    PATH = "/personas"
    TARGET_QUESTION = "This is the top-level description person you are targeting."

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    @property
    def heading(self) -> Locator:
        return self.page.get_by_role("heading", name="Personas", exact=True)

    @property
    def create_button(self) -> Locator:
        return self.page.get_by_role("button", name="Create", exact=True)

    @property
    def questionnaire(self) -> Locator:
        return self.page.get_by_role("dialog")

    @property
    def target_input(self) -> Locator:
        return self.questionnaire.get_by_role(
            "textbox",
            name=self.TARGET_QUESTION,
            exact=True,
        )

    @property
    def save_and_next_button(self) -> Locator:
        return self.questionnaire.get_by_role(
            "button",
            name="Save and Next",
            exact=True,
        )

    def open(self, landing_url: str) -> None:
        self.goto_workspace_path(self.PATH, landing_url)
        expect(self.heading).to_be_visible()

    def open_questionnaire(self) -> None:
        self.safe_click(self.create_button)
        expect(self.questionnaire).to_be_visible()
        expect(
            self.questionnaire.get_by_role(
                "heading",
                name="Persona Builder",
                exact=True,
            )
        ).to_be_visible()
