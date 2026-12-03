"""Production E2E test suite for Brand Brief -> Contact Information."""

from __future__ import annotations

import pytest
from playwright.sync_api import Page, expect

from src.core.conftest import AuthSession
from src.modules.brand_brief.pages.brand_brief_page import (
    BrandBriefPage,
    ContactInfoSnapshot,
)

pytestmark = [pytest.mark.brand_brief, pytest.mark.contact_info]

LONG_GOOGLE_MAPS_URL = (
    "https://www.google.com/maps/place/Biscuit+Love+Hillsboro+Village/"
    "@36.1369546,-86.8016867,17z/data=!3m1!4b1!4m6!3m5!"
    "1s0x886466bd08b22595:0x3f2e7f48f7b8e111!8m2!3d36.1369546!4d-86.7991118"
)


# ---------------------------------------------------------------------------
# Smoke & Read Hydration
# ---------------------------------------------------------------------------


@pytest.mark.smoke
@pytest.mark.critical
def test_contact_info_card_and_modal_hydration(
    brand_brief_page: BrandBriefPage,
) -> None:
    """Summary card renders Contact Information and modal hydrates matching values."""
    card = brand_brief_page.contact_info_card
    expect(card).to_be_visible()
    for heading_text in ("Contact Information", "Social Presence", "Points of Contact"):
        expect(card.get_by_role("heading", name=heading_text, exact=True)).to_be_visible()

    card_biz_name = brand_brief_page.read_card_field("Business Name")
    card_short_name = brand_brief_page.read_card_field("Short Name")
    card_hours = brand_brief_page.read_card_field("Hours")

    brand_brief_page.open_contact_info_modal()
    assert brand_brief_page.business_name_input.input_value() == card_biz_name
    assert brand_brief_page.short_name_input.input_value() == card_short_name
    assert brand_brief_page.hours_input.input_value() == card_hours
    brand_brief_page.cancel_contact_info()


# ---------------------------------------------------------------------------
# Functional Happy Path & Persistence
# ---------------------------------------------------------------------------


@pytest.mark.e2e
@pytest.mark.critical
@pytest.mark.mutating
def test_update_basic_contact_info_persists_across_reload(
    brand_brief_page: BrandBriefPage,
    contact_info_backup: ContactInfoSnapshot,
    auth_session: AuthSession,
) -> None:
    """Updating basic Contact Information fields saves, updates sidebar, and persists."""
    new_biz = "DiffBrand Automation Co"
    new_short = "DiffAuto"
    new_url = "https://www.diffbrand-qa.example.com/"
    new_address = "1602 Pleasant St, Suite 400, Cincinnati, OH 45202"
    new_zip = "45202"
    new_hours = "Mon-Fri 8:30 AM - 6:00 PM EST"

    brand_brief_page.open_contact_info_modal()
    brand_brief_page.fill_basic_fields(
        business_name=new_biz,
        short_name=new_short,
        website_url=new_url,
        address=new_address,
        zip_code=new_zip,
        hours=new_hours,
    )
    brand_brief_page.save_contact_info()

    assert brand_brief_page.read_card_field("Business Name") == new_biz
    assert brand_brief_page.read_card_field("Short Name") == new_short
    assert brand_brief_page.read_card_field("Address") == new_address
    assert brand_brief_page.read_card_field("Hours") == new_hours
    expect(brand_brief_page.sidebar_brand_button).to_have_text(new_short)

    website_link = brand_brief_page.contact_info_card.get_by_role(
        "link", name=new_url, exact=True
    )
    expect(website_link).to_be_visible()
    assert website_link.get_attribute("href") == new_url

    # Reload full page to verify backend persistence rather than local React state.
    brand_brief_page.open(auth_session.landing_url)
    assert brand_brief_page.read_card_field("Business Name") == new_biz
    assert brand_brief_page.read_card_field("Short Name") == new_short
    assert brand_brief_page.read_card_field("Hours") == new_hours


@pytest.mark.e2e
@pytest.mark.critical
@pytest.mark.mutating
def test_social_networks_crud_and_persistence(
    brand_brief_page: BrandBriefPage,
    contact_info_backup: ContactInfoSnapshot,
    auth_session: AuthSession,
) -> None:
    """Social links (standard, long Google Maps URL, and Other) save and render."""
    ig_url = "https://www.instagram.com/diffbrandqa/"
    custom_url = "https://nextdoor.com/pages/diffbrand-qa/"

    brand_brief_page.open_contact_info_modal()
    brand_brief_page.add_social_network("Instagram", ig_url)
    brand_brief_page.add_social_network("Google", LONG_GOOGLE_MAPS_URL)
    brand_brief_page.add_social_network(
        "Other", custom_url, other_name="Nextdoor QA"
    )
    brand_brief_page.save_contact_info()

    brand_brief_page.open(auth_session.landing_url)
    links = brand_brief_page.social_presence_links()
    hrefs = {item["href"] for item in links}
    assert ig_url in hrefs
    assert LONG_GOOGLE_MAPS_URL in hrefs
    assert custom_url in hrefs


