"""Session-scoped Playwright fixtures: storage_state auth and failure-only artifacts."""

from __future__ import annotations

import fcntl
import re
import time
from collections.abc import Generator
from dataclasses import dataclass
from pathlib import Path

import pytest
from playwright.sync_api import (
    Browser,
    BrowserContext,
    Page,
    Playwright,
    expect,
    sync_playwright,
)

from pages.login_page import LoginPage
from src.core.config import Settings, load_settings
from src.utils.api_interceptor import NetworkGuard, attach_network_guard
from src.utils.bug_report import build_html_report, record_bug_entry

pytest_plugins: list[str] = []


@dataclass(frozen=True, slots=True)
class AuthSession:
    """Details from the one authenticated login performed per pytest session."""

    storage_state_path: Path
    landing_url: str


def _safe_artifact_name(node_name: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", node_name).strip("_")


def _should_record_video(request: pytest.FixtureRequest, settings: Settings) -> bool:
    if settings.record_video_mode == "on_failure":
        return True
    if settings.record_video_mode == "critical_on_failure":
        return request.node.get_closest_marker("critical") is not None
    return False


def _test_failed(node: pytest.Item) -> bool:
    return any(
        getattr(node, attr, None) is not None and getattr(node, attr).failed
        for attr in ("rep_setup", "rep_call", "rep_teardown")
    )


@pytest.fixture(scope="session")
def settings() -> Settings:
    return load_settings()


@pytest.fixture
def allow_workspace_mutations(settings: Settings) -> None:
    """Keep persistence/AI-generation scenarios opt-in for the shared workspace."""
    if not settings.allow_mutations:
        pytest.skip(
            "Set E2E_ALLOW_MUTATIONS=true to run tests that generate or save "
            "workspace data."
        )


@pytest.fixture(scope="session")
def playwright_instance() -> Generator[Playwright, None, None]:
    with sync_playwright() as playwright:
        yield playwright


@pytest.fixture(scope="session")
def browser(
    playwright_instance: Playwright,
    settings: Settings,
) -> Generator[Browser, None, None]:
    browser = playwright_instance.chromium.launch(
        headless=not settings.headed,
        slow_mo=settings.slow_mo_ms,
    )
    yield browser
    browser.close()


@pytest.fixture(scope="session")
def auth_session(browser: Browser, settings: Settings) -> AuthSession:
    """Log in once (locked for xdist workers) and cache storage_state briefly."""
    auth_dir = settings.storage_state_path.parent
    auth_dir.mkdir(parents=True, exist_ok=True)
    landing_url_path = auth_dir / "landing_url.txt"
    lock_path = auth_dir / "auth.lock"

    with lock_path.open("w", encoding="utf-8") as lock_file:
        fcntl.flock(lock_file, fcntl.LOCK_EX)
        try:
            now = time.time()
            if (
                settings.storage_state_path.is_file()
                and landing_url_path.is_file()
                and settings.storage_state_path.stat().st_size > 0
                and (now - settings.storage_state_path.stat().st_mtime) < 600
            ):
                cached_url = landing_url_path.read_text(encoding="utf-8").strip()
                try:
                    cache_matches_target = (
                        settings.workspace_url(cached_url, "brand-brief")
                        == cached_url.rstrip("/")
                    )
                except ValueError:
                    cache_matches_target = False
                if cache_matches_target:
                    return AuthSession(
                        storage_state_path=settings.storage_state_path,
                        landing_url=cached_url,
                    )

            context = browser.new_context(base_url=settings.base_url)
            page = context.new_page()
            page.set_default_timeout(settings.default_timeout_ms)
            page.set_default_navigation_timeout(settings.navigation_timeout_ms)
            try:
                login = LoginPage(page)
                login.open(settings.login_url)
                login.submit(
                    settings.auth_email,
                    settings.auth_password,
                    timeout=settings.navigation_timeout_ms,
                )
                target_url = settings.workspace_url(page.url, "brand-brief")
                if page.url.rstrip("/") != target_url:
                    page.goto(target_url)
                    page.wait_for_load_state("networkidle")
                    if page.get_by_text("Access Denied", exact=True).is_visible():
                        raise AssertionError(
                            "Automation account cannot access DIFFBRAND_WORKSPACE; "
                            "grant brand membership or configure an authorized test account"
                        )
                    expect(
                        page.get_by_role("heading", name="Brand Brief", exact=True)
                    ).to_be_visible(timeout=settings.navigation_timeout_ms)
                    if page.url.rstrip("/") != target_url:
                        raise AssertionError(
                            "Configured workspace was not accessible; refusing to test another brand"
                        )
                tmp_state = auth_dir / "storage_state.tmp.json"
                context.storage_state(path=str(tmp_state))
                tmp_state.replace(settings.storage_state_path)
                landing_url_path.write_text(page.url, encoding="utf-8")
                return AuthSession(
                    storage_state_path=settings.storage_state_path,
                    landing_url=page.url,
                )
            finally:
                context.close()
        finally:
            fcntl.flock(lock_file, fcntl.LOCK_UN)


@pytest.fixture(scope="session")
def storage_state(auth_session: AuthSession) -> Path:
    """Expose the session's saved browser state to every test context."""
    return auth_session.storage_state_path


@pytest.fixture
def context(
    request: pytest.FixtureRequest,
    browser: Browser,
    settings: Settings,
    storage_state: Path,
) -> Generator[BrowserContext, None, None]:
    context_kwargs: dict[str, object] = {
        "base_url": settings.base_url,
        "storage_state": str(storage_state),
        "viewport": {"width": 1440, "height": 900},
    }
    if _should_record_video(request, settings):
        settings.videos_dir.mkdir(parents=True, exist_ok=True)
        context_kwargs["record_video_dir"] = str(settings.videos_dir)
        context_kwargs["record_video_size"] = {"width": 1440, "height": 900}

    context = browser.new_context(**context_kwargs)  # type: ignore[arg-type]
    context.set_default_timeout(settings.default_timeout_ms)
    context.set_default_navigation_timeout(settings.navigation_timeout_ms)
    if settings.trace_on_failure:
        context.tracing.start(screenshots=True, snapshots=True, sources=True)
    try:
        yield context
    finally:
        context.close()


@pytest.fixture
def page(
    request: pytest.FixtureRequest,
    context: BrowserContext,
    settings: Settings,
) -> Generator[Page, None, None]:
    page = context.new_page()
    video = page.video
    yield page
    failed = _test_failed(request.node)
    safe_name = _safe_artifact_name(request.node.name)

    if failed:
        screenshot_path = settings.screenshots_dir / f"{safe_name}.png"
        if not screenshot_path.exists():
            screenshot_path.parent.mkdir(parents=True, exist_ok=True)
            try:
                page.screenshot(path=str(screenshot_path), full_page=True)
            except Exception:
                pass

    if settings.trace_on_failure:
        if failed:
            settings.traces_dir.mkdir(parents=True, exist_ok=True)
            context.tracing.stop(path=str(settings.traces_dir / f"{safe_name}.zip"))
        else:
            context.tracing.stop()

    if video is not None:
        try:
            page.close()
        except Exception:
            pass
        try:
            raw_video = Path(video.path())
            if raw_video.is_file():
                if failed:
                    target_video = settings.videos_dir / f"{safe_name}.webm"
                    raw_video.replace(target_video)
                else:
                    raw_video.unlink(missing_ok=True)
        except Exception:
            pass


@pytest.fixture
def network_guard(page: Page) -> Generator[NetworkGuard, None, None]:
    guard = attach_network_guard(page)
    yield guard
    failures = guard.failures()
    if failures:
        details = "\n".join(f"- {item}" for item in failures)
        pytest.fail(f"Silent network failures detected:\n{details}")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(
    item: pytest.Item,
    call: pytest.CallInfo[None],
) -> Generator[None, None, None]:
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)
    # Capture red-circled failure screenshot & bug report entry before fixture teardown.
    is_xfail = bool(getattr(report, "wasxfail", False)) and report.skipped
    if report.when == "call" and (report.failed or is_xfail):
        page_obj = getattr(item, "funcargs", {}).get("page")
        settings_obj = getattr(item, "funcargs", {}).get("settings")
        if isinstance(page_obj, Page) and isinstance(settings_obj, Settings):
            screenshot_path = (
                settings_obj.screenshots_dir
                / f"{_safe_artifact_name(item.name)}.png"
            )
            status = "XFAIL" if is_xfail else "FAILED"
            err_text = str(getattr(report, "wasxfail", "")) if is_xfail else report.longreprtext
            record_bug_entry(
                reports_dir=settings_obj.artifacts_dir / "reports",
                screenshot_path=screenshot_path,
                item=item,
                page=page_obj,
                status=status,
                error_summary=err_text,
            )


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    """Build consolidated HTML bug report after all tests/workers complete."""
    if hasattr(session.config, "workerinput"):
        return
    try:
        settings_obj = load_settings()
    except Exception:
        return
    build_html_report(settings_obj.artifacts_dir / "reports")
