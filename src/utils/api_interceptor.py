"""In-page network listeners that surface 4xx/5xx and DataForSEO-class timeouts."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Final

from playwright.sync_api import Page, Request, Response, TimeoutError as PlaywrightTimeoutError

CLIENT_AND_SERVER_ERROR_RANGE: Final[range] = range(400, 600)
SLOW_RESPONSE_MS: Final[int] = 50_000
DATAFORSEO_URL_MARKERS: Final[tuple[str, ...]] = (
    "dataforseo",
    "/keywords/",
    "/search-volume",
    "/branded-history",
)
IGNORED_TELEMETRY_HOSTS: Final[tuple[str, ...]] = (
    "clarity.ms",
    "/__l5e/trackevents",
)


@dataclass
class NetworkFailure:
    method: str
    url: str
    status: int | None
    reason: str

    def __str__(self) -> str:
        status = "n/a" if self.status is None else str(self.status)
        return f"{self.method} {self.url} [{status}] {self.reason}"


@dataclass
class NetworkGuard:
    page: Page
    captured: list[NetworkFailure] = field(default_factory=list)
    _request_started_at: dict[str, float] = field(default_factory=dict)

    def failures(self) -> list[NetworkFailure]:
        return list(self.captured)

    def _on_request(self, request: Request) -> None:
        self._request_started_at[request.url] = time.monotonic()

    def _on_response(self, response: Response) -> None:
        if any(marker in response.url for marker in IGNORED_TELEMETRY_HOSTS):
            return
        status = response.status
        if status in CLIENT_AND_SERVER_ERROR_RANGE:
            self.captured.append(
                NetworkFailure(
                    method=response.request.method,
                    url=response.url,
                    status=status,
                    reason="HTTP client/server error",
                )
            )
            return

        started = self._request_started_at.get(response.url)
        if started is None:
            return
        elapsed_ms = (time.monotonic() - started) * 1000
        if elapsed_ms >= SLOW_RESPONSE_MS and any(
            marker in response.url.lower() for marker in DATAFORSEO_URL_MARKERS
        ):
            self.captured.append(
                NetworkFailure(
                    method=response.request.method,
                    url=response.url,
                    status=status,
                    reason=f"Silent timeout class latency ({elapsed_ms:.0f}ms >= {SLOW_RESPONSE_MS}ms)",
                )
            )

    def _on_request_failed(self, request: Request) -> None:
        if any(marker in request.url for marker in IGNORED_TELEMETRY_HOSTS):
            return
        failure = request.failure or "request failed"
        # Browser aborts in-flight static assets or navigation-superseded GETs cleanly.
        if failure == "net::ERR_ABORTED" and request.resource_type in {
            "font",
            "image",
            "stylesheet",
            "script",
        }:
            return
        if failure == "net::ERR_ABORTED" and request.method in {"GET", "HEAD"}:
            return
        self.captured.append(
            NetworkFailure(
                method=request.method,
                url=request.url,
                status=None,
                reason=failure,
            )
        )


def attach_network_guard(page: Page) -> NetworkGuard:
    guard = NetworkGuard(page=page)
    page.on("request", guard._on_request)
    page.on("response", guard._on_response)
    page.on("requestfailed", guard._on_request_failed)
    return guard


def expect_ok_response(page: Page, url_substring: str, *, timeout: float = 30_000) -> Response:
    """Wait for a matching response and fail on 404/5xx (e.g. branded-history estimate)."""
    try:
        response = page.wait_for_event(
            "response",
            predicate=lambda r: url_substring in r.url,
            timeout=timeout,
        )
    except PlaywrightTimeoutError as exc:
        raise AssertionError(
            f"Timed out waiting for network call containing '{url_substring}'"
        ) from exc

    if response.status in CLIENT_AND_SERVER_ERROR_RANGE:
        raise AssertionError(
            f"Expected 2xx for {response.request.method} {response.url}, got HTTP {response.status}"
        )
    return response
