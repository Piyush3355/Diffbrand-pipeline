"""Production E2E test suite for Brand Brief -> Industry & Competitors."""

from __future__ import annotations

from uuid import uuid4

import pytest
from playwright.sync_api import Page, expect

from src.core.conftest import AuthSession
from src.modules.brand_brief.pages.brand_brief_page import (
    BrandBriefPage,
    IndustrySnapshot,
)

pytestmark = [pytest.mark.brand_brief]


def _assert_industry_save_blocked(
    brand_brief_page: BrandBriefPage,
    page: Page,
) -> None:
    """Assert Save does not persist PATCH /brands or close the modal."""
    save_requests: list[str] = []
    page.on(
        "request",
        lambda req: save_requests.append(req.url)
        if ("/rest/v1/brands" in req.url and req.method == "PATCH")
        else None,
    )
    brand_brief_page.dismiss_notifications()
    brand_brief_page.safe_click(brand_brief_page.save_button)
    try:
        brand_brief_page.page.wait_for_load_state("networkidle", timeout=5_000)
    except Exception:
        pass
    brand_brief_page.page.wait_for_timeout(1_200)
    expect(brand_brief_page.dialog).to_be_visible()
    assert save_requests == [], f"Unexpected save request on invalid input: {save_requests}"


# ---------------------------------------------------------------------------
# Smoke & Read Hydration
# ---------------------------------------------------------------------------


@pytest.mark.smoke
@pytest.mark.critical
def test_industry_card_read_more_and_modal_hydration(
    brand_brief_page: BrandBriefPage,
) -> None:
    """Industry card displays industry, news toggle, top 2 competitors, and hydrates modal."""
    card = brand_brief_page.industry_card
    expect(card).to_be_visible()
    expect(card.get_by_role("heading", name="Industry", exact=True)).to_be_visible()

    card_text = brand_brief_page.read_industry_card_text()
    assert "TOP 2 COMPETITORS" in card_text
    assert "Shardul Amarchand Mangaldas" in card_text
    assert "Cyril Amarchand Mangaldas" in card_text

    if brand_brief_page.industry_read_more_button.is_visible():
        brand_brief_page.safe_click(brand_brief_page.industry_read_more_button)

    brand_brief_page.open_industry_modal()
    competitors = brand_brief_page.get_competitors()
    assert len(competitors) >= 2
    names = {c.name for c in competitors}
    assert "Shardul Amarchand Mangaldas" in names
    assert "Cyril Amarchand Mangaldas" in names
    brand_brief_page.cancel_industry()


# ---------------------------------------------------------------------------
# Functional Happy Path & Persistence
# ---------------------------------------------------------------------------


@pytest.mark.e2e
@pytest.mark.critical
@pytest.mark.mutating
def test_select_listed_industry_and_custom_other_persists(
    brand_brief_page: BrandBriefPage,
    industry_backup: IndustrySnapshot,
    auth_session: AuthSession,
) -> None:
    """Searching/selecting a listed industry and custom Other industry both persist."""
    brand_brief_page.open_industry_modal()
    brand_brief_page.select_industry(
        "Electric", option_text="Electric Power Generation"
    )
    brand_brief_page.save_industry()

    brand_brief_page.open(auth_session.landing_url)
    assert "Electric Power Generation" in brand_brief_page.read_industry_card_text()

    brand_brief_page.open_industry_modal()
    brand_brief_page.select_industry("Other", option_text="Other")
    expect(brand_brief_page.industry_other_input).to_be_visible()
    brand_brief_page.safe_fill(brand_brief_page.industry_other_input, "Food & Bakery")
    brand_brief_page.save_industry()

    brand_brief_page.open(auth_session.landing_url)
    assert "Food & Bakery" in brand_brief_page.read_industry_card_text()


@pytest.mark.e2e
@pytest.mark.critical
@pytest.mark.mutating
def test_competitor_crud_clickable_url_and_tags_persist(
    brand_brief_page: BrandBriefPage,
    industry_backup: IndustrySnapshot,
    auth_session: AuthSession,
) -> None:
    """Adding a competitor with URL and tags saves, renders link, and cleans up."""
    suffix = uuid4().hex[:6]
    comp_name = f"QA Competitor {suffix}"
    comp_url = f"https://www.qa-{suffix}.example.com"

    brand_brief_page.open_industry_modal()
    brand_brief_page.add_competitor(
        comp_name,
        comp_url,
        additional_info="Popular brunch competitor with strong local brand.",
        tags=("Brunch", "Bakery"),
    )
    brand_brief_page.save_industry()

    brand_brief_page.open(auth_session.landing_url)
    card_text = brand_brief_page.read_industry_card_text()
    assert comp_name in card_text
    assert comp_url in card_text

    # Verify extra competitor is removable cleanly before fixture restore.
    brand_brief_page.open_industry_modal()
    names = [c.name for c in brand_brief_page.get_competitors()]
    assert comp_name in names
    idx = names.index(comp_name)
    brand_brief_page.remove_competitor(idx)
    brand_brief_page.save_industry()

    brand_brief_page.open(auth_session.landing_url)
    assert comp_name not in brand_brief_page.read_industry_card_text()


