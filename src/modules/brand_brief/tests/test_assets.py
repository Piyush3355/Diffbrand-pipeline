"""E2E tests for Brand Brief -> Section 1.7a: Assets (manual edit only, no LLM)."""

from __future__ import annotations

import pytest
from playwright.sync_api import expect

from src.core.conftest import AuthSession
from src.modules.brand_brief.pages.brand_brief_sections_page import (
    AssetsSnapshot,
    BrandBriefSectionsPage,
)


@pytest.mark.smoke
@pytest.mark.e2e
def test_assets_card_and_modal_hydration(
    sections_page: BrandBriefSectionsPage,
) -> None:
    """Assets card displays existing tagline/pitch and modal hydrates all fields."""
    card_text = sections_page.read_assets_card_text()
    assert "Assets" in card_text
    assert "Tagline" in card_text

    snap = sections_page.snapshot_assets()
    assert len(snap.tagline) > 0
    assert len(snap.signals) >= 1
    assert len(snap.competitive_advantages) >= 1


@pytest.mark.e2e
@pytest.mark.critical
@pytest.mark.mutating
def test_assets_update_all_fields_and_lists_persist(
    sections_page: BrandBriefSectionsPage,
    assets_backup: AssetsSnapshot,
    auth_session: AuthSession,
) -> None:
    """Updating Tagline, Value Prop, Elevator Pitch, Signals & Advantages persists."""
    new_tagline = "QA Tagline: Built for Zero-Leak Releases"
    new_vp = "QA Value Prop: Automated end-to-end verification in minutes."
    new_pitch_30 = "QA teams verify their releases with saved, repeatable browser journeys."
    new_pitch_60 = "QA teams verify complete user journeys. Saved changes remain available after reloading."
    new_signal = "QA Signal: Green CI badge"
    new_adv = "QA Advantage: 100% deterministic Playwright guards"

    sections_page.open_assets_modal()
    sections_page.safe_fill(sections_page.assets_tagline_input, new_tagline)
    sections_page.safe_fill(sections_page.assets_value_prop_input, new_vp)
    sections_page.safe_fill(sections_page.assets_elevator_one_sentence_input, new_pitch_30)
    sections_page.safe_fill(sections_page.assets_elevator_short_input, new_pitch_60)
    sections_page.add_asset_signal(new_signal)
    sections_page.add_competitive_advantage(new_adv)
    sections_page.save_assets()

    sections_page.open(auth_session.landing_url)
    expect(sections_page.assets_card).to_contain_text(new_tagline, timeout=15_000)

    sections_page.open_assets_modal()
    expect(sections_page.assets_tagline_input).to_have_value(new_tagline)
    expect(sections_page.assets_value_prop_input).to_have_value(new_vp)
    expect(sections_page.assets_elevator_one_sentence_input).to_have_value(new_pitch_30)
    expect(sections_page.assets_elevator_short_input).to_have_value(new_pitch_60)
    assert new_signal in sections_page._get_asset_list_entries("Remove signal entry")
    assert new_adv in sections_page._get_asset_list_entries("Remove competitive advantage entry")
    sections_page.cancel_assets()


@pytest.mark.regression
def test_assets_empty_signal_and_advantage_disabled(
    sections_page: BrandBriefSectionsPage,
) -> None:
    """Add signal & Add competitive advantage stay disabled on empty/whitespace input."""
    sections_page.open_assets_modal()
    sig_box = sections_page.dialog.get_by_placeholder("e.g., Orange logo, hand-drawn icons")
    sig_btn = sections_page.dialog.get_by_role("button", name="Add signal", exact=True)
    adv_box = sections_page.dialog.get_by_placeholder(
        "e.g., The only agency in town with in-house software developers"
    )
    adv_btn = sections_page.dialog.get_by_role(
        "button", name="Add competitive advantage", exact=True
    )

    for blank in ("", "   "):
        sections_page.safe_fill(sig_box, blank)
        expect(sig_btn).to_be_disabled()
        sections_page.safe_fill(adv_box, blank)
        expect(adv_btn).to_be_disabled()

    sections_page.cancel_assets()


@pytest.mark.security
@pytest.mark.mutating
def test_assets_xss_and_sqli_sanitized(
    sections_page: BrandBriefSectionsPage,
    assets_backup: AssetsSnapshot,
    auth_session: AuthSession,
) -> None:
    """XSS & SQLi payloads in Tagline & Signals render as inert text without script execution."""
    xss = "<img src=x onerror=\"window.__assetsXss=true\">Tagline"
    sqli = "'; DROP TABLE brand_assets; --"

    sections_page.open_assets_modal()
    sections_page.safe_fill(sections_page.assets_tagline_input, xss)
    sections_page.add_asset_signal(sqli)
    sections_page.save_assets()

    sections_page.open(auth_session.landing_url)
    card_text = sections_page.read_assets_card_text()
    assert xss in card_text
    assert sections_page.page.evaluate("() => window.__assetsXss === true") is False


@pytest.mark.regression
def test_assets_cancel_and_escape_discard_changes(
    sections_page: BrandBriefSectionsPage,
) -> None:
    """Cancel and Escape discard unsaved Assets edits."""
    sections_page.open_assets_modal()
    original = sections_page.assets_tagline_input.input_value()
    sections_page.safe_fill(sections_page.assets_tagline_input, "Unsaved Assets Tagline")
    sections_page.cancel_assets()

    sections_page.open_assets_modal()
    assert sections_page.assets_tagline_input.input_value() == original
    sections_page.safe_fill(sections_page.assets_tagline_input, "Escape Assets Tagline")
    sections_page.page.keyboard.press("Escape")
    expect(sections_page.dialog).to_be_hidden(timeout=10_000)

    sections_page.open_assets_modal()
    assert sections_page.assets_tagline_input.input_value() == original
    sections_page.cancel_assets()


@pytest.mark.edge_case
def test_assets_mobile_viewport_no_horizontal_overflow(
    sections_page: BrandBriefSectionsPage,
) -> None:
    """Assets card and edit modal fit mobile viewport (375x812) without horizontal overflow."""
    sections_page.page.set_viewport_size({"width": 375, "height": 812})
    try:
        sections_page.open_assets_modal()
        overflow = sections_page.dialog.evaluate(
            "el => el.scrollWidth > el.clientWidth + 4"
        )
        assert not overflow, "Assets modal overflows horizontally at 375px width"
        sections_page.cancel_assets()
    finally:
        sections_page.page.set_viewport_size({"width": 1440, "height": 900})

