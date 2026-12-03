"""Production E2E test suite for Brand Brief -> Business Profile."""

from __future__ import annotations

import re

import pytest
from playwright.sync_api import Page, expect

from src.core.conftest import AuthSession
from src.modules.brand_brief.pages.brand_brief_page import (
    BrandBriefPage,
    BusinessProfileSnapshot,
)
from src.utils.api_interceptor import NetworkGuard

pytestmark = [pytest.mark.brand_brief]


# ---------------------------------------------------------------------------
# Smoke & Read Hydration
# ---------------------------------------------------------------------------


@pytest.mark.smoke
@pytest.mark.critical
def test_business_profile_card_and_modal_hydration(
    brand_brief_page: BrandBriefPage,
) -> None:
    """Summary card renders Business Profile and modal hydrates matching values."""
    card = brand_brief_page.business_profile_card
    expect(card).to_be_visible()
    expect(
        card.get_by_role("heading", name="Business Profile", exact=True)
    ).to_be_visible()
    expect(card).to_contain_text(re.compile(r"Employee Count", re.I), timeout=15_000)
    card_text = brand_brief_page.read_business_profile_card_text()
    assert "Employee Count" in card_text or "EMPLOYEE COUNT" in card_text.upper()

    brand_brief_page.open_business_profile_modal()
    assert brand_brief_page.employee_count_input.input_value() in card_text
    notes_snippet = brand_brief_page.operational_notes_editor.inner_text().strip()[:40]
    if notes_snippet:
        assert notes_snippet in card_text
    brand_brief_page.cancel_business_profile()


# ---------------------------------------------------------------------------
# Functional Happy Path & Persistence
# ---------------------------------------------------------------------------


@pytest.mark.e2e
@pytest.mark.critical
@pytest.mark.mutating
def test_update_business_profile_fields_and_reload_persistence(
    brand_brief_page: BrandBriefPage,
    business_profile_backup: BusinessProfileSnapshot,
    auth_session: AuthSession,
) -> None:
    """Updating all Business Profile fields saves, displays, and persists across reload."""
    brand_brief_page.open_business_profile_modal()
    brand_brief_page.fill_business_profile_fields(
        annual_revenue="1 Million",
        employee_count="54",
        year_founded="2018",
        current_client_count="120",
        avg_contract_value="12 months",
        avg_customer_ltv="$10,000",
        operational_notes="Line 1 QA operational note.\nLine 2 key compliance rule.",
    )
    brand_brief_page.save_business_profile()

    card_text = brand_brief_page.read_business_profile_card_text()
    for expected in (
        "1 Million",
        "54",
        "2018",
        "120",
        "12 months",
        "$10,000",
        "Line 1 QA operational note.",
        "Line 2 key compliance rule.",
    ):
        assert expected in card_text

    brand_brief_page.open(auth_session.landing_url)
    reloaded_text = brand_brief_page.read_business_profile_card_text()
    for expected in ("1 Million", "54", "2018", "120", "12 months", "$10,000"):
        assert expected in reloaded_text


@pytest.mark.regression
@pytest.mark.mutating
def test_business_profile_all_optional_fields_save_when_cleared(
    brand_brief_page: BrandBriefPage,
    business_profile_backup: BusinessProfileSnapshot,
    auth_session: AuthSession,
) -> None:
    """Clearing optional Business Profile fields saves cleanly without errors."""
    brand_brief_page.open_business_profile_modal()
    brand_brief_page.fill_business_profile_fields(
        annual_revenue="",
        employee_count="",
        year_founded="",
        current_client_count="",
        avg_contract_value="",
        avg_customer_ltv="",
        operational_notes="",
    )
    brand_brief_page.save_business_profile()

    brand_brief_page.open(auth_session.landing_url)
    brand_brief_page.open_business_profile_modal()
    assert brand_brief_page.annual_revenue_input.input_value() == ""
    assert brand_brief_page.employee_count_input.input_value() == ""
    assert brand_brief_page.year_founded_input.input_value() == ""
    assert brand_brief_page.current_client_count_input.input_value() == ""
    brand_brief_page.cancel_business_profile()


# ---------------------------------------------------------------------------
# Negative & Validation Cases
# ---------------------------------------------------------------------------


