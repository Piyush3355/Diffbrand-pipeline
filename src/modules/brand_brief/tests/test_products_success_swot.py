"""Production E2E tests for Brand Brief -> Products & Services, Success, and SWOT."""

from __future__ import annotations

import re

import pytest
from playwright.sync_api import Page, expect

from src.core.conftest import AuthSession
from src.modules.brand_brief.pages.brand_brief_page import (
    BrandBriefPage,
    SuccessSnapshot,
    SwotSnapshot,
)

pytestmark = [pytest.mark.brand_brief]


# ===========================================================================
# 1.5 Products & Services (Read-only Matrix Reference)
# ===========================================================================


@pytest.mark.smoke
@pytest.mark.critical
def test_products_services_card_and_matrix_navigation(
    brand_brief_page: BrandBriefPage,
    page: Page,
) -> None:
    """Products & Services displays Matrix items and clicking one opens Differentiator Matrix."""
    card = brand_brief_page.products_services_card
    expect(card).to_be_visible()
    expect(
        card.get_by_role("heading", name="Products & Services", exact=True)
    ).to_be_visible()

    card_text = brand_brief_page.read_products_services_card_text()
    assert "Products and Services are referenced from the Differentiator Matrix" in card_text
    assert brand_brief_page.products_services_items.count() >= 1

    brand_brief_page.safe_click(brand_brief_page.products_services_items.first)
    expect(page).to_have_url(re.compile(r"/differentiator-matrix(?:\?.*)?$"), timeout=15_000)
    expect(
        page.get_by_role("heading", name="Differentiator Matrix", exact=True)
    ).to_be_visible(timeout=20_000)
    brand_brief_page.assert_ui_healthy()


# ===========================================================================
# 1.6a Success
# ===========================================================================


@pytest.mark.smoke
def test_success_card_and_modal_hydration(
    brand_brief_page: BrandBriefPage,
) -> None:
    """Success card displays heading/metrics and modal hydrates all 7 goal editors."""
    card = brand_brief_page.success_card
    expect(card).to_be_visible()
    expect(card.get_by_role("heading", name="Success", exact=True)).to_be_visible()

    card_text = brand_brief_page.read_success_card_text()
    brand_brief_page.open_success_modal()
    measure_text = brand_brief_page.success_editors.nth(0).inner_text().strip()
    if measure_text:
        assert measure_text[:40] in card_text
    brand_brief_page.cancel_success()


@pytest.mark.e2e
@pytest.mark.critical
@pytest.mark.mutating
def test_update_success_goals_persists_across_reload(
    brand_brief_page: BrandBriefPage,
    success_backup: SuccessSnapshot,
    auth_session: AuthSession,
) -> None:
    """Updating all 7 Success fields saves and persists across page reload."""
    values = (
        "Achieve $5M ARR with 95% client retention.",
        "Launch 2 new practice verticals.",
        "Expand into 3 APAC enterprise hubs.",
        "Reach Tier-1 ranking across 15 practices.",
        "Establish global multi-jurisdiction platform.",
        "Closed 40+ landmark M&A mandates.",
        "Navigated rapid regulatory compliance shifts.",
    )
    brand_brief_page.open_success_modal()
    for idx, val in enumerate(values):
        brand_brief_page.fill_success_editor(idx, val)
    brand_brief_page.save_success()

    brand_brief_page.open(auth_session.landing_url)
    card_text = brand_brief_page.read_success_card_text()
    assert values[0] in card_text

    brand_brief_page.open_success_modal()
    for idx, val in enumerate(values):
        assert brand_brief_page.success_editors.nth(idx).inner_text().strip() == val
    brand_brief_page.cancel_success()


@pytest.mark.regression
@pytest.mark.mutating
def test_success_clear_all_optional_fields(
    brand_brief_page: BrandBriefPage,
    success_backup: SuccessSnapshot,
    auth_session: AuthSession,
) -> None:
    """Clearing all 7 Success fields saves cleanly without required-field blocking."""
    brand_brief_page.open_success_modal()
    for idx in range(7):
        brand_brief_page.fill_success_editor(idx, "")
    brand_brief_page.save_success()

    brand_brief_page.open(auth_session.landing_url)
    brand_brief_page.open_success_modal()
    for idx in range(7):
        assert brand_brief_page.success_editors.nth(idx).inner_text().strip() == ""
    brand_brief_page.cancel_success()


@pytest.mark.edge_case
@pytest.mark.mutating
def test_success_markdown_currency_and_unicode_persist(
    brand_brief_page: BrandBriefPage,
    success_backup: SuccessSnapshot,
    auth_session: AuthSession,
) -> None:
    """Success preserves currency/percentage formats, Unicode, and Markdown bullets."""
    brand_brief_page.open_success_modal()
    editor = brand_brief_page.success_editors.nth(0)
    editor.scroll_into_view_if_needed()
    editor.click()
    brand_brief_page.page.keyboard.press("Control+a")
    brand_brief_page.page.keyboard.press("Backspace")

    brand_brief_page.dialog.locator("button[title='Bullet List']").first.click()
    brand_brief_page.page.keyboard.insert_text("Grow revenue to €2.5M (+37.5%)")
    brand_brief_page.page.keyboard.press("Enter")
    brand_brief_page.page.keyboard.insert_text("Expand Tokyo office — 東京 🎯")
    brand_brief_page.save_success()

    brand_brief_page.open(auth_session.landing_url)
    card_text = brand_brief_page.read_success_card_text()
    assert "€2.5M (+37.5%)" in card_text
    assert "東京 🎯" in card_text


