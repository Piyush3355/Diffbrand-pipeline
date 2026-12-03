"""Network resilience utilities for handling flaky test environments."""

from __future__ import annotations

import logging
import time
from collections.abc import Callable
from typing import TypeVar, ParamSpec

from playwright.sync_api import Page, Locator, TimeoutError as PlaywrightTimeoutError

logger = logging.getLogger(__name__)

P = ParamSpec("P")
T = TypeVar("T")

CONNECTION_ISSUE_TEXT = "We're having trouble connecting"
RETRY_BUTTON_TEXT = "Retry"
DISMISS_BUTTON_TEXT = "Dismiss"


def dismiss_connection_banner(page: Page) -> bool:
    """
    Dismiss the connection issue banner if present.

    Returns True if the banner was found and dismissed, False otherwise.
    """
    try:
        # Look for the connection issue alert
        alert = page.get_by_role("alert", name=lambda n: CONNECTION_ISSUE_TEXT in n if n else False)
        if alert.count() > 0:
            # Try to click Retry first
            retry_btn = alert.get_by_role("button", name=RETRY_BUTTON_TEXT, exact=True)
            if retry_btn.count() > 0:
                retry_btn.click(timeout=5_000)
                logger.info("Clicked Retry on connection issue banner")
                time.sleep(2)  # Wait for retry to complete
                return True

            # If no Retry, try Dismiss
            dismiss_btn = alert.get_by_role("button", name=DISMISS_BUTTON_TEXT, exact=True)
            if dismiss_btn.count() > 0:
                dismiss_btn.click(timeout=5_000)
                logger.info("Clicked Dismiss on connection issue banner")
                return True
    except Exception as e:
        logger.debug(f"Error dismissing connection banner: {e}")
    return False


def wait_for_connection_stable(page: Page, *, timeout: float = 30_000) -> bool:
    """
    Wait for the connection issue banner to disappear.

    Returns True if connection is stable, False if timeout.
    """
    start_time = time.monotonic()
    while (time.monotonic() - start_time) * 1000 < timeout:
        try:
            alert = page.get_by_role("alert", name=lambda n: CONNECTION_ISSUE_TEXT in n if n else False)
            if alert.count() == 0:
                return True
        except Exception:
            return True
        time.sleep(1)
    return False


def with_network_resilience(
    func: Callable[P, T],
    *,
    max_retries: int = 3,
    retry_delay: float = 2.0,
    dismiss_banner: bool = True,
) -> Callable[P, T]:
    """
    Decorator that retries a function on network-related failures.

    Handles:
    - Playwright TimeoutError
    - Connection issue banners ("We're having trouble connecting")
    - General network errors
    """

    def wrapper(*args: P.args, **kwargs: P.kwargs) -> T:
        last_exception = None

        for attempt in range(max_retries):
            try:
                result = func(*args, **kwargs)

                # If dismiss_banner is True, check for connection issues after successful call
                if dismiss_banner and args:
                    # Try to find a Page object in args
                    for arg in args:
                        if isinstance(arg, Page):
                            wait_for_connection_stable(arg, timeout=10_000)
                            break

                return result

            except PlaywrightTimeoutError as e:
                last_exception = e
                logger.warning(f"Timeout on attempt {attempt + 1}/{max_retries}: {e}")

            except AssertionError as e:
                # Check if it's a connection issue
                if CONNECTION_ISSUE_TEXT in str(e):
                    last_exception = e
                    logger.warning(f"Connection issue on attempt {attempt + 1}/{max_retries}: {e}")
                else:
                    raise

            except Exception as e:
                last_exception = e
                logger.warning(f"Error on attempt {attempt + 1}/{max_retries}: {e}")

            # Try to dismiss connection banner before retry
            if dismiss_banner and args:
                for arg in args:
                    if isinstance(arg, Page):
                        dismiss_connection_banner(arg)
                        break

            if attempt < max_retries - 1:
                time.sleep(retry_delay)

        raise last_exception

    return wrapper


@with_network_resilience
def safe_goto(page: Page, path: str, *, wait_until: str = "domcontentloaded") -> None:
    """Navigate to a path with network resilience."""
    page.goto(path, wait_until=wait_until)


@with_network_resilience
def safe_click(locator: Locator, *, timeout: float = 10_000) -> None:
    """Click a locator with network resilience."""
    locator.click(timeout=timeout)


@with_network_resilience
def safe_fill(locator: Locator, value: str, *, timeout: float = 10_000) -> None:
    """Fill a locator with network resilience."""
    locator.fill(value, timeout=timeout)


@with_network_resilience
def safe_expect_visible(locator: Locator, *, timeout: float = 10_000) -> Locator:
    """Expect a locator to be visible with network resilience."""
    from playwright.sync_api import expect
    expect(locator).to_be_visible(timeout=timeout)
    return locator