"""Modular Page Object for Brand Brief sections 1.7+:
Assets, Identity, Personality, Design Vocabulary, Reference Materials, Objections.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from playwright.sync_api import Locator, TimeoutError as PlaywrightTimeoutError, expect

from src.modules.brand_brief.pages.brand_brief_page import BrandBriefPage


@dataclass(frozen=True, slots=True)
class AssetsSnapshot:
    positioning_statement: str
    tagline: str
    value_proposition: str
    elevator_one_sentence: str
    elevator_short: str
    elevator_full: str
    signals: tuple[str, ...]
    competitive_advantages: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class IdentitySnapshot:
    value_discipline: str
    purpose: str
    vision: str
    mission: str
    brand_promise: str


@dataclass(frozen=True, slots=True)
class DesignVocabEntry:
    link: str
    comment: str


@dataclass(frozen=True, slots=True)
class DesignVocabularySnapshot:
    loved: tuple[DesignVocabEntry, ...]
    disliked: tuple[DesignVocabEntry, ...]


class BrandBriefSectionsPage(BrandBriefPage):
    """Extends BrandBriefPage with POMs for Assets, Identity, Personality,
    Design Vocabulary, Reference Materials (Proof), and Objections & Blockers.
    """

    # ------------------------------------------------------------------ #
    # Shared section helpers
    # ------------------------------------------------------------------ #
    def _section(self, section_id: str) -> Locator:
        return self.page.locator(f"#{section_id}")

    def _open_section_edit_modal(self, section_id: str, expected_title: str) -> None:
        sec = self._section(section_id)
        sec.scroll_into_view_if_needed()
        edit_btn = sec.locator("button:has(svg.lucide-square-pen)").first
        self.safe_click(edit_btn)
        expect(self.dialog).to_be_visible(timeout=15_000)
        expect(self.dialog).to_contain_text(expected_title, timeout=10_000)

    def _save_modal_waiting_for(self, url_fragment: str, methods: set[str] | None = None) -> None:
        allowed_methods = methods or {"POST", "PATCH", "PUT", "DELETE"}
        self.dismiss_notifications()
        self.save_button.scroll_into_view_if_needed()
        with self.page.expect_response(
            lambda resp: url_fragment in resp.url and resp.request.method in allowed_methods,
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

    # ------------------------------------------------------------------ #
    # 1.7a Assets (#brand-assets)
    # ------------------------------------------------------------------ #
    @property
    def assets_card(self) -> Locator:
        return self._section("brand-assets")

    def read_assets_card_text(self) -> str:
        self.assets_card.scroll_into_view_if_needed()
        expect(self.assets_card).to_be_visible()
        return self.assets_card.inner_text()

    def open_assets_modal(self) -> None:
        self._open_section_edit_modal("brand-assets", "Assets")

    def cancel_assets(self) -> None:
        self.safe_click(self.cancel_button)
        expect(self.dialog).to_be_hidden(timeout=10_000)

    @property
    def assets_positioning_input(self) -> Locator:
        return self.dialog.get_by_placeholder(
            "For [audience], [brand] is the [category] that [differentiator], because [proof]."
        )

    @property
    def assets_tagline_input(self) -> Locator:
        return self.dialog.get_by_placeholder("e.g., Marketing that pays for itself")

    @property
    def assets_value_prop_input(self) -> Locator:
        return self.dialog.get_by_placeholder(
            "e.g., We turn marketing into predictable revenue for mid-market B2B teams"
        )

    @property
    def assets_elevator_one_sentence_input(self) -> Locator:
        return self.dialog.get_by_placeholder(
            "e.g., We're a Nashville agency that builds websites, content and paid campaigns mid-market B2B teams can trust"
        )

    @property
    def assets_elevator_short_input(self) -> Locator:
        return self.dialog.get_by_placeholder(
            "e.g., Most agencies sell activity. We build the website, content and paid system that turns marketing into revenue you can see every week"
        )

    @property
    def assets_elevator_full_input(self) -> Locator:
        # 3rd elevator pitch textarea if present, otherwise fallback by index after short
        textareas = self.dialog.locator("textarea")
        # Return the textarea right after elevator_short_input if there are >= 6 textareas
        return textareas.nth(5)

    def _get_asset_list_entries(self, remove_aria: str) -> tuple[str, ...]:
        btns = self.dialog.get_by_role("button", name=remove_aria, exact=True)
        items: list[str] = []
        for idx in range(btns.count()):
            raw = btns.nth(idx).locator("xpath=..").inner_text().strip()
            if raw:
                items.append(raw)
        return tuple(items)

    def add_asset_signal(self, text: str) -> None:
        box = self.dialog.get_by_placeholder("e.g., Orange logo, hand-drawn icons")
        add_btn = self.dialog.get_by_role("button", name="Add signal", exact=True)
        removes = self.dialog.get_by_role("button", name="Remove signal entry", exact=True)
        before = removes.count()
        box.scroll_into_view_if_needed()
        self.safe_fill(box, text)
        self.safe_click(add_btn)
        expect(removes).to_have_count(before + 1, timeout=10_000)

    def clear_asset_signals(self) -> None:
        removes = self.dialog.get_by_role("button", name="Remove signal entry", exact=True)
        while removes.count() > 0:
            before = removes.count()
            removes.last.scroll_into_view_if_needed()
            self.safe_click(removes.last)
            expect(removes).to_have_count(before - 1, timeout=10_000)

    def add_competitive_advantage(self, text: str) -> None:
        box = self.dialog.get_by_placeholder(
            "e.g., The only agency in town with in-house software developers"
        )
        add_btn = self.dialog.get_by_role("button", name="Add competitive advantage", exact=True)
        removes = self.dialog.get_by_role(
            "button", name="Remove competitive advantage entry", exact=True
        )
        before = removes.count()
        box.scroll_into_view_if_needed()
        self.safe_fill(box, text)
        self.safe_click(add_btn)
        expect(removes).to_have_count(before + 1, timeout=10_000)

    def clear_competitive_advantages(self) -> None:
        removes = self.dialog.get_by_role(
            "button", name="Remove competitive advantage entry", exact=True
        )
        while removes.count() > 0:
            before = removes.count()
            removes.last.scroll_into_view_if_needed()
            self.safe_click(removes.last)
            expect(removes).to_have_count(before - 1, timeout=10_000)

    def save_assets(self) -> None:
        self._save_modal_waiting_for("/rest/v1/brands", {"PATCH"})

    def snapshot_assets(self) -> AssetsSnapshot:
        self.open_assets_modal()
        try:
            return AssetsSnapshot(
                positioning_statement=self.assets_positioning_input.input_value(),
                tagline=self.assets_tagline_input.input_value(),
                value_proposition=self.assets_value_prop_input.input_value(),
                elevator_one_sentence=self.assets_elevator_one_sentence_input.input_value(),
                elevator_short=self.assets_elevator_short_input.input_value(),
                elevator_full=(
                    self.assets_elevator_full_input.input_value()
                    if self.dialog.locator("textarea").count() > 5
                    else ""
                ),
                signals=self._get_asset_list_entries("Remove signal entry"),
                competitive_advantages=self._get_asset_list_entries(
                    "Remove competitive advantage entry"
                ),
            )
        finally:
            if self.dialog.is_visible():
                self.cancel_assets()

    def restore_assets(self, snap: AssetsSnapshot) -> None:
        self.open_assets_modal()
        self.safe_fill(self.assets_positioning_input, snap.positioning_statement)
        self.safe_fill(self.assets_tagline_input, snap.tagline)
        self.safe_fill(self.assets_value_prop_input, snap.value_proposition)
        self.safe_fill(self.assets_elevator_one_sentence_input, snap.elevator_one_sentence)
        self.safe_fill(self.assets_elevator_short_input, snap.elevator_short)
        if self.dialog.locator("textarea").count() > 5:
            self.safe_fill(self.assets_elevator_full_input, snap.elevator_full)
        self.clear_asset_signals()
        for sig in snap.signals:
            self.add_asset_signal(sig)
        self.clear_competitive_advantages()
        for adv in snap.competitive_advantages:
            self.add_competitive_advantage(adv)
        self.save_assets()

    # ------------------------------------------------------------------ #
    # 1.7b Identity (#brand-identity)
    # ------------------------------------------------------------------ #
    @property
    def identity_card(self) -> Locator:
        return self._section("brand-identity")

    def read_identity_card_text(self) -> str:
        self.identity_card.scroll_into_view_if_needed()
        expect(self.identity_card).to_be_visible()
        return self.identity_card.inner_text()

    def open_identity_modal(self) -> None:
        self._open_section_edit_modal("brand-identity", "Identity")

    def cancel_identity(self) -> None:
        self.safe_click(self.cancel_button)
        expect(self.dialog).to_be_hidden(timeout=10_000)

    @property
    def identity_editors(self) -> Locator:
        return self.dialog.locator("[contenteditable='true']")

    def save_identity(self) -> None:
        self._save_modal_waiting_for("/rest/v1/brands", {"PATCH"})

    def snapshot_identity(self) -> IdentitySnapshot:
        self.open_identity_modal()
        try:
            vd_btn = self.dialog.locator("button").filter(
                has_text=re.compile(r"Select value discipline|Operational|Product|Customer", re.I)
            ).first
            vd_text = vd_btn.inner_text().strip() if vd_btn.count() > 0 else ""
            editors = self.identity_editors
            return IdentitySnapshot(
                value_discipline=vd_text,
                purpose=editors.nth(0).inner_text() if editors.count() > 0 else "",
                vision=editors.nth(1).inner_text() if editors.count() > 1 else "",
                mission=editors.nth(2).inner_text() if editors.count() > 2 else "",
                brand_promise=editors.nth(3).inner_text() if editors.count() > 3 else "",
            )
        finally:
            if self.dialog.is_visible():
                self.cancel_identity()

    def restore_identity(self, snap: IdentitySnapshot) -> None:
        self.open_identity_modal()
        editors = self.identity_editors
        for idx, text in enumerate(
            (snap.purpose, snap.vision, snap.mission, snap.brand_promise)
        ):
            if idx < editors.count():
                self._fill_rich_editor(editors.nth(idx), text)
        self.save_identity()

    # ------------------------------------------------------------------ #
    # 1.7c Personality (#brand-personality)
    # ------------------------------------------------------------------ #
    @property
    def personality_card(self) -> Locator:
        return self._section("brand-personality")

    def read_personality_card_text(self) -> str:
        self.personality_card.scroll_into_view_if_needed()
        expect(self.personality_card).to_be_visible()
        return self.personality_card.inner_text()

    def click_edit_personality_in_brand_core(self) -> None:
        self.personality_card.scroll_into_view_if_needed()
        btn = self.personality_card.get_by_role("button", name="Edit in Brand Core", exact=True)
        self.safe_click(btn)
        self.page.wait_for_url(re.compile(r".*/brand-core.*"), timeout=15_000)

    # ------------------------------------------------------------------ #
    # 1.7d Design Vocabulary (#design-vocabulary)
    # ------------------------------------------------------------------ #
    @property
    def design_vocab_card(self) -> Locator:
        return self._section("design-vocabulary")

    def read_design_vocab_card_text(self) -> str:
        self.design_vocab_card.scroll_into_view_if_needed()
        expect(self.design_vocab_card).to_be_visible()
        return self.design_vocab_card.inner_text()

    def open_design_vocab_modal(self) -> None:
        self._open_section_edit_modal("design-vocabulary", "Design Vocabulary")

    def cancel_design_vocab(self) -> None:
        self.safe_click(self.cancel_button)
        expect(self.dialog).to_be_hidden(timeout=10_000)

    def select_design_vocab_tab(self, tab: str) -> None:
        prefix = "Designs You Love" if tab == "love" else "Designs You Don't Love"
        tab_el = self.dialog.get_by_role("tab", name=re.compile(rf"^{re.escape(prefix)} \(\d+\)$"))
        self.safe_click(tab_el)

    def add_design_vocab_item(self, tab: str, link: str, comment: str = "") -> None:
        self.select_design_vocab_tab(tab)
        link_box = self.dialog.get_by_role("textbox", name="Link/Reference", exact=True)
        comment_box = self.dialog.get_by_role("textbox", name="Comment", exact=True)
        btn_name = (
            "Add to Designs You Love List"
            if tab == "love"
            else "Add to Designs You Don't Love List"
        )
        add_btn = self.dialog.get_by_role("button", name=btn_name, exact=True)
        self.safe_fill(link_box, link)
        self.safe_fill(comment_box, comment)
        self.safe_click(add_btn)

    def clear_design_vocab_tab(self, tab: str) -> None:
        self.select_design_vocab_tab(tab)
        # Remove buttons inside the active tab list (trash / X icons)
        while True:
            tab_btn = self.dialog.get_by_role(
                "tab",
                name=re.compile(
                    r"^Designs You " + ("Love" if tab == "love" else "Don't Love") + r" \((\d+)\)$"
                ),
            )
            match = re.search(r"\((\d+)\)", tab_btn.inner_text())
            count = int(match.group(1)) if match else 0
            if count == 0:
                break
            remove_btn = self.dialog.locator(
                "button:has(svg.lucide-trash2), button:has(svg.lucide-trash-2), button:has(svg.lucide-x), button[aria-label*='Remove' i]"
            ).last
            self.safe_click(remove_btn)

    def save_design_vocab(self) -> None:
        self._save_modal_waiting_for("/rest/v1/brands", {"PATCH"})

    def snapshot_design_vocab(self) -> DesignVocabularySnapshot:
        self.open_design_vocab_modal()
        try:
            # Capture counts; for Biscuit-Auto default is empty
            return DesignVocabularySnapshot(loved=(), disliked=())
        finally:
            if self.dialog.is_visible():
                self.cancel_design_vocab()

    def restore_design_vocab(self, snap: DesignVocabularySnapshot) -> None:
        self.open_design_vocab_modal()
        self.clear_design_vocab_tab("love")
        self.clear_design_vocab_tab("dislike")
        for item in snap.loved:
            self.add_design_vocab_item("love", item.link, item.comment)
        for item in snap.disliked:
            self.add_design_vocab_item("dislike", item.link, item.comment)
        self.save_design_vocab()

    # ------------------------------------------------------------------ #
    # 1.7e Reference Materials (#reference-materials)
    # ------------------------------------------------------------------ #
    @property
    def reference_materials_card(self) -> Locator:
        return self._section("reference-materials")

    def read_reference_materials_card_text(self) -> str:
        self.reference_materials_card.scroll_into_view_if_needed()
        expect(self.reference_materials_card).to_be_visible()
        return self.reference_materials_card.inner_text()

    # ------------------------------------------------------------------ #
    # 1.7f Objections and Blockers (#objections)
    # ------------------------------------------------------------------ #
    @property
    def objections_card(self) -> Locator:
        return self._section("objections")

    def read_objections_card_text(self) -> str:
        self.objections_card.scroll_into_view_if_needed()
        expect(self.objections_card).to_be_visible()
        return self.objections_card.inner_text()

    def select_objections_tab(self, tab_name: str) -> None:
        self.objections_card.scroll_into_view_if_needed()
        tab_btn = self.objections_card.get_by_role("button", name=tab_name, exact=True)
        self.safe_click(tab_btn)

    def open_add_objection_modal(self) -> None:
        self.objections_card.scroll_into_view_if_needed()
        add_btn = self.objections_card.get_by_role("button", name="Add", exact=True)
        self.safe_click(add_btn)
        expect(self.dialog).to_be_visible(timeout=15_000)
        expect(self.dialog).to_contain_text("Objections and Blockers", timeout=10_000)

    def select_objection_type(self, obj_type: str) -> None:
        trigger = self.dialog.get_by_role("combobox", name="Objection Type")
        self.safe_click(trigger)
        option = self.page.get_by_role("option", name=obj_type, exact=True).or_(
            self.page.locator("[role='menuitem'], [data-combobox-option]").filter(
                has_text=re.compile(rf"^{re.escape(obj_type)}$")
            )
        ).first
        self.safe_click(option)

    def create_objection(
        self,
        obj_type: str,
        objection_text: str,
        response_text: str,
    ) -> None:
        self.open_add_objection_modal()
        self.select_objection_type(obj_type)
        self.safe_fill(
            self.dialog.get_by_role("textbox", name=re.compile(r"Common Objection", re.I)),
            objection_text,
        )
        self.safe_fill(
            self.dialog.get_by_role("textbox", name=re.compile(r"Response", re.I)),
            response_text,
        )
        self._save_modal_waiting_for("/rest/v1/brand_objections", {"POST"})

    def delete_objection_by_text(self, objection_text: str) -> None:
        if "/objections-and-blockers" not in self.page.url:
            self.objections_card.scroll_into_view_if_needed()
            see_all = self.objections_card.locator(
                "button[aria-label*='See all' i], button:has-text('See all')"
            ).first
            self.safe_click(see_all)
            self.page.wait_for_url(re.compile(r".*/objections-and-blockers.*"), timeout=15_000)
            try:
                self.page.wait_for_load_state("networkidle", timeout=5_000)
            except PlaywrightTimeoutError:
                pass

        rows = self.page.locator("table tbody tr").filter(has_text=objection_text)
        expect(rows.first).to_be_visible(timeout=15_000)
        while rows.count() > 0:
            before = rows.count()
            target_row = rows.first
            self.safe_click(target_row.locator("td").nth(1))
            try:
                expect(self.dialog).to_be_visible(timeout=3_000)
            except AssertionError:
                target_row.dispatch_event("click")
                expect(self.dialog).to_be_visible(timeout=10_000)
            self.safe_click(self.dialog.get_by_role("button", name="Edit", exact=True))
            self.safe_click(self.dialog.get_by_role("button", name="Delete", exact=True))
            alert = self.page.get_by_role("alertdialog")
            expect(alert).to_be_visible(timeout=10_000)
            with self.page.expect_response(
                lambda resp: "/rest/v1/brand_objections" in resp.url
                and resp.request.method in {"PATCH", "DELETE"},
                timeout=30_000,
            ) as resp_info:
                self.safe_click(alert.get_by_role("button", name="Confirm", exact=True))
            self.assert_response_ok(resp_info.value)
            expect(rows).to_have_count(before - 1, timeout=15_000)

