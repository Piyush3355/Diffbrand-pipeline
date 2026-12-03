"""Production E2E test suite for Brand Brief -> Customers (TAM / SAM / SOM)."""

from __future__ import annotations

import pytest
from playwright.sync_api import Page, expect

from src.core.conftest import AuthSession
from src.modules.brand_brief.pages.brand_brief_page import (
    BrandBriefPage,
    CustomersSnapshot,
)

pytestmark = [pytest.mark.brand_brief, pytest.mark.customers]


# ---------------------------------------------------------------------------
# Smoke & Read Hydration
# ---------------------------------------------------------------------------


@pytest.mark.smoke
@pytest.mark.critical
def test_customers_card_and_modal_hydration(
    brand_brief_page: BrandBriefPage,
) -> None:
    """Customers card displays heading, TAM SAM SOM Builder, and 4 modal editors."""
    card = brand_brief_page.customers_card
    expect(card).to_be_visible()
    expect(card.get_by_role("heading", name="Customers", exact=True)).to_be_visible()
    expect(brand_brief_page.tam_sam_som_builder_button).to_be_visible()
    expect(brand_brief_page.tam_sam_som_builder_button).to_be_enabled()

    brand_brief_page.open_customers_modal()
    for heading_label in (
        "Current Engagement Model",
        "TAM (Total Addressable Market)",
        "SAM (Serviceable Addressable Market)",
        "SOM (Serviceable Obtainable Market)",
    ):
        expect(brand_brief_page.dialog.get_by_text(heading_label, exact=True)).to_be_visible()
    brand_brief_page.cancel_customers()


# ---------------------------------------------------------------------------
# Functional Happy Path & Persistence
# ---------------------------------------------------------------------------


@pytest.mark.e2e
@pytest.mark.critical
@pytest.mark.mutating
def test_update_all_customers_sections_persists_across_reload(
    brand_brief_page: BrandBriefPage,
    customers_backup: CustomersSnapshot,
    auth_session: AuthSession,
) -> None:
    """Updating Engagement Model, TAM, SAM, and SOM saves and persists across reload."""
    engagement = "Referral-led inbound and enterprise RFP pitches."
    tam_val = "$425 billion across 130,000,000 households (3.5% CAGR)."
    sam_val = "$42 billion in India and Singapore corporate legal services."
    som_val = "$1.2 billion obtainable over 5 years (37.5% growth, 0.8 confidence)."

    brand_brief_page.open_customers_modal()
    brand_brief_page.fill_customers_fields(
        current_engagement_model=engagement,
        tam=tam_val,
        sam=sam_val,
        som=som_val,
    )
    brand_brief_page.save_customers()

    brand_brief_page.open(auth_session.landing_url)
    brand_brief_page.open_customers_modal()
    assert brand_brief_page.current_engagement_model_editor.inner_text().strip() == engagement
    assert brand_brief_page.tam_editor.inner_text().strip() == tam_val
    assert brand_brief_page.sam_editor.inner_text().strip() == sam_val
    assert brand_brief_page.som_editor.inner_text().strip() == som_val
    brand_brief_page.cancel_customers()


@pytest.mark.regression
@pytest.mark.mutating
def test_customers_clear_all_sections_saves_cleanly(
    brand_brief_page: BrandBriefPage,
    customers_backup: CustomersSnapshot,
    auth_session: AuthSession,
) -> None:
    """Clearing all optional Customers editors saves cleanly without blocking."""
    brand_brief_page.open_customers_modal()
    brand_brief_page.fill_customers_fields(
        current_engagement_model="",
        tam="",
        sam="",
        som="",
    )
    brand_brief_page.save_customers()

    brand_brief_page.open(auth_session.landing_url)
    brand_brief_page.open_customers_modal()
    assert brand_brief_page.current_engagement_model_editor.inner_text().strip() == ""
    assert brand_brief_page.tam_editor.inner_text().strip() == ""
    assert brand_brief_page.sam_editor.inner_text().strip() == ""
    assert brand_brief_page.som_editor.inner_text().strip() == ""
    brand_brief_page.cancel_customers()


# ---------------------------------------------------------------------------
# Formatting, Boundaries & Edge Cases
# ---------------------------------------------------------------------------


