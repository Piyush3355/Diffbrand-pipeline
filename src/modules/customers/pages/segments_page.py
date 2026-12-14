"""Manual Segments wizard and brand-scoped persistence/cleanup contract."""

from __future__ import annotations

from copy import deepcopy
from urllib.parse import urlsplit
from uuid import uuid4

from playwright.sync_api import Locator, TimeoutError as PlaywrightTimeoutError, expect

from src.core.base_page import BasePage


class SegmentsPage(BasePage):
    PATH = "/segments"
    SLUG = "bddZxE1Ds3ca1mxAO4Wx"
    BRAND_ID = "a8609737-d0d3-4f18-8e27-d0f837228ab2"
    ANALYSIS = (
        "validity", "lens-offer_fit", "lens-organizational_capacity",
        "lens-segment_characteristics", "lens-competitive_strategic_context", "pursuit",
    )

    def __init__(self, page):
        super().__init__(page)
        self.prefix = f"QA-SEG-{uuid4().hex[:10]}"
        self.owned: dict[str, set[str]] = {}
        self.page.on("response", self._observe)

    def _observe(self, response):
        if response.request.method == "GET" and "/rest/v1/brand_groups?" in response.url:
            self.api_base = response.url.split("/rest/v1/")[0] + "/rest/v1/"
            self.headers = {k: v for k, v in response.request.all_headers().items()
                            if k.lower() in {"authorization", "apikey"}}
        if response.request.method == "POST" and "/rest/v1/brand_groups?" in response.url and response.ok:
            rows = response.json()
            for row in rows if isinstance(rows, list) else [rows]:
                if row.get("name", "").startswith(self.prefix):
                    self.owned.setdefault("brand_groups", set()).add(row["id"])

    def open(self, landing_url):
        assert urlsplit(landing_url).path == f"/{self.SLUG}/brand-brief", "Only BISCUIT-Auto is authorized"
        self.goto_workspace_path(self.PATH, landing_url)
        expect(self.page.locator("main").get_by_role("heading", name="Segments", exact=True)).to_be_visible()
        self.page.wait_for_load_state("networkidle")
        assert urlsplit(self.page.url).path == f"/{self.SLUG}/segments"
        assert hasattr(self, "api_base"), "Segments read contract not observed"

    @property
    def main(self):
        return self.page.locator("main")

    @property
    def dialog(self):
        return self.page.get_by_role("dialog").last

    @property
    def name(self):
        return self.dialog.locator("#segment-name")

    @property
    def summary(self):
        return self.dialog.locator("#segment-summary")

    @property
    def priority(self):
        return self.dialog.get_by_role("textbox", name="Priority (1-10)", exact=True)

    @property
    def save_button(self):
        return self.dialog.get_by_role("button", name="Save Segment", exact=True).or_(
            self.dialog.get_by_role("button", name="Save Changes", exact=True))

    def add(self, name=None, summary=None):
        self.main.get_by_role("button", name="Add", exact=True).click()
        expect(self.name).to_be_visible()
        if name is not None:
            self.name.fill(name)
        if summary is not None:
            self.summary.fill(summary)

    def next(self):
        self.dialog.get_by_role("button", name="Next", exact=True).click()

    def back(self):
        self.dialog.get_by_role("button", name="Back", exact=True).click()

    def characterization(self):
        self.dialog.get_by_role("button", name="Characterization Three lenses", exact=False).click()
        expect(self.editor("jtbd")).to_be_visible()

    def status_step(self):
        self.dialog.get_by_role("button", name="Status & Priority Commit or hold", exact=False).click()
        expect(self.priority).to_be_visible()

    def context(self):
        self.dialog.get_by_role("button", name="Context", exact=True).first.click()
        expect(self.editor("validity-value")).to_be_visible()

    def editor(self, field) -> Locator:
        return self.dialog.locator(f"[contenteditable=true][id='segment-{field}']")

    def fill_editor(self, field, text):
        editor = self.editor(field)
        editor.scroll_into_view_if_needed()
        editor.fill(text)

    def pair(self, field, value, context):
        self.fill_editor(field + "-value", value)
        group = self.editor(field + "-value").locator("xpath=../../../../..")
        group.get_by_role("button", name="Context", exact=True).click()
        self.fill_editor(field + "-context", context)
        self.editor(field + "-context").locator("xpath=../../../../..").get_by_role(
            "button", name="Value", exact=True).click()

    def assert_pair(self, field, value, context):
        expect(self.editor(field + "-value")).to_contain_text(value)
        self.editor(field + "-value").locator("xpath=../../../../..").get_by_role(
            "button", name="Context", exact=True).click()
        expect(self.editor(field + "-context")).to_contain_text(context)
        self.editor(field + "-context").locator("xpath=../../../../..").get_by_role(
            "button", name="Value", exact=True).click()

    def cancel(self, escape=True):
        if escape:
            self.page.keyboard.press("Escape")
        else:
            self.dialog.get_by_role("button", name="Close", exact=True).click()
        expect(self.dialog).to_be_hidden()

    def save(self):
        with self.page.expect_response(lambda r: "/rest/v1/brand_groups" in r.url
                                       and r.request.method in {"POST", "PATCH"}) as saved:
            self.save_button.click()
        self.assert_response_ok(saved.value)
        expect(self.dialog).to_be_hidden(timeout=15000)
        self.page.wait_for_load_state("networkidle")
        for row in self.rows("brand_groups"):
            if row["name"].startswith(self.prefix):
                self.owned.setdefault("brand_groups", set()).add(row["id"])

    def create(self, suffix="A", summary=""):
        name = self.prefix + "-" + suffix
        self.add(name, summary)
        self.next()
        self.next()
        self.save()
        return self.row_named(name)

    def row_named(self, name):
        matches = [row for row in self.rows("brand_groups") if row["name"] == name and not row["deleted_at"]]
        assert len(matches) == 1, f"Expected one segment named {name!r}, found {len(matches)}"
        return matches[0]

    def card(self, name):
        return self.main.get_by_role("heading", name=name, exact=True).locator(
            "xpath=ancestor::div[.//button[.//*[contains(@class, 'lucide-pen')]]][1]")

    def edit(self, name):
        self.card(name).locator("button:has(svg.lucide-pen)").click()
        expect(self.name).to_be_visible()
        expect(self.name).to_have_value(name)

    def reload(self):
        self.page.reload()
        self.page.wait_for_load_state("networkidle")

    def seed_fixture(self, table, owner, suffix, primary_matrix=None):
        """Seed only small dependency rows; no questionnaire or model calls."""
        assert table in {"brand_personas", "offer_core_stub"}
        assert owner["brand_id"] == self.BRAND_ID
        payload = {"name": self.prefix + "-" + suffix, "brand_id": self.BRAND_ID,
                   "user_id": owner["user_id"]}
        if table == "brand_personas":
            # This flag is required by the wizard's actual persona query. The
            # synthetic fixture is inserted directly, without AI generation.
            payload.update(role="QA Buyer", persona_data={}, is_ai_generated=True)
        else:
            assert primary_matrix, "Offer stub fixture requires an existing brand Matrix item"
            payload["primary_matrix"] = primary_matrix
        response = self.page.request.post(self.api_base + table,
            headers={**self.headers, "Prefer": "return=representation"}, data=payload)
        assert response.ok, f"Fixture {table}: HTTP {response.status}"
        row = response.json()[0]
        self.owned.setdefault(table, set()).add(row["id"])
        return row

    def seed_list(self, owner, count):
        payload = [{"name": f"{self.prefix}-List-{i:02d}", "description": f"List fixture {i}",
                    "brand_id": self.BRAND_ID, "user_id": owner["user_id"], "status": "candidate"}
                   for i in range(count)]
        response = self.page.request.post(self.api_base + "brand_groups",
            headers={**self.headers, "Prefer": "return=representation"}, data=payload)
        assert response.ok, f"Segment list fixtures: HTTP {response.status}"
        rows = response.json()
        self.owned.setdefault("brand_groups", set()).update(row["id"] for row in rows)
        return rows

    def toggle_member(self, name):
        self.dialog.get_by_role("combobox", name="Member Personas", exact=True).click()
        self.page.get_by_role("option", name=name, exact=False).click()
        if self.page.get_by_role("option").count():
            self.page.keyboard.press("Escape")

    def members(self, group_id):
        ids = [row["persona_id"] for row in self.rows(
            "brand_group_members", f"select=persona_id&group_id=eq.{group_id}")]
        assert len(ids) == len(set(ids)), "Duplicate persisted persona membership"
        return set(ids)

    def select_stub(self, name):
        self.dialog.get_by_role("combobox", name="Offer Core Stub", exact=True).click()
        self.page.get_by_role("option", name=name, exact=True).click()

    def delete_confirmation(self, name):
        self.card(name).locator("button:has(svg.lucide-trash2)").click()
        confirm = self.page.get_by_role("alertdialog", name="Delete Segment", exact=True)
        expect(confirm).to_be_visible()
        expect(confirm.get_by_role("button", name="Continue", exact=True)).to_be_enabled(timeout=20000)
        return confirm

    def set_safe_inline_status(self, name, status):
        assert status in {"Candidate", "Inactive"}, "Active confirmation invokes paid AI"
        field = self.card(name).get_by_role("combobox", name="Segment status", exact=True)
        field.click()
        with self.page.expect_response(lambda r: "/rest/v1/brand_groups?" in r.url
                                       and r.request.method == "PATCH") as changed:
            self.page.get_by_role("option", name=status, exact=True).click()
        self.assert_response_ok(changed.value)
        expect(field).to_have_text(status)
        self.page.wait_for_load_state("networkidle")

    def rows(self, table, query=None):
        query = query or f"select=*&brand_id=eq.{self.BRAND_ID}&order=id.asc"
        response = self.page.request.get(self.api_base + table + "?" + query, headers=self.headers)
        assert response.ok, f"Read {table}: HTTP {response.status}"
        return deepcopy(response.json())

    def snapshot(self):
        state = {table: self.rows(table) for table in ("brand_groups", "brand_personas", "offer_core_stub",
                                                      "differentiator_matrices")}
        state["brand_group_members"] = self.rows(
            "brand_group_members", "select=*,brand_groups!inner(brand_id)&brand_groups.brand_id=eq."
            + self.BRAND_ID + "&order=id.asc")
        for row in state["brand_group_members"]:
            row.pop("brand_groups", None)
        matrix_ids = ",".join(row["id"] for row in state["differentiator_matrices"])
        state["differentiator_items"] = self.rows(
            "differentiator_items", f"select=*&matrix_id=in.({matrix_ids})&order=id.asc") if matrix_ids else []
        state["brief"] = self.rows("brands", f"select=brand_brief_data&id=eq.{self.BRAND_ID}")
        return state

    @staticmethod
    def comparable(row):
        return {k: v for k, v in row.items() if k != "updated_at"}

    def restore(self, state):
        settle_error = None
        try:
            self.page.wait_for_load_state("networkidle", timeout=15000)
        except PlaywrightTimeoutError as error:
            # Still restore after a failed/hung save; report the timeout after
            # cleanup rather than abandoning the shared brand in modified state.
            settle_error = error
        finally:
            self.page.goto("about:blank")
        current = self.snapshot()
        for table in ("brand_groups", "brand_personas", "offer_core_stub"):
            original_ids = {r["id"] for r in state[table]}
            for row in current[table]:
                if row["id"] not in original_ids and row["name"].startswith(self.prefix):
                    self.owned.setdefault(table, set()).add(row["id"])
        # Remove joins to owned groups before their parent rows.
        group_ids = self.owned.get("brand_groups", set())
        old_member_ids = {r["id"] for r in state["brand_group_members"]}
        for row in current["brand_group_members"]:
            if row["id"] not in old_member_ids and row.get("group_id") in group_ids:
                self.owned.setdefault("brand_group_members", set()).add(row["id"])
        for table in ("brand_group_members", "brand_groups", "brand_personas", "offer_core_stub"):
            for row_id in self.owned.get(table, set()):
                assert row_id not in {r["id"] for r in state[table]}, "Cannot delete an original row"
                response = self.page.request.delete(self.api_base + table + "?id=eq." + row_id, headers=self.headers)
                assert response.ok, f"Cleanup {table}: HTTP {response.status}"
        # Restore original rows only if application synchronization changed them.
        for table, originals in state.items():
            if table == "brief":
                continue
            existing = {row["id"]: row for row in current[table]}
            for row in originals:
                assert row["id"] in existing, f"Original {table} row was deleted"
                if self.comparable(existing[row["id"]]) != self.comparable(row):
                    payload = {k: v for k, v in row.items() if k not in
                               {"id", "brand_id", "user_id", "matrix_id", "created_at", "updated_at"}}
                    response = self.page.request.patch(self.api_base + table + "?id=eq." + row["id"],
                                                       headers=self.headers, data=payload)
                    assert response.ok, f"Restore {table}: HTTP {response.status}"
        if current["brief"] != state["brief"]:
            response = self.page.request.patch(self.api_base + f"brands?id=eq.{self.BRAND_ID}",
                                               headers=self.headers, data=state["brief"][0])
            assert response.ok, f"Restore Brief: HTTP {response.status}"
        restored = self.snapshot()
        for table in state:
            normalize = lambda rows: [self.comparable(row) for row in rows]
            assert normalize(restored[table]) == normalize(state[table]), f"Original {table} content not restored"
        if settle_error is not None:
            raise AssertionError("State restored, but browser traffic did not settle before cleanup") from settle_error
