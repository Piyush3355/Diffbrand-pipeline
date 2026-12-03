"""E2E tests for Brand Brief -> Section 1.7b: Identity (manual edit only)."""

from __future__ import annotations

import pytest
from playwright.sync_api import expect

from src.core.conftest import AuthSession
from src.modules.brand_brief.pages.brand_brief_sections_page import (
    BrandBriefSectionsPage,
    IdentitySnapshot,
)


@pytest.mark.smoke
@pytest.mark.e2e
def test_identity_card_and_modal_hydration(
    sections_page: BrandBriefSectionsPage,
) -> None:
    """Identity card and edit modal render cleanly with rich-text editors."""
    card_text = sections_page.read_identity_card_text()
    assert "Identity" in card_text

    sections_page.open_identity_modal()
    assert sections_page.identity_editors.count() >= 4
    sections_page.cancel_identity()


@pytest.mark.e2e
@pytest.mark.critical
@pytest.mark.mutating
def test_identity_update_statements_persist_across_reload(
    sections_page: BrandBriefSectionsPage,
    identity_backup: IdentitySnapshot,
    auth_session: AuthSession,
) -> None:
    """Updating Purpose, Vision, Mission, and Brand Promise persists across reload."""
    purpose = "QA Purpose: Empower legal teams with clarity."
    vision = "QA Vision: Trusted counsel across APAC."
    mission = "QA Mission: Deliver pragmatic, timely solutions."
    promise = "QA Promise: Excellence on every mandate."

    sections_page.open_identity_modal()
    editors = sections_page.identity_editors
    for idx, val in enumerate((purpose, vision, mission, promise)):
        sections_page._fill_rich_editor(editors.nth(idx), val)
    sections_page.save_identity()

    sections_page.open(auth_session.landing_url)
    card_text = sections_page.read_identity_card_text()
    assert purpose in card_text
    assert vision in card_text
    assert mission in card_text
    assert promise in card_text


@pytest.mark.regression
@pytest.mark.mutating
def test_identity_clear_optional_statements_and_restore(
    sections_page: BrandBriefSectionsPage,
    identity_backup: IdentitySnapshot,
    auth_session: AuthSession,
) -> None:
    """Clearing all Identity rich-text statements saves without errors."""
    sections_page.open_identity_modal()
    editors = sections_page.identity_editors
    for idx in range(min(4, editors.count())):
        sections_page._fill_rich_editor(editors.nth(idx), "")
    sections_page.save_identity()

    sections_page.open(auth_session.landing_url)
    sections_page.open_identity_modal()
    for idx in range(min(4, sections_page.identity_editors.count())):
        assert sections_page.identity_editors.nth(idx).inner_text().strip() == ""
    sections_page.cancel_identity()


@pytest.mark.security
@pytest.mark.mutating
def test_identity_xss_and_sqli_sanitized(
    sections_page: BrandBriefSectionsPage,
    identity_backup: IdentitySnapshot,
    auth_session: AuthSession,
) -> None:
    """XSS and SQLi strings in Identity statements are rendered safely without execution."""
    xss = "<script>window.__identityXss=true</script>Purpose"
    sqli = "'; DELETE FROM brand_identity; --"

    sections_page.open_identity_modal()
    sections_page._fill_rich_editor(sections_page.identity_editors.nth(0), xss)
    sections_page._fill_rich_editor(sections_page.identity_editors.nth(1), sqli)
    sections_page.save_identity()

    sections_page.open(auth_session.landing_url)
    card_text = sections_page.read_identity_card_text()
    assert xss in card_text
    assert sqli in card_text
    assert sections_page.page.evaluate("() => window.__identityXss === true") is False


@pytest.mark.regression
def test_identity_cancel_and_escape_discard_changes(
    sections_page: BrandBriefSectionsPage,
    auth_session: AuthSession,
) -> None:
    """Cancel and Escape discard unsaved Identity edits (not persisted to DB)."""
    sections_page.open_identity_modal()
    original = sections_page.identity_editors.nth(0).inner_text()
    sections_page._fill_rich_editor(sections_page.identity_editors.nth(0), "Unsaved Purpose")
    sections_page.cancel_identity()

    sections_page.open(auth_session.landing_url)
    sections_page.open_identity_modal()
    assert sections_page.identity_editors.nth(0).inner_text() == original
    sections_page._fill_rich_editor(sections_page.identity_editors.nth(0), "Escape Purpose")
    sections_page.page.keyboard.press("Escape")
    expect(sections_page.dialog).to_be_hidden(timeout=10_000)

    sections_page.open(auth_session.landing_url)
    sections_page.open_identity_modal()
    assert sections_page.identity_editors.nth(0).inner_text() == original
    sections_page.cancel_identity()