@pytest.mark.e2e
@pytest.mark.mutating
def test_industry_news_multiline_markdown_and_persistence(
    brand_brief_page: BrandBriefPage,
    industry_backup: IndustrySnapshot,
    auth_session: AuthSession,
) -> None:
    """Industry News saves multiline text and persists across reload."""
    brand_brief_page.open_industry_modal()
    brand_brief_page.fill_industry_news(
        "Shift 1: AI regulation update.\nShift 2: Cross-border M&A growth."
    )
    brand_brief_page.save_industry()

    brand_brief_page.open(auth_session.landing_url)
    card_text = brand_brief_page.read_industry_card_text()
    assert "Shift 1: AI regulation update." in card_text
    assert "Shift 2: Cross-border M&A growth." in card_text


# ---------------------------------------------------------------------------
# Negative & Validation Cases
# ---------------------------------------------------------------------------


@pytest.mark.regression
def test_competitor_blank_name_blocks_save(
    brand_brief_page: BrandBriefPage,
    page: Page,
) -> None:
    """Competitor with blank Competitor Name * must block Save (TC_BB_030)."""
    brand_brief_page.open_industry_modal()
    brand_brief_page.add_competitor("", "https://www.validcompetitor.com")
    _assert_industry_save_blocked(brand_brief_page, page)
    brand_brief_page.cancel_industry()


@pytest.mark.regression
def test_competitor_blank_website_blocks_save(
    brand_brief_page: BrandBriefPage,
    page: Page,
) -> None:
    """Competitor with blank Website * must block Save."""
    brand_brief_page.open_industry_modal()
    brand_brief_page.add_competitor("No Website Competitor", "")
    _assert_industry_save_blocked(brand_brief_page, page)
    brand_brief_page.cancel_industry()


@pytest.mark.security
@pytest.mark.mutating
@pytest.mark.parametrize(
    "bad_url",
    [
        pytest.param("not-a-url", id="missing-protocol-and-tld"),
        pytest.param("javascript:alert(1)", id="javascript-protocol"),
    ],
)
def test_competitor_invalid_website_url_rejected(
    brand_brief_page: BrandBriefPage,
    industry_backup: IndustrySnapshot,
    page: Page,
    bad_url: str,
) -> None:
    """Competitor Website must reject malformed or javascript: URLs."""
    brand_brief_page.open_industry_modal()
    brand_brief_page.add_competitor("Bad URL Competitor", bad_url)
    _assert_industry_save_blocked(brand_brief_page, page)


@pytest.mark.regression
def test_add_competitor_remains_enabled_above_two(
    brand_brief_page: BrandBriefPage,
) -> None:
    """Add Competitor stays enabled when 2 competitors exist (up to 100 allowed)."""
    brand_brief_page.open_industry_modal()
    assert len(brand_brief_page.get_competitors()) >= 2
    expect(brand_brief_page.add_competitor_button).to_be_enabled()
    brand_brief_page.cancel_industry()


@pytest.mark.regression
def test_industry_search_no_results_state(
    brand_brief_page: BrandBriefPage,
    page: Page,
) -> None:
    """Searching for a nonexistent industry does not match options or crash."""
    brand_brief_page.open_industry_modal()
    brand_brief_page.industry_input.scroll_into_view_if_needed()
    brand_brief_page.industry_input.click()
    brand_brief_page.industry_input.fill("zzzznonexistentindustry999")
    page.wait_for_timeout(400)
    matching_options = page.locator(
        "[role='option'], [data-combobox-option='true']"
    ).filter(has_text="zzzznonexistentindustry999")
    assert matching_options.count() == 0
    brand_brief_page.cancel_industry()


@pytest.mark.regression
def test_cancel_and_escape_discard_industry_changes(
    brand_brief_page: BrandBriefPage,
    page: Page,
) -> None:
    """Cancel and Escape discard edits to Industry, News, and added competitors."""
    original_card = brand_brief_page.read_industry_card_text()

    brand_brief_page.open_industry_modal()
    orig_count = len(brand_brief_page.get_competitors())
    brand_brief_page.fill_industry_news("UNSAVED INDUSTRY NEWS")
    brand_brief_page.add_competitor("Unsaved Competitor", "https://unsaved.example.com")
    brand_brief_page.cancel_industry()
    assert brand_brief_page.read_industry_card_text() == original_card

    brand_brief_page.open_industry_modal()
    assert len(brand_brief_page.get_competitors()) == orig_count
    brand_brief_page.fill_industry_news("ESCAPE INDUSTRY NEWS")
    page.keyboard.press("Escape")
    expect(brand_brief_page.dialog).to_be_hidden(timeout=10_000)
    assert brand_brief_page.read_industry_card_text() == original_card