@pytest.mark.edge_case
@pytest.mark.mutating
def test_customers_markdown_bullets_and_multiline_persist(
    brand_brief_page: BrandBriefPage,
    customers_backup: CustomersSnapshot,
    auth_session: AuthSession,
) -> None:
    """Bullet formatting and multi-line text in Customers persist across reload (TC_153)."""
    brand_brief_page.open_customers_modal()
    editor = brand_brief_page.current_engagement_model_editor
    editor.scroll_into_view_if_needed()
    editor.click()
    brand_brief_page.page.keyboard.press("Control+a")
    brand_brief_page.page.keyboard.press("Backspace")

    brand_brief_page.dialog.locator("button[title='Bullet List']").first.click()
    brand_brief_page.page.keyboard.insert_text("Inbound thought leadership")
    brand_brief_page.page.keyboard.press("Enter")
    brand_brief_page.page.keyboard.insert_text("Direct partner referrals")
    brand_brief_page.save_customers()

    brand_brief_page.open(auth_session.landing_url)
    brand_brief_page.open_customers_modal()
    persisted_html = brand_brief_page.current_engagement_model_editor.inner_html()
    persisted_text = brand_brief_page.current_engagement_model_editor.inner_text()
    brand_brief_page.cancel_customers()
    assert "<ul" in persisted_html or "<li" in persisted_html
    assert "Inbound thought leadership" in persisted_text
    assert "Direct partner referrals" in persisted_text


@pytest.mark.edge_case
@pytest.mark.mutating
def test_customers_long_text_without_truncation_or_overflow(
    brand_brief_page: BrandBriefPage,
    customers_backup: CustomersSnapshot,
    auth_session: AuthSession,
    page: Page,
) -> None:
    """Large 3000-char TAM assumptions block saves without truncation or overflow (TC_BB_037)."""
    long_tam = "T" * 3_000
    brand_brief_page.open_customers_modal()
    brand_brief_page.fill_customers_fields(tam=long_tam)
    brand_brief_page.save_customers()

    brand_brief_page.open(auth_session.landing_url)
    brand_brief_page.open_customers_modal()
    persisted_tam = brand_brief_page.tam_editor.inner_text().strip()
    brand_brief_page.cancel_customers()
    assert len(persisted_tam) == 3_000

    has_overflow = page.evaluate(
        "() => document.documentElement.scrollWidth > window.innerWidth + 5"
    )
    assert has_overflow is False


@pytest.mark.edge_case
@pytest.mark.mutating
def test_customers_unicode_emoji_and_currency_persist(
    brand_brief_page: BrandBriefPage,
    customers_backup: CustomersSnapshot,
    auth_session: AuthSession,
) -> None:
    """Non-English text, currency symbols, and emojis persist accurately (TC_155/157)."""
    uni_eng = "Café consultation • Zürich 🎯"
    uni_tam = "€425B • 日本市場"
    uni_sam = "₹12,000 Cr"

    brand_brief_page.open_customers_modal()
    brand_brief_page.fill_customers_fields(
        current_engagement_model=uni_eng,
        tam=uni_tam,
        sam=uni_sam,
    )
    brand_brief_page.save_customers()

    brand_brief_page.open(auth_session.landing_url)
    brand_brief_page.open_customers_modal()
    assert brand_brief_page.current_engagement_model_editor.inner_text().strip() == uni_eng
    assert brand_brief_page.tam_editor.inner_text().strip() == uni_tam
    assert brand_brief_page.sam_editor.inner_text().strip() == uni_sam
    brand_brief_page.cancel_customers()


@pytest.mark.edge_case
@pytest.mark.mutating
def test_customers_single_character_boundary(
    brand_brief_page: BrandBriefPage,
    customers_backup: CustomersSnapshot,
) -> None:
    """Single-character minimum input saves cleanly across Customers fields (TC_160)."""
    brand_brief_page.open_customers_modal()
    brand_brief_page.fill_customers_fields(
        current_engagement_model="X",
        tam="1",
        sam="2",
        som="3",
    )
    brand_brief_page.save_customers()
    brand_brief_page.open_customers_modal()
    assert brand_brief_page.current_engagement_model_editor.inner_text().strip() == "X"
    assert brand_brief_page.tam_editor.inner_text().strip() == "1"
    brand_brief_page.cancel_customers()


