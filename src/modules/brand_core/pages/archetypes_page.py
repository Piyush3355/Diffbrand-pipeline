"""Brand Core archetypes section and state-transition assertions."""

from __future__ import annotations

import re

from playwright.sync_api import Locator, Page, expect

from src.core.base_page import BasePage


class ArchetypesPage(BasePage):
    """Page object for the Archetypes card on the Brand Core page."""

    PATH = "/brand-core"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self._load_events = 0
        self._monitoring_loads = False
        self._starting_url = ""

    @property
    def section_heading(self) -> Locator:
        return self.page.get_by_role("heading", name="Archetypes", exact=True)

    @property
    def section_card(self) -> Locator:
        return self.section_heading.locator("xpath=../../..")

    @property
    def generate_button(self) -> Locator:
        return self.section_card.get_by_role("button", name="Create", exact=True)

    @property
    def edit_button(self) -> Locator:
        return self.section_card.locator("button:has(svg.lucide-square-pen)")

    @property
    def editor(self) -> Locator:
        return self.page.get_by_role("dialog")

    def open(self, landing_url: str) -> None:
        self.goto_workspace_path(self.PATH, landing_url)
        expect(
            self.page.get_by_role("heading", name="Brand Core", exact=True)
        ).to_be_visible()
        self.wait_for_visible(self.section_heading)
        expect(
            self.section_card.get_by_text("Loading...", exact=True)
        ).to_have_count(0, timeout=30_000)
        self.assert_section_is_unique()

    def open_editor(self) -> Locator:
        # Close any open Mantine drawers that might intercept clicks
        drawer_overlay = self.page.locator(".mantine-Drawer-overlay")
        if drawer_overlay.count() > 0:
            # Click on the overlay to close the drawer
            drawer_overlay.first.click(position={"x": 10, "y": 10})
            self.page.wait_for_timeout(300)
            # Wait for overlay to disappear
            expect(drawer_overlay).to_be_hidden(timeout=5000)

        self.edit_button.scroll_into_view_if_needed()
        self.safe_click(self.edit_button)
        expect(self.editor).to_be_visible()
        expect(self.editor.get_by_role("tab", name="Primary")).to_be_visible()
        expect(self.editor.get_by_role("tab", name="Secondary")).to_be_visible()
        return self.editor

    def set_percentage(self, tab_name: str, percentage: str) -> Locator:
        tab = self.editor.get_by_role("tab", name=tab_name, exact=True)
        self.safe_click(tab)
        expect(tab).to_have_attribute("aria-selected", "true")
        panel = self.editor.get_by_role("tabpanel", name=tab_name)
        expect(panel).to_be_visible()
        percentage_input = panel.get_by_role(
            "spinbutton",
            name="Percentage",
            exact=True,
        )
        if percentage_input.count() == 0:
            add_button = panel.get_by_role(
                "button",
                name=f"Add {tab_name}",
                exact=True,
            )
            expect(add_button).to_be_visible()
            self.safe_click(add_button)
        target = percentage_input.last
        expect(target).to_be_visible()
        self.assert_control_does_not_remount(target)
        self.safe_fill(target, percentage)
        return target

    def assert_control_does_not_remount(
        self,
        control: Locator,
        *,
        samples: int = 3,
        interval_ms: int = 100,
    ) -> None:
        """Detect React remounts that detach an editor control during input."""
        control_ids: list[str | None] = []
        for _ in range(samples):
            control_ids.append(control.get_attribute("id"))
            self.page.wait_for_timeout(interval_ms)

        assert control_ids[0] is not None, "The editor control has no stable ID."
        assert len(set(control_ids)) == 1, (
            "The editor control remounted during the stability window; "
            f"observed IDs: {control_ids!r}"
        )

    def close_editor_without_saving(self) -> None:
        cancel = self.editor.get_by_role("button", name="Cancel", exact=True)
        self.safe_click(cancel)
        expect(self.editor).to_be_hidden()

    def generate_new_archetype(self) -> None:
        self.click_and_expect_response(
            self.generate_button,
            lambda response: (
                "supabase.co/" in response.url
                and response.request.method in {"POST", "PATCH", "PUT"}
            ),
        )
        self.assert_ui_healthy()

    def capture_state(self) -> str:
        return self.section_card.inner_text().strip()

    def assert_state_updated_without_reload(self, previous_state: str) -> None:
        expect(self.section_card).not_to_have_text(
            re.compile(re.escape(previous_state))
        )
        self.assert_no_flicker()

    def start_transition_monitor(self) -> None:
        """Record full document loads and the initial URL before an SPA action."""
        self._load_events = 0
        if not self._monitoring_loads:
            self.page.on("load", self._record_load)
            self._monitoring_loads = True
        self._starting_url = self.page.url

    def _record_load(self, _page: Page) -> None:
        self._load_events += 1

    def assert_section_is_unique(self) -> None:
        expect(self.section_heading).to_have_count(1)
        expect(self.section_card).to_be_visible()
        self.assert_ui_healthy()

    def assert_no_flicker(
        self,
        *,
        samples: int = 4,
        interval_ms: int = 100,
    ) -> None:
        """Require one continuously visible card with stable text and no reload."""
        if not self._starting_url:
            raise RuntimeError(
                "Call start_transition_monitor() before checking UI flicker."
            )

        snapshots: list[str] = []
        for _ in range(samples):
            self.assert_section_is_unique()
            snapshots.append(self.capture_state())
            self.page.wait_for_timeout(interval_ms)

        assert len(set(snapshots)) == 1, (
            "The Archetypes section changed during the stability window; "
            f"observed states: {snapshots!r}"
        )
        assert self.page.url == self._starting_url, (
            "The page navigated while checking an in-place Archetypes update"
        )
        assert self._load_events == 0, (
            "A document load occurred; the UI transition reloaded the page"
        )
        self.assert_ui_healthy()