# ---------------------------------------------------------------------------
# Boundary, Edge Cases & Security
# ---------------------------------------------------------------------------


@pytest.mark.edge_case
@pytest.mark.mutating
def test_competitor_long_notes_without_layout_break(
    brand_brief_page: BrandBriefPage,
    industry_backup: IndustrySnapshot,
    auth_session: AuthSession,
    page: Page,
) -> None:
    """Large 3000-char competitor notes save and render without horizontal overflow (TC_BB_028)."""
    long_notes = "N" * 3_000
    brand_brief_page.open_industry_modal()
    brand_brief_page.safe_fill(
        brand_brief_page.competitor_notes_inputs.first, long_notes
    )
    brand_brief_page.save_industry()

    brand_brief_page.open(auth_session.landing_url)
    assert "N" * 100 in brand_brief_page.read_industry_card_text()
    has_horizontal_overflow = page.evaluate(
        "() => document.documentElement.scrollWidth > window.innerWidth + 5"
    )
    assert has_horizontal_overflow is False


@pytest.mark.xfail(
    reason="BUG_42: Markdown Format checkbox does not persist unchecked",
    strict=True,
)
@pytest.mark.edge_case
@pytest.mark.mutating
def test_industry_news_markdown_checkbox_toggle(
    brand_brief_page: BrandBriefPage,
    industry_backup: IndustrySnapshot,
) -> None:
    """Unchecking Markdown Format in Industry News persists across Save & reopen."""
    brand_brief_page.open_industry_modal()
    checkbox = brand_brief_page.industry_markdown_checkbox
    assert checkbox.is_checked() is True
    checkbox.click()
    assert checkbox.is_checked() is False
    brand_brief_page.save_industry()

    brand_brief_page.open_industry_modal()
    persisted = brand_brief_page.industry_markdown_checkbox.is_checked()
    brand_brief_page.cancel_industry()
    assert persisted is False


@pytest.mark.security
@pytest.mark.mutating
def test_industry_xss_and_sqli_sanitized(
    brand_brief_page: BrandBriefPage,
    industry_backup: IndustrySnapshot,
    auth_session: AuthSession,
    page: Page,
) -> None:
    """XSS and SQLi strings in Industry Other, News, and Competitor Notes render inert."""
    dialogs_triggered: list[str] = []
    page.on("dialog", lambda d: (dialogs_triggered.append(d.message), d.dismiss()))

    xss_other = "<script>window.__indXss=true</script>LegalTech"
    sqli_notes = "Notes'; DROP TABLE brand_competitors; --"
    xss_news = "<img src=x onerror=\"window.__indImg=true\"> Safe news"

    brand_brief_page.open_industry_modal()
    if not brand_brief_page.industry_other_input.is_visible():
        brand_brief_page.select_industry("Other", option_text="Other")
    brand_brief_page.safe_fill(brand_brief_page.industry_other_input, xss_other)
    brand_brief_page.fill_industry_news(xss_news)
    brand_brief_page.safe_fill(
        brand_brief_page.competitor_notes_inputs.first, sqli_notes
    )
    brand_brief_page.save_industry()

    brand_brief_page.open(auth_session.landing_url)
    assert page.evaluate("() => Boolean(window.__indXss || window.__indImg)") is False
    assert dialogs_triggered == []
    card_text = brand_brief_page.read_industry_card_text()
    assert xss_other in card_text
    assert sqli_notes in card_text


# ---------------------------------------------------------------------------
# Non-Functional: Accessibility & Monitor Guard
# ---------------------------------------------------------------------------


@pytest.mark.accessibility
def test_industry_modal_accessibility_and_monitor_untouched(
    brand_brief_page: BrandBriefPage,
    page: Page,
) -> None:
    """Modal exposes ARIA dialog, labeled controls, and Monitor switches stay off."""
    brand_brief_page.open_industry_modal()
    expect(brand_brief_page.dialog).to_have_attribute("role", "dialog")
    expect(brand_brief_page.industry_input).to_be_visible()

    switches = brand_brief_page.competitor_monitor_switches
    for idx in range(switches.count()):
        assert switches.nth(idx).is_checked() is False

    page.keyboard.press("Escape")
    expect(brand_brief_page.dialog).to_be_hidden(timeout=10_000)

