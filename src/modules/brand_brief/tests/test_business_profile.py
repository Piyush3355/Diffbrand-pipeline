"""Production E2E test suite for Brand Brief -> Business Profile."""

from __future__ import annotations

from datetime import date

import pytest
from playwright.sync_api import Page, expect

from src.core.conftest import AuthSession
from src.modules.brand_brief.pages.brand_brief_page import (
    BrandBriefPage,
    BusinessProfileSnapshot,
)

pytestmark = [pytest.mark.brand_brief]


class MarkdownPreferenceNotPersisted(AssertionError):
    """Only the specific BUG_42 outcome is eligible for expected failure."""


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
    card_text = brand_brief_page.read_business_profile_card_text()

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
        annual_revenue="1000000",
        employee_count="54",
        year_founded="2018",
        current_client_count="120",
        avg_contract_value="12000",
        avg_customer_ltv="$10,000",
        operational_notes="Line 1 QA operational note.\nLine 2 key compliance rule.",
    )
    brand_brief_page.save_business_profile()

    card_text = brand_brief_page.read_business_profile_card_text()
    for expected in (
        "1000000",
        "54",
        "2018",
        "120",
        "12000",
        "$10,000",
        "Line 1 QA operational note.",
        "Line 2 key compliance rule.",
    ):
        assert expected in card_text

    brand_brief_page.open(auth_session.landing_url)
    reloaded_text = brand_brief_page.read_business_profile_card_text()
    for expected in ("1000000", "54", "2018", "120", "12000", "$10,000"):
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
        annual_revenue="250000", employee_count="12", year_founded="2000",
        current_client_count="3", avg_contract_value="5000",
        avg_customer_ltv="15000", operational_notes="QA fields to clear",
    )
    brand_brief_page.save_business_profile()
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
    assert brand_brief_page.avg_contract_value_input.input_value() == ""
    assert brand_brief_page.avg_customer_ltv_input.input_value() == ""
    assert brand_brief_page.operational_notes_editor.inner_text().strip() == ""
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
    expect(brand_brief_page.save_button).to_be_disabled()
    expect(brand_brief_page.dialog.locator("[class*=Input-error]").first).to_be_visible()
    page.wait_for_load_state("networkidle")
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
    expect(brand_brief_page.dialog).to_contain_text("Employee Count cannot be negative.")


@pytest.mark.regression
@pytest.mark.mutating
@pytest.mark.parametrize(
    "invalid_year",
    [
        pytest.param("-13", id="negative-year"),
        pytest.param("1799", id="below-minimum-year"),
        pytest.param(str(date.today().year + 1), id="future-year"),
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
    expected_error = (
        "Year Founded cannot be negative." if int(invalid_year) < 0
        else "Year Founded must be between 1800"
    )
    expect(brand_brief_page.dialog).to_contain_text(expected_error)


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
    expect(brand_brief_page.dialog).to_contain_text("Current Client Count cannot be negative.")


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
def test_employee_count_zero_and_minimum_year_persist(
    brand_brief_page: BrandBriefPage,
    business_profile_backup: BusinessProfileSnapshot,
) -> None:
    """TC_132 / UI BUG_03: zero employees and the valid lower year boundary persist."""
    brand_brief_page.open_business_profile_modal()
    brand_brief_page.fill_business_profile_fields(
        employee_count="0",
        year_founded="1800",
    )
    brand_brief_page.save_business_profile()
    card_text = brand_brief_page.read_business_profile_card_text()
    assert "1800" in card_text
    brand_brief_page.page.reload()
    brand_brief_page.page.wait_for_load_state("networkidle")
    brand_brief_page.open_business_profile_modal()
    expect(brand_brief_page.employee_count_input).to_have_value("0")
    expect(brand_brief_page.year_founded_input).to_have_value("1800")
    brand_brief_page.cancel_business_profile()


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
    reason="UI BUGS BUG_42: Markdown Format checkbox does not persist unchecked",
    strict=True,
    raises=MarkdownPreferenceNotPersisted,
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
    if persisted_state:
        raise MarkdownPreferenceNotPersisted("Markdown Format reopened checked after saving unchecked")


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
        annual_revenue="$2,500,000",
        avg_contract_value="$50,000",
        avg_customer_ltv="10000.25",
        operational_notes="Café ops • Zürich 8001 🎯 日本",
    )
    brand_brief_page.save_business_profile()

    brand_brief_page.open(auth_session.landing_url)
    card_text = brand_brief_page.read_business_profile_card_text()
    for expected in ("$2,500,000", "$50,000", "10000.25", "Café ops • Zürich 8001 🎯 日本"):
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

    xss_notes = "<img src=x onerror=\"window.__bpImg=true\"> Safe notes"
    sqli_notes = "'; DROP TABLE brand_business_profile; --"

    brand_brief_page.open_business_profile_modal()
    brand_brief_page.fill_business_profile_fields(
        operational_notes=xss_notes + "\n" + sqli_notes,
    )
    brand_brief_page.save_business_profile()

    brand_brief_page.open(auth_session.landing_url)
    assert page.evaluate("() => Boolean(window.__bpXss || window.__bpImg)") is False
    assert dialogs_triggered == []
    card_text = brand_brief_page.read_business_profile_card_text()
    assert xss_notes in card_text
    assert sqli_notes in card_text
    assert brand_brief_page.business_profile_card.locator("img[onerror],script").count() == 0


# ---------------------------------------------------------------------------
# Non-Functional: Accessibility, Keyboard & Locked Controls
# ---------------------------------------------------------------------------


@pytest.mark.regression
@pytest.mark.mutating
def test_employee_count_rejects_decimal_input(
    brand_brief_page: BrandBriefPage,
    business_profile_backup: BusinessProfileSnapshot,
    page: Page,
) -> None:
    """Employee Count rejects decimal values like 12.5 and keeps modal open."""
    brand_brief_page.open_business_profile_modal()
    brand_brief_page.fill_business_profile_fields(employee_count="12.5")
    _assert_invalid_business_profile_blocked(brand_brief_page, page)
    expect(brand_brief_page.dialog).to_contain_text("Employee Count must be a whole number.")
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


@pytest.mark.regression
@pytest.mark.security
@pytest.mark.mutating
@pytest.mark.parametrize("field,value", [
    ("annual_revenue", "1 Million"),
    ("avg_contract_value", "12 months"),
    ("annual_revenue", "<script>window.__bpXss=true</script>"),
    ("avg_contract_value", "10000 OR 1=1 --"),
])
def test_business_profile_rejects_nonnumeric_financial_input(
    brand_brief_page, business_profile_backup, page, field, value,
):
    """TC_BB_018/023 and TC_131: invalid numeric text is blocked before persistence."""
    brand_brief_page.open_business_profile_modal()
    brand_brief_page.fill_business_profile_fields(**{field: value})
    _assert_invalid_business_profile_blocked(brand_brief_page, page)
    expect(brand_brief_page.dialog).to_contain_text("must be a number")
    assert page.evaluate("() => Boolean(window.__bpXss)") is False
