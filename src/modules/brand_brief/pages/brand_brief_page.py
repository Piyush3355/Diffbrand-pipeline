"""Page Object Model for the Brand Brief workspace and Contact Information modal."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from playwright.sync_api import (
    Locator,
    Page,
    TimeoutError as PlaywrightTimeoutError,
    expect,
)

from src.core.base_page import BasePage


@dataclass(frozen=True, slots=True)
class SocialNetworkEntry:
    """Represents a single social network row in the Contact Information modal."""

    platform: str
    url: str
    other_name: str = ""


@dataclass(frozen=True, slots=True)
class PointOfContactEntry:
    """Represents a saved Point of Contact item."""

    name: str
    email: str
    phone: str = ""
    is_primary: bool = False


@dataclass(frozen=True, slots=True)
class ContactInfoSnapshot:
    """Complete pre-test snapshot used to restore Contact Information state."""

    business_name: str
    short_name: str
    website_url: str
    headquarters_address: str
    country: str
    state: str
    city: str
    zip_code: str
    hours_of_operation: str
    social_networks: tuple[SocialNetworkEntry, ...] = field(default_factory=tuple)
    points_of_contact: tuple[PointOfContactEntry, ...] = field(default_factory=tuple)


@dataclass(frozen=True, slots=True)
class BusinessProfileSnapshot:
    """Complete pre-test snapshot used to restore Business Profile state."""

    annual_revenue: str
    employee_count: str
    year_founded: str
    current_client_count: str
    average_contract_value: str
    average_customer_ltv: str
    operational_notes_text: str
    operational_notes_html: str
    markdown_enabled: bool


@dataclass(frozen=True, slots=True)
class CompetitorEntry:
    """Represents a competitor block in the Industry modal (Monitor untouched)."""

    name: str
    website: str
    additional_info: str = ""
    tags: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True, slots=True)
class IndustrySnapshot:
    """Complete pre-test snapshot used to restore Industry & Competitors state."""

    industry_label: str
    industry_other_description: str
    industry_news_text: str
    markdown_enabled: bool
    competitors: tuple[CompetitorEntry, ...] = field(default_factory=tuple)


@dataclass(frozen=True, slots=True)
class CustomersSnapshot:
    """Complete pre-test snapshot used to restore Customers (TAM/SAM/SOM) state."""

    current_engagement_model: str
    tam: str
    sam: str
    som: str


@dataclass(frozen=True, slots=True)
class SuccessSnapshot:
    """Complete pre-test snapshot used to restore Success state."""

    editors: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class SwotSnapshot:
    """Complete pre-test snapshot used to restore SWOT Analysis state."""

    strengths: tuple[str, ...]
    weaknesses: tuple[str, ...]
    opportunities: tuple[str, ...]
    threats: tuple[str, ...]
    bottom_editors: tuple[str, ...]


class BrandBriefPage(BasePage):
    """Encapsulates Brand Brief read views and Contact Information editing."""

    PATH = "/brand-brief"

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    @property
    def heading(self) -> Locator:
        return self.page.get_by_role("heading", name="Brand Brief", exact=True)

    @property
    def edit_contact_info_button(self) -> Locator:
        return self.page.get_by_role(
            "button", name="Edit contact information", exact=True
        )

    @property
    def contact_info_card(self) -> Locator:
        return self.page.locator("main > div > div").filter(
            has=self.page.get_by_role("heading", name="Contact Information", exact=True)
        ).first

    @property
    def dialog(self) -> Locator:
        return self.page.get_by_role("dialog").last

    @property
    def business_name_input(self) -> Locator:
        return self.dialog.get_by_role("textbox", name="Business Name", exact=True)

    @property
    def short_name_input(self) -> Locator:
        return self.dialog.get_by_role(
            "textbox", name="Short Name (Brand Name)", exact=True
        )

    @property
    def website_url_input(self) -> Locator:
        return self.dialog.get_by_role("textbox", name="Website URL", exact=True)

    @property
    def headquarters_address_input(self) -> Locator:
        return self.dialog.get_by_role(
            "textbox", name="Headquarters Address", exact=True
        )

    @property
    def country_input(self) -> Locator:
        return self.dialog.get_by_placeholder("Select country")

    @property
    def state_input(self) -> Locator:
        return self._field_container("State / Province").locator("input").first

    @property
    def city_input(self) -> Locator:
        return self._field_container("City").locator("input").first

    @property
    def zip_code_input(self) -> Locator:
        return self.dialog.get_by_role("textbox", name="ZIP / Postal Code", exact=True)

    @property
    def hours_input(self) -> Locator:
        return self.dialog.get_by_role(
            "textbox", name="Days & Hours of Operation", exact=True
        )

    @property
    def social_region(self) -> Locator:
        return self.dialog.get_by_role("region", name="Social networks")

    @property
    def add_network_button(self) -> Locator:
        return self.social_region.get_by_role("button", name="Add Network", exact=True)

    @property
    def poc_region(self) -> Locator:
        return self.dialog.get_by_role("region", name="Points of contact")

    @property
    def contact_name_input(self) -> Locator:
        return self.poc_region.get_by_role("textbox", name="Contact Name", exact=True)

    @property
    def contact_email_input(self) -> Locator:
        return self.poc_region.get_by_role("textbox", name="Contact Email", exact=True)

    @property
    def contact_phone_input(self) -> Locator:
        return self.poc_region.get_by_role("textbox", name="Contact Phone", exact=True)

    @property
    def primary_contact_checkbox(self) -> Locator:
        return self.poc_region.get_by_role(
            "checkbox", name="Primary Contact", exact=True
        )

    @property
    def add_contact_button(self) -> Locator:
        return self.poc_region.get_by_role("button", name="Add Contact", exact=True)

    @property
    def cancel_button(self) -> Locator:
        return self.dialog.get_by_role("button", name="Cancel", exact=True)

    @property
    def save_button(self) -> Locator:
        return self.dialog.get_by_role("button", name="Save", exact=True)

    @property
    def sidebar_brand_button(self) -> Locator:
        return self.page.locator("[data-sidebar-logo='true'] + div button").first

    def open(self, landing_url: str) -> None:
        self.goto_workspace_path(self.PATH, landing_url)
        expect(self.heading).to_be_visible(timeout=20_000)
        expect(self.edit_contact_info_button).to_be_visible(timeout=20_000)
        expect(
            self.contact_info_card.get_by_text("Business Name", exact=True)
        ).to_be_visible(timeout=20_000)
        try:
            self.page.wait_for_load_state("networkidle", timeout=4_000)
        except PlaywrightTimeoutError:
            pass
        self.assert_ui_healthy()

    def open_contact_info_modal(self) -> None:
        for attempt in range(2):
            self.safe_click(self.edit_contact_info_button)
            expect(self.dialog).to_be_visible(timeout=15_000)
            expect(self.business_name_input).to_be_visible(timeout=15_000)
            # Allow async country/state/city metadata fetch to settle so controls do not detach.
            self.page.wait_for_timeout(800)
            if self.dialog.is_visible():
                break
            if attempt == 1:
                raise AssertionError(
                    "Contact Information modal closed unexpectedly during hydration"
                )
        expect(self.save_button).to_be_enabled(timeout=10_000)
        self.assert_ui_healthy()

    def _field_container(self, label_text: str) -> Locator:
        return self.dialog.locator("div").filter(
            has=self.page.locator("label, div, span").filter(
                has_text=re.compile(rf"^{re.escape(label_text)}$")
            )
        ).last

    def read_card_field(self, label: str) -> str:
        """Read a key/value field displayed on the Contact Information summary card."""
        row = self.contact_info_card.locator("div").filter(
            has=self.page.get_by_text(label, exact=True)
        ).last
        value_locator = row.locator("> *:nth-child(2)").first
        expect(value_locator).to_be_visible(timeout=10_000)
        return value_locator.inner_text().strip()

    def social_presence_links(self) -> list[dict[str, str]]:
        """Return href and text for every rendered link in Social Presence."""
        section = self.contact_info_card.locator("div").filter(
            has=self.page.get_by_role("heading", name="Social Presence", exact=True)
        ).last
        links = section.locator("a")
        return [
            {
                "href": links.nth(i).get_attribute("href") or "",
                "text": links.nth(i).inner_text().strip(),
            }
            for i in range(links.count())
        ]

    def points_of_contact_card_text(self) -> str:
        section = self.contact_info_card.locator("div").filter(
            has=self.page.get_by_role("heading", name="Points of Contact", exact=True)
        ).last
        return section.inner_text().strip()

    def get_social_networks(self) -> list[SocialNetworkEntry]:
        """Extract all social network entries currently populated in the modal."""
        combos = self.social_region.locator("button[role='combobox']")
        urls = self.social_region.get_by_role(
            "textbox", name="Social network URL", exact=True
        )
        entries: list[SocialNetworkEntry] = []
        count = combos.count()
        for idx in range(count):
            platform = combos.nth(idx).inner_text().strip()
            url = urls.nth(idx).input_value()
            other_name = ""
            if platform == "Other":
                row_container = combos.nth(idx).locator(
                    "xpath=ancestor::div[contains(., 'Platform Name (Other)')][1]"
                )
                other_box = row_container.get_by_role(
                    "textbox", name="Platform name", exact=True
                )
                if other_box.count() > 0:
                    other_name = other_box.first.input_value()
            entries.append(
                SocialNetworkEntry(platform=platform, url=url, other_name=other_name)
            )
        return entries

    def _set_social_network_row(
        self,
        index: int,
        platform: str,
        url: str,
        *,
        other_name: str = "",
    ) -> None:
        combo = self.social_region.locator("button[role='combobox']").nth(index)
        combo.scroll_into_view_if_needed()
        if platform and platform != "Select platform":
            combo.click()
            option = self.page.get_by_role("option", name=platform, exact=True).last
            expect(option).to_be_visible(timeout=5_000)
            option.click()

        url_input = self.social_region.get_by_role(
            "textbox", name="Social network URL", exact=True
        ).nth(index)
        self.safe_fill(url_input, url)

        if platform == "Other" and other_name:
            row_container = combo.locator(
                "xpath=ancestor::div[contains(., 'Platform Name (Other)')][1]"
            )
            other_input = row_container.get_by_role(
                "textbox", name="Platform name", exact=True
            ).first
            self.safe_fill(other_input, other_name)

    def add_social_network(
        self,
        platform: str,
        url: str,
        *,
        other_name: str = "",
    ) -> None:
        """Append a social network row and configure platform, URL, and optional label."""
        before = self.social_region.locator("button[role='combobox']").count()
        self.add_network_button.scroll_into_view_if_needed()
        self.safe_click(self.add_network_button)
        expect(self.social_region.locator("button[role='combobox']")).to_have_count(
            before + 1
        )
        self._set_social_network_row(
            before,
            platform,
            url,
            other_name=other_name,
        )

    def remove_social_network(self, index: int) -> None:
        remove_buttons = self.social_region.get_by_role(
            "button", name="Remove network", exact=True
        )
        before = remove_buttons.count()
        remove_buttons.nth(index).scroll_into_view_if_needed()
        self.safe_click(remove_buttons.nth(index))
        if before > 1:
            expect(remove_buttons).to_have_count(before - 1)

    def clear_social_networks(self) -> None:
        """Remove extra social rows; note UI keeps 1 empty template row when <= 1."""
        remove_buttons = self.social_region.get_by_role(
            "button", name="Remove network", exact=True
        )
        while remove_buttons.count() > 1:
            self.remove_social_network(remove_buttons.count() - 1)
        if remove_buttons.count() == 1:
            self.remove_social_network(0)

    def _poc_item_rows(self) -> Locator:
        # Saved contact cards live inside the list container below the Add Contact form.
        return self.poc_region.locator("button:has(svg.lucide-x)")

    def get_points_of_contact(self) -> list[PointOfContactEntry]:
        """Extract all saved Point of Contact cards currently in the modal."""
        remove_buttons = self._poc_item_rows()
        entries: list[PointOfContactEntry] = []
        for idx in range(remove_buttons.count()):
            card = remove_buttons.nth(idx).locator("xpath=..")
            lines = [
                line.strip()
                for line in card.inner_text().splitlines()
                if line.strip()
            ]
            is_primary = "Primary" in lines
            cleaned = [line for line in lines if line != "Primary"]
            name = cleaned[0] if len(cleaned) >= 1 else ""
            email = ""
            phone = ""
            for token in cleaned[1:]:
                if "@" in token:
                    email = token
                else:
                    phone = token
            entries.append(
                PointOfContactEntry(
                    name=name,
                    email=email,
                    phone=phone,
                    is_primary=is_primary,
                )
            )
        return entries

    def add_point_of_contact(
        self,
        name: str,
        email: str,
        *,
        phone: str = "",
        is_primary: bool = False,
        expect_added: bool = True,
    ) -> None:
        """Fill the Point of Contact subform and click Add Contact."""
        self.contact_name_input.scroll_into_view_if_needed()
        self.safe_fill(self.contact_name_input, name)
        self.safe_fill(self.contact_email_input, email)
        self.safe_fill(self.contact_phone_input, phone)

        checkbox = self.primary_contact_checkbox
        if checkbox.is_checked() != is_primary:
            checkbox.click()

        before = self._poc_item_rows().count()
        self.safe_click(self.add_contact_button)
        if expect_added:
            expect(self._poc_item_rows()).to_have_count(before + 1, timeout=10_000)

    def remove_point_of_contact(self, index: int) -> None:
        buttons = self._poc_item_rows()
        before = buttons.count()
        buttons.nth(index).scroll_into_view_if_needed()
        self.safe_click(buttons.nth(index))
        expect(buttons).to_have_count(before - 1)

    def clear_points_of_contact(self) -> None:
        buttons = self._poc_item_rows()
        while buttons.count() > 0:
            self.remove_point_of_contact(buttons.count() - 1)

    def select_country(self, country_query: str) -> None:
        """Select a country from the searchable Country dropdown."""
        self.country_input.scroll_into_view_if_needed()
        self.country_input.click()
        self.country_input.fill(country_query)
        container = self._field_container("Country")
        option = container.get_by_text(
            re.compile(rf"(?:^|\s){re.escape(country_query)}$", re.IGNORECASE)
        ).last
        expect(option).to_be_visible(timeout=10_000)
        option.click()

    def select_state(self, state_query: str) -> None:
        """Select a State / Province once Country is chosen."""
        self.state_input.scroll_into_view_if_needed()
        self.state_input.click()
        self.state_input.fill(state_query)
        container = self._field_container("State / Province")
        option = container.get_by_text(
            re.compile(rf"^{re.escape(state_query)}$", re.IGNORECASE)
        ).last
        expect(option).to_be_visible(timeout=10_000)
        option.click()

    def select_city(self, city_query: str) -> None:
        """Select a City once State is chosen."""
        self.city_input.scroll_into_view_if_needed()
        self.city_input.click()
        self.city_input.fill(city_query)
        container = self._field_container("City")
        option = container.get_by_text(
            re.compile(rf"^{re.escape(city_query)}$", re.IGNORECASE)
        ).last
        expect(option).to_be_visible(timeout=10_000)
        option.click()

    def fill_basic_fields(
        self,
        *,
        business_name: str | None = None,
        short_name: str | None = None,
        website_url: str | None = None,
        address: str | None = None,
        zip_code: str | None = None,
        hours: str | None = None,
    ) -> None:
        if business_name is not None:
            self.safe_fill(self.business_name_input, business_name)
        if short_name is not None:
            self.safe_fill(self.short_name_input, short_name)
        if website_url is not None:
            self.safe_fill(self.website_url_input, website_url)
        if address is not None:
            self.safe_fill(self.headquarters_address_input, address)
        if zip_code is not None:
            self.safe_fill(self.zip_code_input, zip_code)
        if hours is not None:
            self.safe_fill(self.hours_input, hours)

    def snapshot_contact_info(self) -> ContactInfoSnapshot:
        """Capture the live Contact Information state inside the modal."""
        self.open_contact_info_modal()
        try:
            return ContactInfoSnapshot(
                business_name=self.business_name_input.input_value(),
                short_name=self.short_name_input.input_value(),
                website_url=self.website_url_input.input_value(),
                headquarters_address=self.headquarters_address_input.input_value(),
                country=self.country_input.input_value(),
                state=self.state_input.input_value(),
                city=self.city_input.input_value(),
                zip_code=self.zip_code_input.input_value(),
                hours_of_operation=self.hours_input.input_value(),
                social_networks=tuple(self.get_social_networks()),
                points_of_contact=tuple(self.get_points_of_contact()),
            )
        finally:
            if self.dialog.is_visible():
                self.cancel_contact_info()

    def restore_contact_info(self, snapshot: ContactInfoSnapshot) -> None:
        """Restore Contact Information exactly to a previously captured snapshot."""
        self.open_contact_info_modal()
        self.fill_basic_fields(
            business_name=snapshot.business_name,
            short_name=snapshot.short_name,
            website_url=snapshot.website_url,
            address=snapshot.headquarters_address,
            zip_code=snapshot.zip_code,
            hours=snapshot.hours_of_operation,
        )

        # Strip flag emoji prefix if present when restoring Country.
        clean_country = re.sub(r"^[^\w]+", "", snapshot.country).strip()
        if clean_country and self.country_input.input_value() != snapshot.country:
            self.select_country(clean_country)
        if snapshot.state and self.state_input.input_value() != snapshot.state:
            self.select_state(snapshot.state)
        if snapshot.city and self.city_input.input_value() != snapshot.city:
            self.select_city(snapshot.city)

        self.clear_social_networks()
        for idx, entry in enumerate(snapshot.social_networks):
            if idx == 0 and self.social_region.locator("button[role='combobox']").count() == 1:
                self._set_social_network_row(
                    0,
                    entry.platform,
                    entry.url,
                    other_name=entry.other_name,
                )
            else:
                self.add_social_network(
                    entry.platform,
                    entry.url,
                    other_name=entry.other_name,
                )

        self.clear_points_of_contact()
        for contact in snapshot.points_of_contact:
            self.add_point_of_contact(
                contact.name,
                contact.email,
                phone=contact.phone,
                is_primary=contact.is_primary,
            )

        self.save_contact_info()

    def dismiss_notifications(self) -> None:
        """Close bottom-right Mantine notifications so they do not intercept modal buttons."""
        close_buttons = self.page.locator(
            ".mantine-Notifications-root [role='alert'] button"
        )
        while close_buttons.count() > 0:
            try:
                close_buttons.first.click(timeout=2_000)
            except Exception:
                break

    def save_contact_info(self) -> None:
        """Click Save, assert backend PATCH 2xx, and wait for modal close + toast."""
        self.dismiss_notifications()
        self.save_button.scroll_into_view_if_needed()
        with self.page.expect_response(
            lambda resp: "/rest/v1/brands" in resp.url
            and resp.request.method == "PATCH",
            timeout=30_000,
        ) as resp_info:
            self.safe_click(self.save_button)
        self.assert_response_ok(resp_info.value)
        expect(self.dialog).to_be_hidden(timeout=15_000)
        expect(
            self.page.get_by_role("alert").filter(
                has_text="Contact Information Updated"
            )
        ).to_be_visible(timeout=10_000)
        self.assert_ui_healthy()

    def cancel_contact_info(self) -> None:
        self.dismiss_notifications()
        self.cancel_button.scroll_into_view_if_needed()
        self.safe_click(self.cancel_button)
        expect(self.dialog).to_be_hidden(timeout=10_000)
        self.assert_ui_healthy()

    def visible_toast_texts(self) -> list[str]:
        alerts = self.page.locator(
            "[role='alert'], .mantine-Notification-root, [data-sonner-toast]"
        )
        return [
            alerts.nth(i).inner_text().strip()
            for i in range(alerts.count())
            if alerts.nth(i).is_visible()
        ]

    # -----------------------------------------------------------------------
    # Business Profile Section & Modal
    # -----------------------------------------------------------------------

    @property
    def business_profile_card(self) -> Locator:
        return self.page.locator("main > div > div").filter(
            has=self.page.get_by_role("heading", name="Business Profile", exact=True)
        ).first

    @property
    def edit_business_profile_button(self) -> Locator:
        return self.business_profile_card.locator(
            "button:has(svg.lucide-square-pen)"
        ).first

    @property
    def manage_branded_keywords_button(self) -> Locator:
        return self.business_profile_card.get_by_role(
            "button", name="Manage", exact=True
        )

    @property
    def annual_revenue_input(self) -> Locator:
        return self.dialog.get_by_role("textbox", name="Annual Revenue", exact=True)

    @property
    def employee_count_input(self) -> Locator:
        return self.dialog.get_by_role("spinbutton", name="Employee Count", exact=True)

    @property
    def year_founded_input(self) -> Locator:
        return self.dialog.get_by_role("spinbutton", name="Year Founded", exact=True)

    @property
    def current_client_count_input(self) -> Locator:
        return self.dialog.get_by_role(
            "spinbutton", name="Current Client Count", exact=True
        )

    @property
    def avg_contract_value_input(self) -> Locator:
        return self.dialog.get_by_role(
            "textbox", name="Average Contract Value", exact=True
        )

    @property
    def avg_customer_ltv_input(self) -> Locator:
        return self.dialog.get_by_role(
            "textbox", name="Average Customer Lifetime Value", exact=True
        )

    @property
    def markets_input(self) -> Locator:
        return self.dialog.get_by_role("combobox", name="Markets", exact=True)

    @property
    def add_keywords_input(self) -> Locator:
        return self.dialog.get_by_role("textbox", name="Add Keywords", exact=True)

    @property
    def use_brand_markets_switch(self) -> Locator:
        return self.dialog.get_by_role("switch").first

    @property
    def bp_markdown_checkbox(self) -> Locator:
        return self.dialog.locator(
            "input[type='checkbox']:not([role='switch'])"
        ).first

    @property
    def operational_notes_editor(self) -> Locator:
        return self.dialog.locator("[contenteditable='true']").last

    def open_business_profile_modal(self) -> None:
        self.edit_business_profile_button.scroll_into_view_if_needed()
        for attempt in range(2):
            self.safe_click(self.edit_business_profile_button)
            expect(self.dialog).to_be_visible(timeout=15_000)
            expect(self.annual_revenue_input).to_be_visible(timeout=15_000)
            self.page.wait_for_timeout(600)
            if self.dialog.is_visible():
                break
            if attempt == 1:
                raise AssertionError(
                    "Business Profile modal closed unexpectedly during hydration"
                )
        expect(self.save_button).to_be_enabled(timeout=10_000)
        self.assert_ui_healthy()

    def read_business_profile_card_text(self) -> str:
        expect(self.business_profile_card).to_be_visible(timeout=10_000)
        return self.business_profile_card.inner_text().strip()

    def fill_business_profile_fields(
        self,
        *,
        annual_revenue: str | None = None,
        employee_count: str | None = None,
        year_founded: str | None = None,
        current_client_count: str | None = None,
        avg_contract_value: str | None = None,
        avg_customer_ltv: str | None = None,
        operational_notes: str | None = None,
    ) -> None:
        if annual_revenue is not None:
            self.safe_fill(self.annual_revenue_input, annual_revenue)
        if employee_count is not None:
            self.safe_fill(self.employee_count_input, employee_count)
        if year_founded is not None:
            self.safe_fill(self.year_founded_input, year_founded)
        if current_client_count is not None:
            self.safe_fill(self.current_client_count_input, current_client_count)
        if avg_contract_value is not None:
            self.safe_fill(self.avg_contract_value_input, avg_contract_value)
        if avg_customer_ltv is not None:
            self.safe_fill(self.avg_customer_ltv_input, avg_customer_ltv)
        if operational_notes is not None:
            editor = self.operational_notes_editor
            editor.scroll_into_view_if_needed()
            expect(editor).to_be_visible(timeout=10_000)
            editor.click()
            self.page.keyboard.press("Control+a")
            if operational_notes == "":
                self.page.keyboard.press("Backspace")
            else:
                editor.fill(operational_notes)
            self.assert_ui_healthy()

    def select_market(self, query: str) -> None:
        """Search and add a market chip in Business Profile Markets."""
        self.markets_input.scroll_into_view_if_needed()
        self.markets_input.click()
        self.markets_input.fill(query)
        option = self.page.locator(
            "[role='option'], [data-combobox-option='true']"
        ).filter(has_text=re.compile(re.escape(query), re.IGNORECASE)).first
        expect(option).to_be_visible(timeout=10_000)
        option.click()

    def remove_market_chip(self, label: str) -> None:
        """Remove a selected market badge inside the Markets field."""
        chip = self.dialog.locator("span, div").filter(
            has_text=re.compile(rf"^{re.escape(label)}$")
        ).locator("button").first
        if chip.count() > 0 and chip.is_visible():
            chip.click()

    def click_operational_notes_toolbar(self, title: str) -> None:
        btn = self.dialog.locator(f"button[title='{title}']").first
        btn.scroll_into_view_if_needed()
        self.safe_click(btn)

    def snapshot_business_profile(self) -> BusinessProfileSnapshot:
        """Capture the live Business Profile modal state before mutation."""
        self.open_business_profile_modal()
        try:
            notes_editor = self.operational_notes_editor
            return BusinessProfileSnapshot(
                annual_revenue=self.annual_revenue_input.input_value(),
                employee_count=self.employee_count_input.input_value(),
                year_founded=self.year_founded_input.input_value(),
                current_client_count=self.current_client_count_input.input_value(),
                average_contract_value=self.avg_contract_value_input.input_value(),
                average_customer_ltv=self.avg_customer_ltv_input.input_value(),
                operational_notes_text=notes_editor.inner_text(),
                operational_notes_html=notes_editor.inner_html(),
                markdown_enabled=self.bp_markdown_checkbox.is_checked(),
            )
        finally:
            if self.dialog.is_visible():
                self.cancel_business_profile()

    def restore_business_profile(self, snapshot: BusinessProfileSnapshot) -> None:
        """Restore Business Profile exactly to a previously captured snapshot."""
        self.open_business_profile_modal()
        if self.bp_markdown_checkbox.is_checked() != snapshot.markdown_enabled:
            self.bp_markdown_checkbox.click()

        self.fill_business_profile_fields(
            annual_revenue=snapshot.annual_revenue,
            employee_count=snapshot.employee_count,
            year_founded=snapshot.year_founded,
            current_client_count=snapshot.current_client_count,
            avg_contract_value=snapshot.average_contract_value,
            avg_customer_ltv=snapshot.average_customer_ltv,
        )

        # Restore exact TipTap rich-text HTML via ProseMirror input update when possible.
        editor = self.operational_notes_editor
        editor.scroll_into_view_if_needed()
        editor.click()
        self.page.keyboard.press("Control+a")
        self.page.keyboard.press("Backspace")
        if snapshot.operational_notes_text.strip():
            editor.fill(snapshot.operational_notes_text)

        self.save_business_profile()

    def save_business_profile(self) -> None:
        """Click Save, assert backend 2xx, and wait for modal close + toast."""
        self.dismiss_notifications()
        self.save_button.scroll_into_view_if_needed()
        with self.page.expect_response(
            lambda resp: "/rest/v1/brands" in resp.url
            and resp.request.method == "PATCH",
            timeout=30_000,
        ) as resp_info:
            self.safe_click(self.save_button)
        self.assert_response_ok(resp_info.value)
        expect(self.dialog).to_be_hidden(timeout=15_000)
        expect(
            self.page.get_by_role("alert").filter(
                has_text="Business Profile Saved"
            )
        ).to_be_visible(timeout=10_000)
        self.assert_ui_healthy()

    def cancel_business_profile(self) -> None:
        self.dismiss_notifications()
        self.cancel_button.scroll_into_view_if_needed()
        self.safe_click(self.cancel_button)
        expect(self.dialog).to_be_hidden(timeout=10_000)
        self.assert_ui_healthy()

    # -----------------------------------------------------------------------
    # Industry & Competitors Section & Modal
    # -----------------------------------------------------------------------

    @property
    def industry_card(self) -> Locator:
        return self.page.locator("main > div > div").filter(
            has=self.page.get_by_role("heading", name="Industry", exact=True)
        ).first

    @property
    def edit_industry_button(self) -> Locator:
        return self.industry_card.locator("button:has(svg.lucide-square-pen)").first

    @property
    def industry_read_more_button(self) -> Locator:
        return self.industry_card.get_by_role("button", name="Read more", exact=True)

    @property
    def industry_input(self) -> Locator:
        return self.dialog.get_by_role("textbox", name="Industry", exact=True)

    @property
    def industry_other_input(self) -> Locator:
        return self.dialog.get_by_role(
            "textbox", name="Describe Your Industry (Other)", exact=True
        )

    @property
    def industry_markdown_checkbox(self) -> Locator:
        return self.dialog.locator(
            "input[type='checkbox']:not([role='switch'])"
        ).first

    @property
    def industry_news_editor(self) -> Locator:
        return self.dialog.locator("[contenteditable='true']").last

    @property
    def add_competitor_button(self) -> Locator:
        return self.dialog.get_by_role("button", name="Add Competitor", exact=True)

    @property
    def competitor_name_inputs(self) -> Locator:
        return self.dialog.get_by_role("textbox", name="Competitor Name", exact=True)

    @property
    def competitor_website_inputs(self) -> Locator:
        return self.dialog.get_by_role("textbox", name="Website", exact=True)

    @property
    def competitor_notes_inputs(self) -> Locator:
        return self.dialog.get_by_role(
            "textbox", name="Additional Information", exact=True
        )

    @property
    def competitor_tags_inputs(self) -> Locator:
        return self.dialog.get_by_role("textbox", name="Tags", exact=True)

    @property
    def competitor_remove_buttons(self) -> Locator:
        return self.dialog.locator("button:has(svg.lucide-trash2)")

    @property
    def competitor_monitor_switches(self) -> Locator:
        return self.dialog.get_by_role("switch")

    def open_industry_modal(self) -> None:
        self.edit_industry_button.scroll_into_view_if_needed()
        for attempt in range(2):
            self.safe_click(self.edit_industry_button)
            expect(self.dialog).to_be_visible(timeout=15_000)
            expect(self.industry_input).to_be_visible(timeout=15_000)
            self.page.wait_for_timeout(600)
            if self.dialog.is_visible():
                break
            if attempt == 1:
                raise AssertionError(
                    "Industry modal closed unexpectedly during hydration"
                )
        expect(self.save_button).to_be_enabled(timeout=10_000)
        self.assert_ui_healthy()

    def read_industry_card_text(self) -> str:
        expect(self.industry_card).to_be_visible(timeout=10_000)
        return self.industry_card.inner_text().strip()

    def select_industry(self, search_query: str, *, option_text: str | None = None) -> None:
        """Search and select an industry option from the Industry dropdown."""
        self.industry_input.scroll_into_view_if_needed()
        self.industry_input.click()
        self.industry_input.fill(search_query)
        target = option_text or search_query
        option = self.page.locator(
            "[role='option'], [data-combobox-option='true']"
        ).filter(has_text=re.compile(rf"^{re.escape(target)}$", re.IGNORECASE)).first
        expect(option).to_be_visible(timeout=10_000)
        option.click()

    def fill_industry_news(self, text: str) -> None:
        editor = self.industry_news_editor
        editor.scroll_into_view_if_needed()
        expect(editor).to_be_visible(timeout=10_000)
        editor.click()
        self.page.keyboard.press("Control+a")
        if text == "":
            self.page.keyboard.press("Backspace")
        else:
            editor.fill(text)
        self.assert_ui_healthy()

    def get_competitors(self) -> list[CompetitorEntry]:
        """Extract all populated competitor rows from the Industry modal."""
        count = self.competitor_name_inputs.count()
        entries: list[CompetitorEntry] = []
        for idx in range(count):
            name = self.competitor_name_inputs.nth(idx).input_value()
            website = self.competitor_website_inputs.nth(idx).input_value()
            notes = self.competitor_notes_inputs.nth(idx).input_value()
            # Skip unpopulated empty template row if it's the only blank entry.
            if not name and not website and not notes:
                continue
            row_card = self.competitor_name_inputs.nth(idx).locator(
                "xpath=ancestor::div[contains(., 'Competitor ')][1]"
            )
            tag_pills = row_card.locator("span.mantine-Pill-label, [data-pill='true'] span")
            tags = tuple(
                tag_pills.nth(i).inner_text().strip()
                for i in range(tag_pills.count())
                if tag_pills.nth(i).inner_text().strip()
            )
            entries.append(
                CompetitorEntry(
                    name=name,
                    website=website,
                    additional_info=notes,
                    tags=tags,
                )
            )
        return entries

    def _fill_competitor_row(
        self,
        index: int,
        entry: CompetitorEntry,
    ) -> None:
        name_box = self.competitor_name_inputs.nth(index)
        name_box.scroll_into_view_if_needed()
        self.safe_fill(name_box, entry.name)
        self.safe_fill(self.competitor_website_inputs.nth(index), entry.website)
        self.safe_fill(self.competitor_notes_inputs.nth(index), entry.additional_info)
        for tag in entry.tags:
            tag_box = self.competitor_tags_inputs.nth(index)
            tag_box.scroll_into_view_if_needed()
            self.safe_fill(tag_box, tag)
            self.page.keyboard.press("Enter")

    def add_competitor(
        self,
        name: str,
        website: str,
        *,
        additional_info: str = "",
        tags: tuple[str, ...] = (),
    ) -> None:
        """Click Add Competitor and populate the newly appended competitor block."""
        before = self.competitor_name_inputs.count()
        self.add_competitor_button.scroll_into_view_if_needed()
        self.safe_click(self.add_competitor_button)
        expect(self.competitor_name_inputs).to_have_count(before + 1, timeout=10_000)
        self._fill_competitor_row(
            before,
            CompetitorEntry(
                name=name,
                website=website,
                additional_info=additional_info,
                tags=tags,
            ),
        )

    def remove_competitor(self, index: int) -> None:
        buttons = self.competitor_remove_buttons
        before = buttons.count()
        buttons.nth(index).scroll_into_view_if_needed()
        self.safe_click(buttons.nth(index))
        if before > 1:
            expect(buttons).to_have_count(before - 1, timeout=10_000)

    def snapshot_industry(self) -> IndustrySnapshot:
        """Capture the live Industry & Competitors modal state before mutation."""
        self.open_industry_modal()
        try:
            industry_val = self.industry_input.input_value()
            other_desc = (
                self.industry_other_input.input_value()
                if self.industry_other_input.is_visible()
                else ""
            )
            return IndustrySnapshot(
                industry_label=industry_val,
                industry_other_description=other_desc,
                industry_news_text=self.industry_news_editor.inner_text(),
                markdown_enabled=self.industry_markdown_checkbox.is_checked(),
                competitors=tuple(self.get_competitors()),
            )
        finally:
            if self.dialog.is_visible():
                self.cancel_industry()

    def restore_industry(self, snapshot: IndustrySnapshot) -> None:
        """Restore Industry, Industry News, and exact baseline Competitors."""
        self.open_industry_modal()
        if snapshot.industry_label:
            if self.industry_input.input_value() != snapshot.industry_label:
                self.select_industry(snapshot.industry_label)
            if snapshot.industry_label == "Other" and self.industry_other_input.is_visible():
                self.safe_fill(
                    self.industry_other_input, snapshot.industry_other_description
                )

        if self.industry_markdown_checkbox.is_checked() != snapshot.markdown_enabled:
            self.industry_markdown_checkbox.click()

        self.fill_industry_news(snapshot.industry_news_text)

        # Remove any extra competitors beyond the snapshot count, then restore each row.
        while self.competitor_remove_buttons.count() > max(1, len(snapshot.competitors)):
            self.remove_competitor(self.competitor_remove_buttons.count() - 1)

        if len(snapshot.competitors) == 0:
            if self.competitor_remove_buttons.count() == 1:
                self.remove_competitor(0)
        else:
            for idx, comp in enumerate(snapshot.competitors):
                if idx >= self.competitor_name_inputs.count():
                    self.add_competitor(
                        comp.name,
                        comp.website,
                        additional_info=comp.additional_info,
                        tags=comp.tags,
                    )
                else:
                    self._fill_competitor_row(idx, comp)

        self.save_industry()

    def save_industry(self) -> None:
        """Click Save, assert backend PATCH 2xx, and wait for modal close + toast."""
        self.dismiss_notifications()
        self.save_button.scroll_into_view_if_needed()
        with self.page.expect_response(
            lambda resp: "/rest/v1/brands" in resp.url
            and resp.request.method == "PATCH",
            timeout=30_000,
        ) as resp_info:
            self.safe_click(self.save_button)
        self.assert_response_ok(resp_info.value)
        expect(self.dialog).to_be_hidden(timeout=15_000)
        expect(
            self.page.get_by_role("alert").filter(
                has_text="Industry information saved successfully!"
            )
        ).to_be_visible(timeout=10_000)
        self.assert_ui_healthy()

    def cancel_industry(self) -> None:
        self.dismiss_notifications()
        self.cancel_button.scroll_into_view_if_needed()
        self.safe_click(self.cancel_button)
        expect(self.dialog).to_be_hidden(timeout=10_000)
        self.assert_ui_healthy()

    # -----------------------------------------------------------------------
    # Customers (Current Engagement Model / TAM / SAM / SOM) Section & Modal
    # -----------------------------------------------------------------------

    @property
    def customers_card(self) -> Locator:
        return self.page.locator("main > div > div").filter(
            has=self.page.get_by_role("heading", name="Customers", exact=True)
        ).first

    @property
    def edit_customers_button(self) -> Locator:
        return self.customers_card.locator("button:has(svg.lucide-square-pen)").first

    @property
    def tam_sam_som_builder_button(self) -> Locator:
        return self.customers_card.get_by_role(
            "button", name="TAM SAM SOM Builder", exact=True
        )

    @property
    def customers_editors(self) -> Locator:
        return self.dialog.locator("[contenteditable='true']")

    @property
    def current_engagement_model_editor(self) -> Locator:
        return self.customers_editors.nth(0)

    @property
    def tam_editor(self) -> Locator:
        return self.customers_editors.nth(1)

    @property
    def sam_editor(self) -> Locator:
        return self.customers_editors.nth(2)

    @property
    def som_editor(self) -> Locator:
        return self.customers_editors.nth(3)

    def open_customers_modal(self) -> None:
        self.edit_customers_button.scroll_into_view_if_needed()
        for attempt in range(2):
            self.safe_click(self.edit_customers_button)
            expect(self.dialog).to_be_visible(timeout=15_000)
            expect(self.customers_editors.first).to_be_visible(timeout=15_000)
            self.page.wait_for_timeout(600)
            if self.dialog.is_visible():
                break
            if attempt == 1:
                raise AssertionError(
                    "Customers modal closed unexpectedly during hydration"
                )
        expect(self.customers_editors).to_have_count(4, timeout=10_000)
        expect(self.save_button).to_be_enabled(timeout=10_000)
        self.assert_ui_healthy()

    def read_customers_card_text(self) -> str:
        expect(self.customers_card).to_be_visible(timeout=10_000)
        return self.customers_card.inner_text().strip()

    def _fill_rich_editor(self, editor: Locator, text: str) -> None:
        editor.scroll_into_view_if_needed()
        expect(editor).to_be_visible(timeout=10_000)
        editor.click()
        self.page.keyboard.press("Control+a")
        if text == "":
            self.page.keyboard.press("Backspace")
        else:
            editor.fill(text)
        self.assert_ui_healthy()

    def fill_customers_fields(
        self,
        *,
        current_engagement_model: str | None = None,
        tam: str | None = None,
        sam: str | None = None,
        som: str | None = None,
    ) -> None:
        if current_engagement_model is not None:
            self._fill_rich_editor(
                self.current_engagement_model_editor, current_engagement_model
            )
        if tam is not None:
            self._fill_rich_editor(self.tam_editor, tam)
        if sam is not None:
            self._fill_rich_editor(self.sam_editor, sam)
        if som is not None:
            self._fill_rich_editor(self.som_editor, som)

    def snapshot_customers(self) -> CustomersSnapshot:
        """Capture the live Customers modal state before mutation."""
        self.open_customers_modal()
        try:
            return CustomersSnapshot(
                current_engagement_model=self.current_engagement_model_editor.inner_text(),
                tam=self.tam_editor.inner_text(),
                sam=self.sam_editor.inner_text(),
                som=self.som_editor.inner_text(),
            )
        finally:
            if self.dialog.is_visible():
                self.cancel_customers()

    def restore_customers(self, snapshot: CustomersSnapshot) -> None:
        """Restore Customers (Current Engagement Model / TAM / SAM / SOM)."""
        self.open_customers_modal()
        self.fill_customers_fields(
            current_engagement_model=snapshot.current_engagement_model,
            tam=snapshot.tam,
            sam=snapshot.sam,
            som=snapshot.som,
        )
        self.save_customers()

    def save_customers(self) -> None:
        """Click Save, assert backend PATCH 2xx, and wait for modal close + toast."""
        self.dismiss_notifications()
        self.save_button.scroll_into_view_if_needed()
        with self.page.expect_response(
            lambda resp: "/rest/v1/brands" in resp.url
            and resp.request.method == "PATCH",
            timeout=30_000,
        ) as resp_info:
            self.safe_click(self.save_button)
        self.assert_response_ok(resp_info.value)
        expect(self.dialog).to_be_hidden(timeout=15_000)
        expect(
            self.page.get_by_role("alert").filter(
                has_text="Brand customers information saved successfully."
            )
        ).to_be_visible(timeout=10_000)
        self.assert_ui_healthy()

    def cancel_customers(self) -> None:
        self.dismiss_notifications()
        self.cancel_button.scroll_into_view_if_needed()
        self.safe_click(self.cancel_button)
        expect(self.dialog).to_be_hidden(timeout=10_000)
        self.assert_ui_healthy()

    # -----------------------------------------------------------------------
    # Products & Services Section (Read-only Matrix Reference)
    # -----------------------------------------------------------------------

    @property
    def products_services_card(self) -> Locator:
        return self.page.locator("main > div > div").filter(
            has=self.page.get_by_role(
                "heading", name="Products & Services", exact=True
            )
        ).first

    @property
    def products_services_items(self) -> Locator:
        return self.products_services_card.locator("div[class*='cursor-pointer']")

    def read_products_services_card_text(self) -> str:
        expect(self.products_services_card).to_be_visible(timeout=10_000)
        return self.products_services_card.inner_text().strip()

    # -----------------------------------------------------------------------
    # Success Section & Modal
    # -----------------------------------------------------------------------

    @property
    def success_card(self) -> Locator:
        return self.page.locator("main > div > div").filter(
            has=self.page.get_by_role("heading", name="Success", exact=True)
        ).first

    @property
    def edit_success_button(self) -> Locator:
        return self.success_card.locator("button:has(svg.lucide-square-pen)").first

    @property
    def success_editors(self) -> Locator:
        return self.dialog.locator("[contenteditable='true']")

    def open_success_modal(self) -> None:
        self.edit_success_button.scroll_into_view_if_needed()
        for attempt in range(2):
            self.safe_click(self.edit_success_button)
            expect(self.dialog).to_be_visible(timeout=15_000)
            expect(self.success_editors.first).to_be_visible(timeout=15_000)
            self.page.wait_for_timeout(500)
            if self.dialog.is_visible():
                break
            if attempt == 1:
                raise AssertionError(
                    "Success modal closed unexpectedly during hydration"
                )
        expect(self.success_editors).to_have_count(7, timeout=10_000)
        expect(self.save_button).to_be_enabled(timeout=10_000)
        self.assert_ui_healthy()

    def read_success_card_text(self) -> str:
        expect(self.success_card).to_be_visible(timeout=10_000)
        return self.success_card.inner_text().strip()

    def fill_success_editor(self, index: int, text: str) -> None:
        self._fill_rich_editor(self.success_editors.nth(index), text)

    def snapshot_success(self) -> SuccessSnapshot:
        self.open_success_modal()
        try:
            values = tuple(
                self.success_editors.nth(i).inner_text()
                for i in range(self.success_editors.count())
            )
            return SuccessSnapshot(editors=values)
        finally:
            if self.dialog.is_visible():
                self.cancel_success()

    def restore_success(self, snapshot: SuccessSnapshot) -> None:
        self.open_success_modal()
        for idx, text in enumerate(snapshot.editors):
            self.fill_success_editor(idx, text)
        self.save_success()

    def save_success(self) -> None:
        self.dismiss_notifications()
        self.save_button.scroll_into_view_if_needed()
        with self.page.expect_response(
            lambda resp: "/rest/v1/brands" in resp.url
            and resp.request.method == "PATCH",
            timeout=30_000,
        ) as resp_info:
            self.safe_click(self.save_button)
        self.assert_response_ok(resp_info.value)
        expect(self.dialog).to_be_hidden(timeout=15_000)
        expect(
            self.page.get_by_role("alert").filter(
                has_text="Brand success information saved successfully."
            )
        ).to_be_visible(timeout=10_000)
        self.assert_ui_healthy()

    def cancel_success(self) -> None:
        self.dismiss_notifications()
        self.cancel_button.scroll_into_view_if_needed()
        self.safe_click(self.cancel_button)
        expect(self.dialog).to_be_hidden(timeout=10_000)
        self.assert_ui_healthy()

    # -----------------------------------------------------------------------
    # SWOT Analysis Section & Modal
    # -----------------------------------------------------------------------

    _SWOT_META: dict[str, tuple[str, str, str]] = {
        "strengths": ("Strengths", "Add strength", "Remove strengths entry"),
        "weaknesses": ("Weaknesses", "Add weakness", "Remove weaknesses entry"),
        "opportunities": (
            "Opportunities",
            "Add opportunity",
            "Remove opportunities entry",
        ),
        "threats": ("Threats", "Add threat", "Remove threats entry"),
    }

    @property
    def swot_card(self) -> Locator:
        return self.page.locator("main > div > div").filter(
            has=self.page.get_by_role("heading", name="SWOT Analysis", exact=True)
        ).first

    @property
    def edit_swot_button(self) -> Locator:
        return self.swot_card.locator("button:has(svg.lucide-square-pen)").first

    @property
    def swot_bottom_editors(self) -> Locator:
        return self.dialog.locator("[contenteditable='true']")

    def open_swot_modal(self) -> None:
        self.edit_swot_button.scroll_into_view_if_needed()
        for attempt in range(2):
            self.safe_click(self.edit_swot_button)
            expect(self.dialog).to_be_visible(timeout=15_000)
            expect(
                self.dialog.get_by_role("textbox", name="Strengths", exact=True)
            ).to_be_visible(timeout=15_000)
            self.page.wait_for_timeout(500)
            if self.dialog.is_visible():
                break
            if attempt == 1:
                raise AssertionError(
                    "SWOT modal closed unexpectedly during hydration"
                )
        expect(self.save_button).to_be_enabled(timeout=10_000)
        self.assert_ui_healthy()

    def read_swot_card_text(self) -> str:
        expect(self.swot_card).to_be_visible(timeout=10_000)
        return self.swot_card.inner_text().strip()

    def get_swot_entries(self, quadrant: str) -> tuple[str, ...]:
        _, _, remove_label = self._SWOT_META[quadrant]
        buttons = self.dialog.get_by_role("button", name=remove_label, exact=True)
        return tuple(
            buttons.nth(i).locator("xpath=..").inner_text().strip()
            for i in range(buttons.count())
        )

    def add_swot_entry(self, quadrant: str, text: str) -> None:
        input_label, add_label, remove_label = self._SWOT_META[quadrant]
        box = self.dialog.get_by_role("textbox", name=input_label, exact=True)
        add_btn = self.dialog.get_by_role("button", name=add_label, exact=True)
        remove_btns = self.dialog.get_by_role("button", name=remove_label, exact=True)
        before = remove_btns.count()
        box.scroll_into_view_if_needed()
        self.safe_fill(box, text)
        self.safe_click(add_btn)
        expect(remove_btns).to_have_count(before + 1, timeout=10_000)

    def clear_swot_quadrant(self, quadrant: str) -> None:
        _, _, remove_label = self._SWOT_META[quadrant]
        remove_btns = self.dialog.get_by_role("button", name=remove_label, exact=True)
        while remove_btns.count() > 0:
            before = remove_btns.count()
            remove_btns.last.scroll_into_view_if_needed()
            self.safe_click(remove_btns.last)
            expect(remove_btns).to_have_count(before - 1, timeout=10_000)

    def snapshot_swot(self) -> SwotSnapshot:
        self.open_swot_modal()
        try:
            return SwotSnapshot(
                strengths=self.get_swot_entries("strengths"),
                weaknesses=self.get_swot_entries("weaknesses"),
                opportunities=self.get_swot_entries("opportunities"),
                threats=self.get_swot_entries("threats"),
                bottom_editors=tuple(
                    self.swot_bottom_editors.nth(i).inner_text()
                    for i in range(self.swot_bottom_editors.count())
                ),
            )
        finally:
            if self.dialog.is_visible():
                self.cancel_swot()

    def restore_swot(self, snapshot: SwotSnapshot) -> None:
        self.open_swot_modal()
        for quadrant, items in (
            ("strengths", snapshot.strengths),
            ("weaknesses", snapshot.weaknesses),
            ("opportunities", snapshot.opportunities),
            ("threats", snapshot.threats),
        ):
            self.clear_swot_quadrant(quadrant)
            for item in items:
                self.add_swot_entry(quadrant, item)

        for idx, text in enumerate(snapshot.bottom_editors):
            if idx < self.swot_bottom_editors.count():
                self._fill_rich_editor(self.swot_bottom_editors.nth(idx), text)

        self.save_swot()

    def save_swot(self) -> None:
        self.dismiss_notifications()
        self.save_button.scroll_into_view_if_needed()
        with self.page.expect_response(
            lambda resp: "/rest/v1/brands" in resp.url
            and resp.request.method == "PATCH",
            timeout=30_000,
        ) as resp_info:
            self.safe_click(self.save_button)
        self.assert_response_ok(resp_info.value)
        expect(self.dialog).to_be_hidden(timeout=15_000)
        try:
            self.page.wait_for_load_state("networkidle", timeout=1_000)
        except PlaywrightTimeoutError:
            pass
        self.assert_ui_healthy()

    def cancel_swot(self) -> None:
        self.dismiss_notifications()
        self.cancel_button.scroll_into_view_if_needed()
        self.safe_click(self.cancel_button)
        expect(self.dialog).to_be_hidden(timeout=10_000)
        self.assert_ui_healthy()