@pytest.mark.e2e
@pytest.mark.critical
@pytest.mark.mutating
def test_points_of_contact_crud_and_primary_toggle(
    brand_brief_page: BrandBriefPage,
    contact_info_backup: ContactInfoSnapshot,
    auth_session: AuthSession,
) -> None:
    """Adding a Primary Point of Contact creates card, persists, and toggles Primary."""
    poc_name = "Jordan QA Reed"
    poc_email = "jordan.qa@diffbrand-example.com"
    poc_phone = "7353892738"

    brand_brief_page.open_contact_info_modal()
    brand_brief_page.add_point_of_contact(
        poc_name,
        poc_email,
        phone=poc_phone,
        is_primary=True,
    )
    expect(
        brand_brief_page.page.get_by_role("alert").filter(has_text="Contact Added")
    ).to_be_visible(timeout=5_000)
    brand_brief_page.save_contact_info()

    brand_brief_page.open(auth_session.landing_url)
    poc_text = brand_brief_page.points_of_contact_card_text()
    assert poc_name in poc_text
    assert poc_email in poc_text
    assert poc_phone in poc_text

    # Verify in modal that only the newly marked contact has Primary checked.
    brand_brief_page.open_contact_info_modal()
    pocs = brand_brief_page.get_points_of_contact()
    primary_matches = [p for p in pocs if p.is_primary]
    assert len(primary_matches) == 1
    assert primary_matches[0].email == poc_email
    brand_brief_page.cancel_contact_info()


# ---------------------------------------------------------------------------
# Negative & Validation Cases
# ---------------------------------------------------------------------------


@pytest.mark.regression
def test_empty_business_name_blocks_save(
    brand_brief_page: BrandBriefPage,
    page: Page,
) -> None:
    """Clearing required Business Name blocks Save via native constraint validation."""
    patch_requests: list[str] = []
    page.on(
        "request",
        lambda req: patch_requests.append(req.url)
        if "/rest/v1/brands" in req.url and req.method == "PATCH"
        else None,
    )

    brand_brief_page.open_contact_info_modal()
    brand_brief_page.fill_basic_fields(business_name="")
    brand_brief_page.safe_click(brand_brief_page.save_button)

    expect(brand_brief_page.dialog).to_be_visible()
    validation_msg = brand_brief_page.business_name_input.evaluate(
        "el => el.validationMessage"
    )
    assert validation_msg.strip() != ""
    assert patch_requests == []
    brand_brief_page.cancel_contact_info()


@pytest.mark.regression
@pytest.mark.parametrize(
    "invalid_url",
    [
        pytest.param("biscuitlove", id="missing-tld"),
        pytest.param("http://", id="scheme-only"),
        pytest.param("space in domain", id="embedded-whitespace"),
    ],
)
def test_invalid_website_url_rejected(
    brand_brief_page: BrandBriefPage,
    invalid_url: str,
) -> None:
    """Malformed Website URL displays Invalid Website URL toast and blocks save."""
    brand_brief_page.open_contact_info_modal()
    brand_brief_page.fill_basic_fields(website_url=invalid_url)
    brand_brief_page.safe_click(brand_brief_page.save_button)

    expect(brand_brief_page.dialog).to_be_visible()
    expect(
        brand_brief_page.page.get_by_role("alert").filter(
            has_text="Invalid Website URL"
        )
    ).to_be_visible(timeout=5_000)
    brand_brief_page.cancel_contact_info()


@pytest.mark.regression
@pytest.mark.parametrize(
    "invalid_email",
    [
        pytest.param("jamesclark", id="missing-at-and-domain"),
        pytest.param("user@", id="missing-domain"),
        pytest.param("@domain.com", id="missing-local-part"),
    ],
)
def test_point_of_contact_invalid_email_rejected(
    brand_brief_page: BrandBriefPage,
    invalid_email: str,
) -> None:
    """Point of Contact subform rejects malformed email addresses inline."""
    brand_brief_page.open_contact_info_modal()
    before_count = len(brand_brief_page.get_points_of_contact())

    brand_brief_page.add_point_of_contact(
        "James Clark",
        invalid_email,
        expect_added=False,
    )
    expect(
        brand_brief_page.poc_region.get_by_text(
            "Please enter a valid email address.", exact=True
        )
    ).to_be_visible(timeout=5_000)
    assert len(brand_brief_page.get_points_of_contact()) == before_count
    brand_brief_page.cancel_contact_info()