def _assert_invalid_business_profile_blocked(
    brand_brief_page: BrandBriefPage,
    page: Page,
) -> None:
    """Assert Save does not dispatch a persisting PATCH or close the modal."""
    save_requests: list[str] = []
    page.on(
        "request",
        lambda req: save_requests.append(req.url)
        if ("/rest/v1/brands" in req.url and req.method == "PATCH")
        or ("/rest/v1/brand_business_profile" in req.url and req.method == "POST")
        else None,
    )
    brand_brief_page.dismiss_notifications()
    brand_brief_page.safe_click(brand_brief_page.save_button)
    try:
        brand_brief_page.page.wait_for_load_state("networkidle", timeout=5_000)
    except Exception:
        pass
    brand_brief_page.page.wait_for_timeout(1_500)
    expect(brand_brief_page.dialog).to_be_visible()
    assert save_requests == [], f"Unexpected persistence call for invalid input: {save_requests}"


@pytest.mark.regression
@pytest.mark.mutating
@pytest.mark.parametrize(
    "invalid_count",
    [
        pytest.param("-10", id="negative-10"),
        pytest.param("-88", id="negative-88"),
    ],
)
def test_employee_count_rejects_negative_values(
    brand_brief_page: BrandBriefPage,
    business_profile_backup: BusinessProfileSnapshot,
    page: Page,
    invalid_count: str,
) -> None:
    """Employee Count must reject negative integers (TC_BB_020 / BUG_04)."""
    brand_brief_page.open_business_profile_modal()
    brand_brief_page.fill_business_profile_fields(employee_count=invalid_count)
    _assert_invalid_business_profile_blocked(brand_brief_page, page)


@pytest.mark.regression
@pytest.mark.mutating
@pytest.mark.parametrize(
    "invalid_year",
    [
        pytest.param("-13", id="negative-year"),
        pytest.param("2035", id="future-year"),
    ],
)
def test_year_founded_rejects_negative_and_future_years(
    brand_brief_page: BrandBriefPage,
    business_profile_backup: BusinessProfileSnapshot,
    page: Page,
    invalid_year: str,
) -> None:
    """Year Founded must reject negative and future years (TC_BB_022 / BUG_03)."""
    brand_brief_page.open_business_profile_modal()
    brand_brief_page.fill_business_profile_fields(year_founded=invalid_year)
    _assert_invalid_business_profile_blocked(brand_brief_page, page)


@pytest.mark.regression
@pytest.mark.mutating
def test_current_client_count_rejects_negative(
    brand_brief_page: BrandBriefPage,
    business_profile_backup: BusinessProfileSnapshot,
    page: Page,
) -> None:
    """Current Client Count must reject negative integers (BUG_01)."""
    brand_brief_page.open_business_profile_modal()
    brand_brief_page.fill_business_profile_fields(current_client_count="-7")
    _assert_invalid_business_profile_blocked(brand_brief_page, page)


@pytest.mark.regression
@pytest.mark.mutating
@pytest.mark.parametrize(
    ("field_name", "kwargs"),
    [
        pytest.param("Annual Revenue", {"annual_revenue": "-50000"}, id="neg-revenue"),
        pytest.param(
            "Average Contract Value",
            {"avg_contract_value": "-1500"},
            id="neg-contract-value",
        ),
        pytest.param(
            "Average Customer LTV",
            {"avg_customer_ltv": "-10000"},
            id="neg-ltv",
        ),
    ],
)
def test_financial_metrics_reject_negative_values(
    brand_brief_page: BrandBriefPage,
    business_profile_backup: BusinessProfileSnapshot,
    page: Page,
    field_name: str,
    kwargs: dict[str, str],
) -> None:
    """Financial metric fields must reject negative monetary inputs (TC_015 / TC_135)."""
    brand_brief_page.open_business_profile_modal()
    brand_brief_page.fill_business_profile_fields(**kwargs)
    _assert_invalid_business_profile_blocked(brand_brief_page, page)


