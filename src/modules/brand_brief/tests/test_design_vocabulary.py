"""E2E tests for Brand Brief -> Section 1.7d: Design Vocabulary."""

from __future__ import annotations

import pytest
from playwright.sync_api import expect

from src.core.conftest import AuthSession
from src.modules.brand_brief.pages.brand_brief_sections_page import (
    BrandBriefSectionsPage,
    DesignVocabularySnapshot,
)


@pytest.mark.smoke
@pytest.mark.e2e
def test_design_vocabulary_card_and_modal_hydration(
    sections_page: BrandBriefSectionsPage,
) -> None:
    """Design Vocabulary card and modal render Love / Don't Love tabs."""
    card_text = sections_page.read_design_vocab_card_text()
    assert "Design Vocabulary" in card_text

    sections_page.open_design_vocab_modal()
    assert sections_page.dialog.get_by_role("textbox", name="Link/Reference", exact=True).is_visible()
    assert sections_page.dialog.get_by_role("textbox", name="Comment", exact=True).is_visible()
    sections_page.cancel_design_vocab()


@pytest.mark.e2e
@pytest.mark.critical
@pytest.mark.mutating
def test_design_vocabulary_add_love_and_dislike_persist(
    sections_page: BrandBriefSectionsPage,
    design_vocab_backup: DesignVocabularySnapshot,
    auth_session: AuthSession,
) -> None:
    """Adding items to 'Designs You Love' and 'Designs You Don't Love' persists across reload."""
    love_link = "https://stripe.com"
    love_comment = "QA Love: Clean typography and spacing"
    dislike_link = "https://example.com/cluttered"
    dislike_comment = "QA Dislike: Overcrowded layout"

    sections_page.open_design_vocab_modal()
    sections_page.add_design_vocab_item("love", love_link, love_comment)
    sections_page.add_design_vocab_item("dislike", dislike_link, dislike_comment)
    sections_page.save_design_vocab()

    sections_page.open(auth_session.landing_url)
    card_text = sections_page.read_design_vocab_card_text()
    assert love_link in card_text
    assert dislike_link in card_text


@pytest.mark.regression
def test_design_vocabulary_empty_link_cannot_be_added(
    sections_page: BrandBriefSectionsPage,
) -> None:
    """Empty or whitespace Link/Reference keeps Add button disabled or blocks addition."""
    sections_page.open_design_vocab_modal()
    link_box = sections_page.dialog.get_by_role("textbox", name="Link/Reference", exact=True)
    add_btn = sections_page.dialog.get_by_role(
        "button", name="Add to Designs You Love List", exact=True
    )
    for blank in ("", "   "):
        sections_page.safe_fill(link_box, blank)
        expect(add_btn).to_be_disabled()
    sections_page.cancel_design_vocab()


@pytest.mark.regression
def test_design_vocabulary_cancel_and_escape_discard_changes(
    sections_page: BrandBriefSectionsPage,
    auth_session: AuthSession,
) -> None:
    """Cancel and Escape discard unsaved Design Vocabulary entries."""
    sections_page.open_design_vocab_modal()
    sections_page.add_design_vocab_item("love", "https://unsaved-design.example", "Unsaved")
    sections_page.cancel_design_vocab()

    sections_page.open(auth_session.landing_url)
    assert "unsaved-design.example" not in sections_page.read_design_vocab_card_text()

    sections_page.open_design_vocab_modal()
    sections_page.add_design_vocab_item("love", "https://escape-design.example", "Escape")
    sections_page.page.keyboard.press("Escape")
    expect(sections_page.dialog).to_be_hidden(timeout=10_000)
    assert "escape-design.example" not in sections_page.read_design_vocab_card_text()