@pytest.mark.regression
@pytest.mark.parametrize(
    ("name", "email"),
    [
        pytest.param("", "valid@example.com", id="empty-contact-name"),
        pytest.param("Valid Name", "", id="empty-contact-email"),
    ],
)
def test_point_of_contact_missing_required_fields_blocked(
    brand_brief_page: BrandBriefPage,
    name: str,
    email: str,
) -> None:
    """Point of Contact cannot be added when Contact Name or Email is blank."""
    brand_brief_page.open_contact_info_modal()
    before_count = len(brand_brief_page.get_points_of_contact())

    brand_brief_page.add_point_of_contact(name, email, expect_added=False)
    assert len(brand_brief_page.get_points_of_contact()) == before_count
    brand_brief_page.cancel_contact_info()


@pytest.mark.regression
def test_cancel_discards_unsaved_contact_changes(
    brand_brief_page: BrandBriefPage,
) -> None:
    """Clicking Cancel discards edits to basic fields, social rows, and contacts."""
    original_biz = brand_brief_page.read_card_field("Business Name")

    brand_brief_page.open_contact_info_modal()
    original_social_count = len(brand_brief_page.get_social_networks())
    original_poc_count = len(brand_brief_page.get_points_of_contact())

    brand_brief_page.fill_basic_fields(
        business_name="Unsaved Temporary Name",
        short_name="UNSAVED",
    )
    brand_brief_page.add_social_network("Instagram", "https://instagram.com/unsaved")
    brand_brief_page.add_point_of_contact("Unsaved User", "unsaved@example.com")
    brand_brief_page.cancel_contact_info()

    assert brand_brief_page.read_card_field("Business Name") == original_biz

    brand_brief_page.open_contact_info_modal()
    assert brand_brief_page.business_name_input.input_value() == original_biz
    assert len(brand_brief_page.get_social_networks()) == original_social_count
    assert len(brand_brief_page.get_points_of_contact()) == original_poc_count
    brand_brief_page.cancel_contact_info()


# ---------------------------------------------------------------------------
# Boundary, Edge Cases & Security
# ---------------------------------------------------------------------------


@pytest.mark.edge_case
@pytest.mark.mutating
@pytest.mark.parametrize(
    "candidate_name",
    [
        pytest.param("A", id="min-1-char"),
        pytest.param("B" * 255, id="max-255-chars"),
    ],
)
def test_business_name_length_boundaries(
    brand_brief_page: BrandBriefPage,
    contact_info_backup: ContactInfoSnapshot,
    candidate_name: str,
) -> None:
    """Business Name accepts 1-char minimum and 255-char boundary without layout failure."""
    brand_brief_page.open_contact_info_modal()
    brand_brief_page.fill_basic_fields(business_name=candidate_name)
    brand_brief_page.save_contact_info()
    assert brand_brief_page.read_card_field("Business Name") == candidate_name


@pytest.mark.edge_case
@pytest.mark.mutating
def test_unicode_emoji_and_special_chars_persist(
    brand_brief_page: BrandBriefPage,
    contact_info_backup: ContactInfoSnapshot,
    auth_session: AuthSession,
) -> None:
    """Unicode, emoji, and special characters save and survive page reload intact."""
    unicode_name = "Café & Bistro — 東京 🎨"
    unicode_address = "123 Rue de l'Étoile, Zürich 8001"
    unicode_hours = "Mon–Sat • 08:00–20:00 (CET)"

    brand_brief_page.open_contact_info_modal()
    brand_brief_page.fill_basic_fields(
        business_name=unicode_name,
        address=unicode_address,
        hours=unicode_hours,
    )
    brand_brief_page.save_contact_info()

    brand_brief_page.open(auth_session.landing_url)
    assert brand_brief_page.read_card_field("Business Name") == unicode_name
    assert brand_brief_page.read_card_field("Address") == unicode_address
    assert brand_brief_page.read_card_field("Hours") == unicode_hours


@pytest.mark.edge_case
def test_escape_key_closes_modal_without_saving(
    brand_brief_page: BrandBriefPage,
    page: Page,
) -> None:
    """Pressing Escape closes the modal cleanly without persisting dirty changes."""
    original_biz = brand_brief_page.read_card_field("Business Name")

    brand_brief_page.open_contact_info_modal()
    brand_brief_page.fill_basic_fields(business_name="Escape Discarded Name")
    page.keyboard.press("Escape")

    expect(brand_brief_page.dialog).to_be_hidden(timeout=10_000)
    assert brand_brief_page.read_card_field("Business Name") == original_biz


