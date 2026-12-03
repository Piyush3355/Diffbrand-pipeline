"""E2E tests for Brand Brief -> Section 1.7e: Reference Materials & Case Studies (Proof)."""

from __future__ import annotations

import pytest

from src.modules.brand_brief.pages.brand_brief_sections_page import BrandBriefSectionsPage


@pytest.mark.smoke
@pytest.mark.e2e
def test_reference_materials_card_and_proof_links(
    sections_page: BrandBriefSectionsPage,
) -> None:
    """Reference Materials card displays proof items and links to /proof?type=..."""
    card_text = sections_page.read_reference_materials_card_text()
    assert "Reference Materials and Case Studies (Proof)" in card_text
    assert "Case Study" in card_text

    card = sections_page.reference_materials_card
    for label in ("Case Study", "Testimonial", "Quote", "Data Points"):
        link = card.get_by_role("link", name=label, exact=True)
        assert link.count() >= 1, f"Missing proof link for {label}"
        href = link.first.get_attribute("href") or ""
        assert "/proof?type=" in href

