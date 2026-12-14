"""Manual Brand Description editor, inspected against the live UI."""

from copy import deepcopy
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import expect

from src.modules.brand_core.pages.brand_core_page import BrandCorePage


class DescriptionPage(BrandCorePage):
    TEST_SLUG = "bddZxE1Ds3ca1mxAO4Wx"
    EMPTY_TEXT = "No description available. Click create or edit to add details."

    @property
    def card(self):
        return self.page.get_by_role("heading", name="Brand Description", exact=True).locator(
            "xpath=../../.."
        )

    @property
    def edit_button(self):
        return self.card.locator("button:has(svg.lucide-square-pen)")

    @property
    def dialog(self):
        return self.page.get_by_role("dialog", name="Brand Description", exact=True)

    @property
    def editor(self):
        return self.dialog.get_by_role("textbox", name="Brand description", exact=True)

    @property
    def markdown(self):
        return self.dialog.get_by_role("checkbox", name="Markdown Format", exact=True)

    def open(self, landing_url):
        assert urlsplit(landing_url).path == f"/{self.TEST_SLUG}/brand-brief", (
            "Brand Core tests require the BISCUIT-Auto workspace"
        )
        with self.page.expect_response(self._description_response) as pending:
            super().open(landing_url)
        response = pending.value
        assert response.ok
        self.saved = response.json()
        assert isinstance(self.saved, dict) and "description" in self.saved
        parts = urlsplit(response.url)
        brand_filter = parse_qs(parts.query)["id"][0]
        self._restore_url = f"{parts.scheme}://{parts.netloc}{parts.path}?id={brand_filter}"
        self._headers = {
            k: v for k, v in response.request.all_headers().items()
            if k.lower() in {"authorization", "apikey"}
        }
        expect(self.edit_button).to_be_visible()

    @staticmethod
    def _description_response(response):
        parts = urlsplit(response.url)
        return (
            parts.path == "/rest/v1/brands"
            and response.request.method == "GET"
            and "description" in parse_qs(parts.query).get("select", [""])[0].split(",")
        )

    def open_editor(self):
        self.edit_button.click()
        expect(self.dialog).to_be_visible()
        expect(self.editor).to_be_editable()

    def cancel(self, escape=False):
        if escape:
            self.page.keyboard.press("Escape")
        else:
            self.dialog.get_by_role("button", name="Cancel", exact=True).click()
        expect(self.dialog).to_be_hidden()

    def save(self):
        with self.page.expect_response(
            lambda r: r.request.method == "PATCH" and r.url == self._restore_url
        ) as pending:
            self.dialog.get_by_role("button", name="Save", exact=True).click()
        assert pending.value.ok, f"Description save failed: HTTP {pending.value.status}"
        expect(self.dialog).to_be_hidden()
        self.assert_ui_healthy()

    def snapshot(self):
        return deepcopy(self.saved)

    def restore(self, snapshot, landing_url):
        # Restore both observed PATCH fields exactly, including nulls and Markdown data.
        # API cleanup also works after a broken modal or an XSS assertion failure.
        payload = {k: snapshot[k] for k in ("description", "brand_brief_data")}
        response = self.page.request.patch(self._restore_url, headers=self._headers, data=payload)
        assert response.ok, f"Description cleanup failed: HTTP {response.status}"
        self.open(landing_url)
        assert self.saved == snapshot, "BISCUIT-Auto state was not restored exactly"

    def assert_no_horizontal_overflow(self):
        # Allow the responsive sidebar/card transition to settle after resizing.
        self.page.wait_for_function(
            "el => el.scrollWidth <= el.clientWidth + 1",
            arg=self.card.element_handle(),
            timeout=5000,
        )
        assert self.page.evaluate(
            "document.documentElement.scrollWidth <= window.innerWidth + 1"
        ), "Brand Core overflows the viewport"
        assert self.card.evaluate("el => el.scrollWidth <= el.clientWidth + 1"), (
            "Description content overflows its card"
        )