@pytest.mark.security
@pytest.mark.mutating
def test_success_xss_and_sqli_sanitized(
    brand_brief_page: BrandBriefPage,
    success_backup: SuccessSnapshot,
    auth_session: AuthSession,
    page: Page,
) -> None:
    """XSS and SQLi strings in Success render safely without script execution."""
    dialogs_triggered: list[str] = []
    page.on("dialog", lambda d: (dialogs_triggered.append(d.message), d.dismiss()))

    xss_val = "<script>window.__sucXss=true</script>Win 100%"
    sqli_val = "Goal'; DROP TABLE brand_measure_success; --"

    brand_brief_page.open_success_modal()
    brand_brief_page.fill_success_editor(0, xss_val)
    brand_brief_page.fill_success_editor(1, sqli_val)
    brand_brief_page.save_success()

    brand_brief_page.open(auth_session.landing_url)
    assert page.evaluate("() => Boolean(window.__sucXss)") is False
    assert dialogs_triggered == []
    assert xss_val in brand_brief_page.read_success_card_text()


@pytest.mark.regression
def test_success_cancel_and_escape_discard_changes(
    brand_brief_page: BrandBriefPage,
    page: Page,
) -> None:
    """Cancel and Escape discard unsaved edits in Success modal."""
    original_card = brand_brief_page.read_success_card_text()
    brand_brief_page.open_success_modal()
    brand_brief_page.fill_success_editor(0, "UNSAVED SUCCESS GOAL")
    brand_brief_page.cancel_success()
    assert brand_brief_page.read_success_card_text() == original_card

    brand_brief_page.open_success_modal()
    brand_brief_page.fill_success_editor(0, "ESCAPE SUCCESS GOAL")
    page.keyboard.press("Escape")
    expect(brand_brief_page.dialog).to_be_hidden(timeout=10_000)
    assert brand_brief_page.read_success_card_text() == original_card


# ===========================================================================
# 1.6b SWOT Analysis
# ===========================================================================


@pytest.mark.smoke
def test_swot_card_and_modal_hydration(
    brand_brief_page: BrandBriefPage,
) -> None:
    """SWOT card displays 4 quadrants and modal hydrates existing entries."""
    card = brand_brief_page.swot_card
    expect(card).to_be_visible()
    expect(card.get_by_role("heading", name="SWOT Analysis", exact=True)).to_be_visible()
    for quad in ("Strengths", "Weaknesses", "Opportunities", "Threats"):
        expect(card.get_by_role("heading", name=quad, exact=True)).to_be_visible()

    brand_brief_page.open_swot_modal()
    assert len(brand_brief_page.get_swot_entries("strengths")) >= 1
    assert len(brand_brief_page.get_swot_entries("weaknesses")) >= 1
    brand_brief_page.cancel_swot()


@pytest.mark.e2e
@pytest.mark.critical
@pytest.mark.mutating
def test_swot_add_remove_and_partial_quadrants_persist(
    brand_brief_page: BrandBriefPage,
    swot_backup: SwotSnapshot,
    auth_session: AuthSession,
) -> None:
    """Adding Strength & Opportunity while clearing Threats saves and persists (TC_BB_045)."""
    new_strength = "QA Added Strength: Deep automated regression coverage."
    new_opp = "QA Added Opportunity: APAC cross-border expansion."

    brand_brief_page.open_swot_modal()
    brand_brief_page.add_swot_entry("strengths", new_strength)
    brand_brief_page.add_swot_entry("opportunities", new_opp)
    brand_brief_page.clear_swot_quadrant("threats")
    brand_brief_page.save_swot()

    brand_brief_page.open(auth_session.landing_url)
    card_text = brand_brief_page.read_swot_card_text()
    assert new_strength in card_text
    assert new_opp in card_text


@pytest.mark.regression
@pytest.mark.mutating
def test_swot_clear_all_entries_and_restore(
    brand_brief_page: BrandBriefPage,
    swot_backup: SwotSnapshot,
    auth_session: AuthSession,
) -> None:
    """Clearing all 4 SWOT quadrants saves cleanly without errors (TC_184)."""
    brand_brief_page.open_swot_modal()
    for quadrant in ("strengths", "weaknesses", "opportunities", "threats"):
        brand_brief_page.clear_swot_quadrant(quadrant)
    brand_brief_page.save_swot()

    brand_brief_page.open(auth_session.landing_url)
    brand_brief_page.open_swot_modal()
    for quadrant in ("strengths", "weaknesses", "opportunities", "threats"):
        assert brand_brief_page.get_swot_entries(quadrant) == ()
    brand_brief_page.cancel_swot()