@pytest.mark.security
@pytest.mark.mutating
def test_xss_and_sqli_payloads_sanitized_in_contact_fields(
    brand_brief_page: BrandBriefPage,
    contact_info_backup: ContactInfoSnapshot,
    auth_session: AuthSession,
    page: Page,
) -> None:
    """XSS and SQLi strings persist safely as inert text without script execution."""
    dialogs_triggered: list[str] = []
    page.on("dialog", lambda d: (dialogs_triggered.append(d.message), d.dismiss()))

    xss_name = "<script>window.__xssExecuted=true</script>SafeBrand"
    sqli_address = "100 Main St'; DROP TABLE brands; --"
    xss_hours = "<img src=x onerror=\"window.__xssImg=true\"> 9-5"

    brand_brief_page.open_contact_info_modal()
    brand_brief_page.fill_basic_fields(
        business_name=xss_name,
        address=sqli_address,
        hours=xss_hours,
    )
    brand_brief_page.save_contact_info()

    brand_brief_page.open(auth_session.landing_url)
    assert page.evaluate("() => Boolean(window.__xssExecuted || window.__xssImg)") is False
    assert dialogs_triggered == []
    assert brand_brief_page.read_card_field("Business Name") == xss_name
    assert brand_brief_page.read_card_field("Address") == sqli_address


# ---------------------------------------------------------------------------
# Non-Functional: Accessibility & Keyboard Navigation
# ---------------------------------------------------------------------------


@pytest.mark.security
def test_website_url_blocks_javascript_protocol(
    brand_brief_page: BrandBriefPage,
) -> None:
    """Website URL must reject javascript: protocol payloads."""
    brand_brief_page.open_contact_info_modal()
    brand_brief_page.fill_basic_fields(website_url="javascript:alert(1)")
    brand_brief_page.safe_click(brand_brief_page.save_button)

    expect(brand_brief_page.dialog).to_be_visible()
    expect(
        brand_brief_page.page.get_by_role("alert").filter(
            has_text="Invalid Website URL"
        )
    ).to_be_visible(timeout=5_000)
    brand_brief_page.cancel_contact_info()


@pytest.mark.regression
@pytest.mark.mutating
def test_country_change_clears_stale_state_and_city(
    brand_brief_page: BrandBriefPage,
    contact_info_backup: ContactInfoSnapshot,
    auth_session: AuthSession,
) -> None:
    """Changing Country and saving drops stale State/City from the previous country."""
    brand_brief_page.open_contact_info_modal()
    brand_brief_page.select_country("United States")
    brand_brief_page.save_contact_info()

    brand_brief_page.open(auth_session.landing_url)
    assert brand_brief_page.read_card_field("Country") == "United States"
    card_text = brand_brief_page.contact_info_card.inner_text()
    assert "Maharashtra" not in card_text
    assert "Mumbai" not in card_text


@pytest.mark.regression
def test_poc_rejects_non_numeric_phone_and_duplicate_email(
    brand_brief_page: BrandBriefPage,
) -> None:
    """Points of Contact must reject alphabetic phone numbers and duplicate emails."""
    brand_brief_page.open_contact_info_modal()
    existing = brand_brief_page.get_points_of_contact()
    before_count = len(existing)

    brand_brief_page.add_point_of_contact(
        "Alpha Phone",
        "alpha.phone@example.com",
        phone="abcdefghij",
        expect_added=False,
    )
    assert len(brand_brief_page.get_points_of_contact()) == before_count

    if existing:
        brand_brief_page.add_point_of_contact(
            "Duplicate Contact",
            existing[0].email,
            expect_added=False,
        )
        assert len(brand_brief_page.get_points_of_contact()) == before_count

    brand_brief_page.cancel_contact_info()


@pytest.mark.accessibility
def test_contact_modal_accessibility_roles_and_keyboard_navigation(
    brand_brief_page: BrandBriefPage,
    page: Page,
) -> None:
    """Modal exposes proper ARIA dialog, labeled controls, required attr, and Tab order."""
    brand_brief_page.open_contact_info_modal()

    expect(brand_brief_page.dialog).to_have_attribute("role", "dialog")
    assert brand_brief_page.business_name_input.evaluate("el => el.required") is True

    brand_brief_page.business_name_input.focus()
    expect(brand_brief_page.business_name_input).to_be_focused()
    page.keyboard.press("Tab")
    expect(brand_brief_page.short_name_input).to_be_focused()
    page.keyboard.press("Tab")
    expect(brand_brief_page.website_url_input).to_be_focused()

    page.keyboard.press("Escape")
    expect(brand_brief_page.dialog).to_be_hidden(timeout=10_000)