@pytest.mark.regression
def test_cancel_and_escape_discard_business_profile_changes(
    brand_brief_page: BrandBriefPage,
    page: Page,
) -> None:
    """Cancel button and Escape key discard unsaved Business Profile edits."""
    original_card = brand_brief_page.read_business_profile_card_text()

    brand_brief_page.open_business_profile_modal()
    orig_emp = brand_brief_page.employee_count_input.input_value()
    brand_brief_page.fill_business_profile_fields(
        annual_revenue="UNSAVED REVENUE",
        employee_count="99999",
        operational_notes="Unsaved draft note",
    )
    brand_brief_page.cancel_business_profile()
    assert brand_brief_page.read_business_profile_card_text() == original_card

    brand_brief_page.open_business_profile_modal()
    assert brand_brief_page.employee_count_input.input_value() == orig_emp
    brand_brief_page.fill_business_profile_fields(annual_revenue="ESCAPE REVENUE")
    page.keyboard.press("Escape")
    expect(brand_brief_page.dialog).to_be_hidden(timeout=10_000)
    assert brand_brief_page.read_business_profile_card_text() == original_card


# ---------------------------------------------------------------------------
# Boundary, Edge Cases & Security
# ---------------------------------------------------------------------------


@pytest.mark.edge_case
@pytest.mark.mutating
def test_employee_count_zero_and_historical_year_boundaries(
    brand_brief_page: BrandBriefPage,
    business_profile_backup: BusinessProfileSnapshot,
) -> None:
    """Boundary values Employee Count=0 and Year Founded=1799 handle cleanly without crash."""
    brand_brief_page.open_business_profile_modal()
    brand_brief_page.fill_business_profile_fields(
        employee_count="0",
        year_founded="1799",
    )
    brand_brief_page.save_business_profile()
    card_text = brand_brief_page.read_business_profile_card_text()
    assert "1799" in card_text


@pytest.mark.edge_case
@pytest.mark.mutating
def test_operational_notes_multiline_markdown_and_long_text(
    brand_brief_page: BrandBriefPage,
    business_profile_backup: BusinessProfileSnapshot,
    auth_session: AuthSession,
) -> None:
    """Operational Notes preserves Markdown bullets, blank lines, and 5000-char text."""
    long_block = "A" * 5_000
    brand_brief_page.open_business_profile_modal()
    editor = brand_brief_page.operational_notes_editor
    editor.scroll_into_view_if_needed()
    editor.click()
    brand_brief_page.page.keyboard.press("Control+a")
    brand_brief_page.page.keyboard.press("Backspace")

    brand_brief_page.click_operational_notes_toolbar("Bullet List")
    brand_brief_page.page.keyboard.type("First bullet item")
    brand_brief_page.page.keyboard.press("Enter")
    brand_brief_page.page.keyboard.type("Second bullet item")
    brand_brief_page.page.keyboard.press("Enter")
    brand_brief_page.page.keyboard.press("Enter")
    brand_brief_page.page.keyboard.insert_text(long_block)

    brand_brief_page.save_business_profile()

    brand_brief_page.open(auth_session.landing_url)
    card_text = brand_brief_page.read_business_profile_card_text()
    assert "First bullet item" in card_text
    assert "Second bullet item" in card_text
    assert "A" * 100 in card_text


@pytest.mark.xfail(
    reason="BUG_42: Markdown Format checkbox does not persist unchecked",
    strict=True,
)
@pytest.mark.edge_case
@pytest.mark.mutating
def test_operational_notes_markdown_checkbox_toggle(
    brand_brief_page: BrandBriefPage,
    business_profile_backup: BusinessProfileSnapshot,
) -> None:
    """Unchecking Markdown Format updates editor state and persists across reopen."""
    brand_brief_page.open_business_profile_modal()
    checkbox = brand_brief_page.bp_markdown_checkbox
    assert checkbox.is_checked() is True
    checkbox.click()
    assert checkbox.is_checked() is False
    brand_brief_page.save_business_profile()

    brand_brief_page.open_business_profile_modal()
    persisted_state = brand_brief_page.bp_markdown_checkbox.is_checked()
    brand_brief_page.cancel_business_profile()
    assert persisted_state is False


