"""E2E tests for Brand Brief -> Section 1.7c: Personality."""

from __future__ import annotations

import pytest

from src.modules.brand_brief.pages.brand_brief_sections_page import BrandBriefSectionsPage


@pytest.mark.smoke
@pytest.mark.e2e
def test_personality_card_and_brand_core_navigation(
    sections_page: BrandBriefSectionsPage,
) -> None:
    """Personality card renders and 'Edit in Brand Core' navigates to Brand Core."""
    card_text = sections_page.read_personality_card_text()
    assert "Personality" in card_text
    assert "Edit in Brand Core" in card_text

    sections_page.click_edit_personality_in_brand_core()
    assert "/brand-core" in sections_page.page.url
    sections_page.assert_ui_healthy()