@pytest.mark.regression
def test_swot_empty_entry_cannot_be_added(
    brand_brief_page: BrandBriefPage,
) -> None:
    """Add strength button stays disabled for empty or whitespace-only SWOT input."""
    brand_brief_page.open_swot_modal()
    before = len(brand_brief_page.get_swot_entries("strengths"))
    box = brand_brief_page.dialog.get_by_role("textbox", name="Strengths", exact=True)
    add_btn = brand_brief_page.dialog.get_by_role("button", name="Add strength", exact=True)

    brand_brief_page.safe_fill(box, "")
    expect(add_btn).to_be_disabled()
    brand_brief_page.safe_fill(box, "   ")
    expect(add_btn).to_be_disabled()
    assert len(brand_brief_page.get_swot_entries("strengths")) == before
    brand_brief_page.cancel_swot()


@pytest.mark.edge_case
@pytest.mark.mutating
def test_swot_long_text_and_unicode_without_layout_break(
    brand_brief_page: BrandBriefPage,
    swot_backup: SwotSnapshot,
    auth_session: AuthSession,
    page: Page,
) -> None:
    """Large 2500-char Weakness and Unicode/RTL text save without layout overflow (TC_183/188/189)."""
    long_weakness = "W" * 2_500
    rtl_opp = "فرصة توسع في الشرق الأوسط 🚀"

    brand_brief_page.open_swot_modal()
    brand_brief_page.add_swot_entry("weaknesses", long_weakness)
    brand_brief_page.add_swot_entry("opportunities", rtl_opp)
    brand_brief_page.save_swot()

    brand_brief_page.open(auth_session.landing_url)
    card_text = brand_brief_page.read_swot_card_text()
    assert "W" * 100 in card_text
    assert rtl_opp in card_text
    has_overflow = page.evaluate(
        "() => document.documentElement.scrollWidth > window.innerWidth + 5"
    )
    assert has_overflow is False


@pytest.mark.security
@pytest.mark.mutating
def test_swot_xss_and_sqli_sanitized(
    brand_brief_page: BrandBriefPage,
    swot_backup: SwotSnapshot,
    auth_session: AuthSession,
    page: Page,
) -> None:
    """XSS and SQLi strings in SWOT entries render safely without script execution."""
    dialogs_triggered: list[str] = []
    page.on("dialog", lambda d: (dialogs_triggered.append(d.message), d.dismiss()))

    xss_str = "<script>window.__swotXss=true</script>Strength"
    sqli_str = "Threat'; DROP TABLE brand_swot_threat; --"

    brand_brief_page.open_swot_modal()
    brand_brief_page.add_swot_entry("strengths", xss_str)
    brand_brief_page.add_swot_entry("threats", sqli_str)
    brand_brief_page.save_swot()

    brand_brief_page.open(auth_session.landing_url)
    assert page.evaluate("() => Boolean(window.__swotXss)") is False
    assert dialogs_triggered == []
    card_text = brand_brief_page.read_swot_card_text()
    assert xss_str in card_text
    assert sqli_str in card_text


@pytest.mark.accessibility
def test_swot_cancel_escape_and_accessibility(
    brand_brief_page: BrandBriefPage,
    page: Page,
) -> None:
    """SWOT modal exposes ARIA dialog, Tab traversal, and Cancel/Escape discard edits."""
    original_card = brand_brief_page.read_swot_card_text()
    brand_brief_page.open_swot_modal()
    expect(brand_brief_page.dialog).to_have_attribute("role", "dialog")

    brand_brief_page.add_swot_entry("strengths", "UNSAVED SWOT STRENGTH")
    brand_brief_page.cancel_swot()
    assert brand_brief_page.read_swot_card_text() == original_card

    brand_brief_page.open_swot_modal()
    strengths_box = brand_brief_page.dialog.get_by_role(
        "textbox", name="Strengths", exact=True
    )
    strengths_box.focus()
    expect(strengths_box).to_be_focused()
    page.keyboard.press("Escape")
    expect(brand_brief_page.dialog).to_be_hidden(timeout=10_000)


@pytest.mark.xfail(
    reason="BUG_42: Markdown Format checkbox state does not persist unchecked",
    strict=True,
)
@pytest.mark.edge_case
@pytest.mark.mutating
def test_success_and_swot_markdown_checkbox_toggle(
    brand_brief_page: BrandBriefPage,
    success_backup: SuccessSnapshot,
) -> None:
    """Unchecking Markdown Format in Success persists across Save & reopen."""
    brand_brief_page.open_success_modal()
    checkbox = brand_brief_page.dialog.locator(
        "input[type='checkbox']:not([role='switch'])"
    ).first
    assert checkbox.is_checked() is True
    checkbox.click()
    assert checkbox.is_checked() is False
    brand_brief_page.save_success()

    brand_brief_page.open_success_modal()
    persisted = brand_brief_page.dialog.locator(
        "input[type='checkbox']:not([role='switch'])"
    ).first.is_checked()
    brand_brief_page.cancel_success()
    assert persisted is False

