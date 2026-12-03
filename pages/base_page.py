"""Shared Playwright page actions and React crash assertions."""

from __future__ import annotations

from collections.abc import Callable
from typing import Final, Pattern

from playwright.sync_api import Locator, Page, Response, expect

from src.utils.network_resilience import (
    CONNECTION_ISSUE_TEXT,
    dismiss_connection_banner,
    wait_for_connection_stable,
)

ResponsePredicate = str | Pattern[str] | Callable[[Response], bool]

REACT_ERROR_BOUNDARY_TEXT: Final[str] = "Something went wrong"
REACT_ROLE_CRASH_TEXT: Final[str] = (
    "Cannot read properties of undefined (reading 'role')"
)
HTTP_FAILURE_STATUSES: Final[frozenset[int]] = frozenset(range(400, 600))


class BasePage:
    """Encapsulates Playwright interactions with crash and network guards."""

    def __init__(self, page: Page) -> None:
        self.page = page

    def goto(self, path: str, *, wait_until: str = "domcontentloaded") -> None:
        self.page.goto(path, wait_until=wait_until)
        wait_for_connection_stable(self.page, timeout=15_000)
        self.assert_ui_healthy()

    def goto_workspace_path(
        self,
        path: str,
        landing_url: str,
        *,
        wait_until: str = "domcontentloaded",
    ) -> None:
        """Navigate within the workspace established by the authenticated session."""
        from src.core.config import load_settings

        self.goto(
            load_settings().workspace_url(landing_url, path),
            wait_until=wait_until,
        )

    def locator(self, selector: str) -> Locator:
        return self.page.locator(selector)

    def get_by_role(
        self,
        role: str,
        *,
        name: str | Pattern[str] | None = None,
    ) -> Locator:
        return self.page.get_by_role(role, name=name)

    def get_by_test_id(self, test_id: str) -> Locator:
        return self.page.get_by_test_id(test_id)

    def safe_click(self, target: Locator | str, *, timeout: float = 10_000) -> None:
        locator = self._as_locator(target)
        expect(locator).to_be_visible(timeout=timeout)
        expect(locator).to_be_enabled(timeout=timeout)
        locator.click(timeout=timeout)
        wait_for_connection_stable(self.page, timeout=10_000)
        self.assert_ui_healthy()

    def safe_fill(
        self,
        target: Locator | str,
        value: str,
        *,
        timeout: float = 10_000,
    ) -> None:
        locator = self._as_locator(target)
        expect(locator).to_be_visible(timeout=timeout)
        locator.fill(value, timeout=timeout)
        wait_for_connection_stable(self.page, timeout=5_000)
        self.assert_ui_healthy()

    def wait_for_visible(
        self,
        target: Locator | str,
        *,
        timeout: float = 10_000,
    ) -> Locator:
        locator = self._as_locator(target)
        expect(locator).to_be_visible(timeout=timeout)
        return locator

    def click_and_expect_response(
        self,
        target: Locator | str,
        url_glob: ResponsePredicate,
        *,
        click_timeout: float = 10_000,
        response_timeout: float = 30_000,
    ) -> Response:
        with self.page.expect_response(
            url_glob,
            timeout=response_timeout,
        ) as response_info:
            self.safe_click(target, timeout=click_timeout)
        response = response_info.value
        self.assert_response_ok(response)
        self.assert_ui_healthy()
        return response

    def assert_ui_healthy(self) -> None:
        """Fail if a React error boundary or known crash string is visible."""
        # Dismiss connection banner if present
        dismiss_connection_banner(self.page)
        body_text = self.page.locator("body").inner_text(timeout=5_000)
        if REACT_ERROR_BOUNDARY_TEXT in body_text or REACT_ROLE_CRASH_TEXT in body_text:
            raise AssertionError(
                "React UI crashed: error boundary or undefined 'role' "
                "exception is visible"
            )
        crash_markers = self.page.locator(
            "[data-testid='error-boundary'], [class*='ErrorBoundary'], "
            "[role='alert']:has-text('Something went wrong')"
        )
        if crash_markers.count() > 0:
            raise AssertionError("React error boundary marker is present in the DOM")

    @staticmethod
    def assert_response_ok(response: Response) -> None:
        if response.status in HTTP_FAILURE_STATUSES:
            raise AssertionError(
                f"Background request failed: {response.request.method} "
                f"{response.url} -> HTTP {response.status}"
            )

    def _as_locator(self, target: Locator | str) -> Locator:
        return target if isinstance(target, Locator) else self.page.locator(target)
