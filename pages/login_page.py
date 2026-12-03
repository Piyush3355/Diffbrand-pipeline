"""Page object for the observed DiffBrand sign-in screen."""

from __future__ import annotations

import re

from playwright.sync_api import Page, Response, expect

from pages.base_page import BasePage


class LoginPage(BasePage):
    """Signs in through the app's labeled email and password fields."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.email_input = page.get_by_role("textbox", name="Email", exact=True)
        self.password_input = page.get_by_role("textbox", name="Password", exact=True)
        self.sign_in_button = page.get_by_role("button", name="Sign In", exact=True)

    def open(self, login_url: str) -> None:
        self.goto(login_url)
        expect(
            self.page.get_by_role("heading", name="Sign In", exact=True)
        ).to_be_visible()

    def submit(self, email: str, password: str, timeout: int = 30_000) -> Response:
        self.safe_fill(self.email_input, email)
        self.safe_fill(self.password_input, password)

        with self.page.expect_response(
            lambda response: (
                "auth/v1/token" in response.url
                and response.request.method == "POST"
            ),
            timeout=timeout,
        ) as response_info:
            self.safe_click(self.sign_in_button)

        response = response_info.value
        self.assert_response_ok(response)
        self.page.wait_for_url(
            re.compile(r"/[^/]+/brand-brief(?:\?.*)?$"),
            timeout=timeout,
        )
        expect(
            self.page.get_by_role("heading", name="Brand Brief", exact=True)
        ).to_be_visible(timeout=timeout)
        self.assert_ui_healthy()
        return response