@pytest.mark.regression
def test_cancel_and_escape_discard_customers_changes(
    brand_brief_page: BrandBriefPage,
    page: Page,
) -> None:
    """Cancel and Escape discard unsaved edits in Customers modal."""
    brand_brief_page.open_customers_modal()
    orig_tam = brand_brief_page.tam_editor.inner_text().strip()
    brand_brief_page.fill_customers_fields(tam="UNSAVED TAM VALUE")
    brand_brief_page.cancel_customers()

    brand_brief_page.open_customers_modal()
    assert brand_brief_page.tam_editor.inner_text().strip() == orig_tam
    brand_brief_page.fill_customers_fields(tam="ESCAPE TAM VALUE")
    page.keyboard.press("Escape")
    expect(brand_brief_page.dialog).to_be_hidden(timeout=10_000)

    brand_brief_page.open_customers_modal()
    assert brand_brief_page.tam_editor.inner_text().strip() == orig_tam
    brand_brief_page.cancel_customers()


# ---------------------------------------------------------------------------
# Security (XSS / SQLi) & Accessibility
# ---------------------------------------------------------------------------


@pytest.mark.security
@pytest.mark.mutating
def test_customers_xss_and_sqli_sanitized(
    brand_brief_page: BrandBriefPage,
    customers_backup: CustomersSnapshot,
    auth_session: AuthSession,
    page: Page,
) -> None:
    """XSS and SQLi strings in Customers editors render safely without script execution."""
    dialogs_triggered: list[str] = []
    page.on("dialog", lambda d: (dialogs_triggered.append(d.message), d.dismiss()))

    xss_eng = "<script>window.__custXss=true</script>Direct Sales"
    sqli_tam = "$50B'; DROP TABLE brands; --"
    xss_sam = "<img src=x onerror=\"window.__custImg=true\"> $5B"

    brand_brief_page.open_customers_modal()
    brand_brief_page.fill_customers_fields(
        current_engagement_model=xss_eng,
        tam=sqli_tam,
        sam=xss_sam,
    )
    brand_brief_page.save_customers()

    brand_brief_page.open(auth_session.landing_url)
    assert page.evaluate("() => Boolean(window.__custXss || window.__custImg)") is False
    assert dialogs_triggered == []

    brand_brief_page.open_customers_modal()
    assert brand_brief_page.current_engagement_model_editor.inner_text().strip() == xss_eng
    assert brand_brief_page.tam_editor.inner_text().strip() == sqli_tam
    brand_brief_page.cancel_customers()


@pytest.mark.accessibility
def test_customers_modal_accessibility_roles(
    brand_brief_page: BrandBriefPage,
    page: Page,
) -> None:
    """Customers modal exposes ARIA dialog, 4 editors, and closes on Escape."""
    brand_brief_page.open_customers_modal()
    expect(brand_brief_page.dialog).to_have_attribute("role", "dialog")
    expect(brand_brief_page.customers_editors).to_have_count(4)
    page.keyboard.press("Escape")
    expect(brand_brief_page.dialog).to_be_hidden(timeout=10_000)


@pytest.mark.xfail(
    reason="BUG_42: Markdown Format checkbox state does not persist unchecked",
    strict=True,
)
@pytest.mark.edge_case
@pytest.mark.mutating
def test_customers_markdown_checkbox_toggle(
    brand_brief_page: BrandBriefPage,
    customers_backup: CustomersSnapshot,
) -> None:
    """Unchecking Markdown Format in Customers persists across Save & reopen."""
    brand_brief_page.open_customers_modal()
    checkbox = brand_brief_page.dialog.locator(
        "input[type='checkbox']:not([role='switch'])"
    ).first
    assert checkbox.is_checked() is True
    checkbox.click()
    assert checkbox.is_checked() is False
    brand_brief_page.save_customers()

    brand_brief_page.open_customers_modal()
    persisted = brand_brief_page.dialog.locator(
        "input[type='checkbox']:not([role='switch'])"
    ).first.is_checked()
    brand_brief_page.cancel_customers()
    assert persisted is False

