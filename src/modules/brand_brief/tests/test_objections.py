"""E2E tests for Brand Brief -> Section 1.7f: Objections and Blockers."""

from __future__ import annotations

import re

import pytest
from playwright.sync_api import expect

from src.core.conftest import AuthSession
from src.modules.brand_brief.pages.brand_brief_sections_page import BrandBriefSectionsPage


@pytest.mark.smoke
@pytest.mark.e2e
def test_objections_card_tabs_and_modal_hydration(
    sections_page: BrandBriefSectionsPage,
) -> None:
    """Objections card displays Core/Secondary/Hidden tabs and Add modal opens cleanly."""
    card_text = sections_page.read_objections_card_text()
    assert "Objections and Blockers" in card_text

    for tab in ("Core", "Secondary", "Hidden"):
        sections_page.select_objections_tab(tab)

    sections_page.open_add_objection_modal()
    assert sections_page.dialog.get_by_role(
        "textbox", name=re.compile(r"Common Objection", re.I)
    ).is_visible()
    assert sections_page.dialog.get_by_role(
        "textbox", name=re.compile(r"Response", re.I)
    ).is_visible()
    sections_page.safe_click(sections_page.cancel_button)
    expect(sections_page.dialog).to_be_hidden(timeout=10_000)


@pytest.mark.e2e
@pytest.mark.critical
@pytest.mark.mutating
def test_objections_create_persist_and_delete(
    sections_page: BrandBriefSectionsPage,
    auth_session: AuthSession,
    allow_workspace_mutations: None,
) -> None:
    """Creating a Core objection persists across reload and deletes cleanly."""
    obj_text = "QA Objection: Implementation timeline concerns"
    resp_text = "QA Response: Phased 2-week onboarding with dedicated support."

    sections_page.create_objection("Core", obj_text, resp_text)
    try:
        sections_page.open(auth_session.landing_url)
        sections_page.select_objections_tab("Core")
        card_text = sections_page.read_objections_card_text()
        assert obj_text in card_text
        assert resp_text in card_text
    finally:
        sections_page.open(auth_session.landing_url)
        sections_page.select_objections_tab("Core")
        if obj_text in sections_page.read_objections_card_text():
            sections_page.delete_objection_by_text(obj_text)


@pytest.mark.regression
def test_objections_required_fields_validation(
    sections_page: BrandBriefSectionsPage,
) -> None:
    """Submitting Objection modal without required fields keeps modal open."""
    sections_page.open_add_objection_modal()
    sections_page.safe_click(sections_page.save_button)
    expect(sections_page.dialog).to_be_visible()
    sections_page.safe_click(sections_page.cancel_button)
    expect(sections_page.dialog).to_be_hidden(timeout=10_000)


@pytest.mark.security
@pytest.mark.mutating
def test_objections_xss_and_sqli_sanitized_and_cleaned(
    sections_page: BrandBriefSectionsPage,
    auth_session: AuthSession,
    allow_workspace_mutations: None,
) -> None:
    """XSS/SQLi payloads in Objection/Response are rendered safely and cleaned up."""
    xss_obj = "<script>window.__objXss=true</script>QA Objection"
    sqli_resp = "'; DROP TABLE brand_objections; --"

    sections_page.create_objection("Secondary", xss_obj, sqli_resp)
    try:
        sections_page.open(auth_session.landing_url)
        sections_page.select_objections_tab("Secondary")
        expect(sections_page.objections_card).to_contain_text(xss_obj, timeout=10_000)
        card_text = sections_page.read_objections_card_text()
        assert xss_obj in card_text
        assert sqli_resp in card_text
        assert sections_page.page.evaluate("() => window.__objXss === true") is False
    finally:
        sections_page.open(auth_session.landing_url)
        sections_page.select_objections_tab("Secondary")
        if xss_obj in sections_page.read_objections_card_text():
            sections_page.delete_objection_by_text(xss_obj)
