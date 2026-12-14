"""Manual Identity editors on the live Brand Core page."""

from copy import deepcopy
from urllib.parse import urlsplit

from playwright.sync_api import expect

from src.modules.brand_core.pages.brand_core_page import BrandCorePage


class IdentityPage(BrandCorePage):
    TEST_SLUG = "bddZxE1Ds3ca1mxAO4Wx"
    BRAND_ID = "a8609737-d0d3-4f18-8e27-d0f837228ab2"
    SECTIONS = ("Value Discipline", "Core Values", "Mission", "Vision", "Purpose", "Brand Promise")

    def open(self, landing_url):
        assert urlsplit(landing_url).path == f"/{self.TEST_SLUG}/brand-brief"
        seen = {}
        def capture(response):
            if response.request.method != "GET":
                return
            if "/rest/v1/brand_identity?" in response.url:
                seen["identity"] = response
            elif "/rest/v1/brands?select=brand_brief_data" in response.url:
                seen["brief"] = response
        self.page.on("response", capture)
        try:
            super().open(landing_url)
            expect(self.heading_for("Brand Promise")).to_be_visible(timeout=20000)
            self.page.wait_for_load_state("networkidle")
        finally:
            self.page.remove_listener("response", capture)
        if "identity" in seen:
            response = seen["identity"]
            self.api_base = response.url.split("/rest/v1/")[0] + "/rest/v1/"
            self.headers = {k: v for k, v in response.request.all_headers().items()
                            if k.lower() in {"authorization", "apikey"}}
        else:
            assert hasattr(self, "api_base"), "Identity API baseline missing"

    def heading_for(self, name):
        assert name in self.SECTIONS
        return self.page.locator(f'h3:has(> span:text-is("{name}"))')

    def card(self, name):
        return self.heading_for(name).locator("xpath=../..")

    def edit(self, name):
        self.heading_for(name).locator("button:has(svg.lucide-square-pen)").click()
        expect(self.dialog).to_be_visible()

    @property
    def dialog(self):
        return self.page.get_by_role("dialog").last

    @property
    def save_button(self):
        return self.dialog.get_by_role("button", name="Save", exact=True)

    def cancel(self, escape=False):
        if escape:
            self.page.keyboard.press("Escape")
        else:
            self.dialog.get_by_role("button", name="Cancel", exact=True).click()
        expect(self.dialog).to_be_hidden()

    def save(self):
        expect(self.save_button).to_be_enabled()
        self.save_button.click()
        expect(self.dialog).to_be_hidden()
        self.assert_ui_healthy()

    def select_discipline(self, label):
        assert label in ("Operational Excellence", "Product Leadership", "Customer Intimacy")
        field = self.dialog.get_by_role("textbox", name="Value Discipline")
        for _ in range(3):
            field.click()
            self.page.get_by_role("option", name=label, exact=True).click()
            try:
                expect(field).to_have_value(label, timeout=1000)
                return
            except AssertionError:
                pass
        expect(field).to_have_value(label)

    def api_get(self, table):
        response = self.page.request.get(
            f"{self.api_base}{table}?select=*&brand_id=eq.{self.BRAND_ID}", headers=self.headers)
        assert response.ok, f"Snapshot {table}: HTTP {response.status}"
        return deepcopy(response.json())

    def assert_code_block_contained(self, name):
        """UI BUG_43: wrapping or a local scrollbar must clip long code."""
        card = self.card(name)
        expect(card.locator("pre")).to_be_visible()
        self.page.wait_for_function(
            """el => {
                const pre = el.querySelector('pre');
                const card = el.getBoundingClientRect();
                const box = pre.getBoundingClientRect();
                const style = getComputedStyle(pre);
                return box.left >= card.left - 1 && box.right <= card.right + 1
                    && (pre.scrollWidth <= pre.clientWidth + 1
                        || ['auto', 'scroll', 'hidden', 'clip'].includes(style.overflowX))
                    && el.scrollWidth <= el.clientWidth + 1
                    && document.documentElement.scrollWidth <= innerWidth + 1;
            }""", arg=card.element_handle(), timeout=5000)

    def snapshot(self):
        response = self.page.request.get(
            f"{self.api_base}brands?select=brand_brief_data&id=eq.{self.BRAND_ID}",
            headers=self.headers)
        assert response.ok and len(response.json()) == 1
        return {
            "brand_identity": self.api_get("brand_identity"),
            "brand_identity_value_discipline": self.api_get("brand_identity_value_discipline"),
            "brand_identity_promise": self.api_get("brand_identity_promise"),
            "brand_brief_data": deepcopy(response.json()[0]["brand_brief_data"]),
        }

    def restore(self, snapshot):
        # Keep historical submissions; remove only rows created by this test.
        self.page.wait_for_load_state("networkidle")
        # Unmount the app before API cleanup: delayed React synchronization must
        # not write the just-tested values back over the restored Brief mirror.
        self.page.goto("about:blank")
        for table in ("brand_identity", "brand_identity_value_discipline", "brand_identity_promise"):
            original = {row["id"]: row for row in snapshot[table]}
            current = {row["id"]: row for row in self.api_get(table)}
            for row_id in current.keys() - original.keys():
                response = self.page.request.delete(
                    f"{self.api_base}{table}?id=eq.{row_id}", headers=self.headers)
                assert response.ok, f"Cleanup delete {table}: HTTP {response.status}"
            for row_id in current.keys() & original.keys():
                comparable = lambda row: {k: v for k, v in row.items() if k != "updated_at"}
                if comparable(current[row_id]) != comparable(original[row_id]):
                    payload = {k: v for k, v in original[row_id].items()
                               if k not in {"id", "brand_id", "user_id", "created_at", "updated_at"}}
                    response = self.page.request.patch(
                        f"{self.api_base}{table}?id=eq.{row_id}",
                        headers=self.headers, data=payload)
                    assert response.ok, f"Cleanup patch {table}: HTTP {response.status}"
        response = self.page.request.patch(
            f"{self.api_base}brands?id=eq.{self.BRAND_ID}", headers=self.headers,
            data={"brand_brief_data": snapshot["brand_brief_data"]})
        assert response.ok, f"Brief cleanup: HTTP {response.status}"
        restored = self.snapshot()
        assert restored["brand_brief_data"] == snapshot["brand_brief_data"]
        for table in ("brand_identity", "brand_identity_value_discipline", "brand_identity_promise"):
            normalized = lambda rows: [{k: v for k, v in row.items() if k != "updated_at"}
                                       for row in rows]
            assert normalized(restored[table]) == normalized(snapshot[table]), (
                f"BISCUIT-Auto {table} content not restored")