@pytest.mark.edge_case
@pytest.mark.mutating
def test_business_profile_currency_and_unicode_inputs(
    brand_brief_page: BrandBriefPage,
    business_profile_backup: BusinessProfileSnapshot,
    auth_session: AuthSession,
) -> None:
    """Currency symbols and Unicode text in Business Profile persist accurately."""
    brand_brief_page.open_business_profile_modal()
    brand_brief_page.fill_business_profile_fields(
        annual_revenue="€2.5M / yr — 日本",
        avg_contract_value="₹50,00,000",
        avg_customer_ltv="10000$",
        operational_notes="Café ops • Zürich 8001 🎯",
    )
    brand_brief_page.save_business_profile()

    brand_brief_page.open(auth_session.landing_url)
    card_text = brand_brief_page.read_business_profile_card_text()
    for expected in ("€2.5M / yr — 日本", "₹50,00,000", "10000$", "Café ops • Zürich 8001 🎯"):
        assert expected in card_text


@pytest.mark.security
@pytest.mark.mutating
def test_business_profile_xss_and_sqli_sanitized(
    brand_brief_page: BrandBriefPage,
    business_profile_backup: BusinessProfileSnapshot,
    auth_session: AuthSession,
    page: Page,
) -> None:
    """XSS and SQLi strings in Business Profile render safely without script execution."""
    dialogs_triggered: list[str] = []
    page.on("dialog", lambda d: (dialogs_triggered.append(d.message), d.dismiss()))

    xss_rev = "<script>window.__bpXss=true</script>$5M"
    sqli_acv = "10000'; DROP TABLE brand_business_profile; --"
    xss_notes = "<img src=x onerror=\"window.__bpImg=true\"> Safe notes"

    brand_brief_page.open_business_profile_modal()
    brand_brief_page.fill_business_profile_fields(
        annual_revenue=xss_rev,
        avg_contract_value=sqli_acv,
        operational_notes=xss_notes,
    )
    brand_brief_page.save_business_profile()

    brand_brief_page.open(auth_session.landing_url)
    assert page.evaluate("() => Boolean(window.__bpXss || window.__bpImg)") is False
    assert dialogs_triggered == []
    card_text = brand_brief_page.read_business_profile_card_text()
    assert xss_rev in card_text
    assert sqli_acv in card_text


# ---------------------------------------------------------------------------
# Non-Functional: Accessibility, Keyboard & Locked Controls
# ---------------------------------------------------------------------------


@pytest.mark.regression
def test_employee_count_rejects_decimal_input(
    brand_brief_page: BrandBriefPage,
    network_guard: NetworkGuard,
) -> None:
    """Employee Count rejects decimal values like 12.5 and keeps modal open."""
    brand_brief_page.open_business_profile_modal()
    brand_brief_page.fill_business_profile_fields(employee_count="12.5")
    brand_brief_page.dismiss_notifications()
    brand_brief_page.safe_click(brand_brief_page.save_button)
    expect(
        brand_brief_page.page.get_by_role("alert").filter(has_text="Error")
    ).to_be_visible(timeout=10_000)
    expect(brand_brief_page.dialog).to_be_visible()
    # Expected 400 rejection from Postgres integer type check.
    network_guard.captured.clear()
    brand_brief_page.cancel_business_profile()


@pytest.mark.accessibility
def test_business_profile_accessibility_and_locked_keywords_control(
    brand_brief_page: BrandBriefPage,
    page: Page,
) -> None:
    """Modal exposes accessible controls, Tab order, and Manage button stays locked."""
    expect(brand_brief_page.manage_branded_keywords_button).to_be_disabled()

    brand_brief_page.open_business_profile_modal()
    expect(brand_brief_page.dialog).to_have_attribute("role", "dialog")
    expect(brand_brief_page.use_brand_markets_switch).to_be_visible()

    brand_brief_page.annual_revenue_input.focus()
    expect(brand_brief_page.annual_revenue_input).to_be_focused()
    page.keyboard.press("Tab")
    expect(brand_brief_page.employee_count_input).to_be_focused()
    page.keyboard.press("Tab")
    expect(brand_brief_page.year_founded_input).to_be_focused()
    page.keyboard.press("Tab")
    expect(brand_brief_page.current_client_count_input).to_be_focused()

    page.keyboard.press("Escape")
    expect(brand_brief_page.dialog).to_be_hidden(timeout=10_000)
