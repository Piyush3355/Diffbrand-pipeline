"""Persona chat workspace: streaming replies and mid-conversation persona switches."""

from __future__ import annotations

from playwright.sync_api import Locator, Page, expect

from src.core.base_page import BasePage


class PersonaChatPage(BasePage):
    PATH = "/personas/chat"

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    @property
    def persona_dropdown(self) -> Locator:
        return self.page.get_by_test_id("persona-selector")

    @property
    def composer(self) -> Locator:
        return self.page.get_by_test_id("persona-chat-composer")

    @property
    def send_button(self) -> Locator:
        return self.page.get_by_test_id("persona-chat-send")

    @property
    def streaming_indicator(self) -> Locator:
        return self.page.get_by_test_id("persona-chat-streaming")

    @property
    def message_list(self) -> Locator:
        return self.page.get_by_test_id("persona-chat-messages")

    @property
    def active_persona_badge(self) -> Locator:
        return self.page.get_by_test_id("active-persona-badge")

    def open(self) -> None:
        self.goto(self.PATH)
        self.wait_for_visible(self.composer)

    def select_persona(self, persona_name: str) -> None:
        self.safe_click(self.persona_dropdown)
        option = self.page.get_by_role("option", name=persona_name)
        self.safe_click(option)
        expect(self.active_persona_badge).to_contain_text(persona_name)
        self.assert_ui_healthy()

    def start_stream(self, prompt: str) -> None:
        self.safe_fill(self.composer, prompt)
        self.safe_click(self.send_button)
        expect(self.streaming_indicator).to_be_visible()
        self.assert_ui_healthy()

    def switch_persona_mid_stream(self, persona_name: str) -> None:
        expect(self.streaming_indicator).to_be_visible()
        self.select_persona(persona_name)

    def assert_no_role_crash(self) -> None:
        self.assert_ui_healthy()
        expect(self.message_list).to_be_visible()
        expect(self.composer).to_be_enabled()
