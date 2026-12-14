"""Manual Matrix workflows and restoration of normalized/derived brand state."""
from __future__ import annotations

import json
import re
from copy import deepcopy
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError, expect
from src.core.base_page import BasePage


class MatrixPage(BasePage):
    SLUG = "bddZxE1Ds3ca1mxAO4Wx"
    BRAND_ID = "a8609737-d0d3-4f18-8e27-d0f837228ab2"
    PATH = "/differentiator-matrix"
    CONTENT = "Enter the description, differentiator, or unique mechanism details"
    TABLES = {"differentiator_matrices", "differentiator_items", "positioning_statements",
              "positioning_statement_targets", "differentiator_item_segment_values", "brand_groups"}

    def __init__(self, page):
        super().__init__(page)
        self.prefix = "QA-DM-" + uuid4().hex[:10]
        self.owned = {table: set() for table in self.TABLES}
        self.writes = []
        self.page.on("response", self._observe)

    def _observe(self, response):
        req = response.request
        table = urlsplit(response.url).path.rsplit("/", 1)[-1]
        if table == "differentiator_matrices" and req.method == "GET":
            self.api_base = response.url.split("/rest/v1/")[0] + "/rest/v1/"
            self.headers = {k: v for k, v in req.all_headers().items()
                            if k.lower() in {"authorization", "apikey"}}
        if table in self.TABLES and req.method in {"POST", "PATCH", "DELETE"}:
            self.writes.append({"table": table, "method": req.method,
                                "status": response.status, "body": req.post_data_json})
            if req.method == "POST" and response.ok:
                payload = req.post_data_json
                for row in payload if isinstance(payload, list) else [payload]:
                    if isinstance(row, dict) and row.get("id") and hasattr(self, "baseline"):
                        if row["id"] not in {r.get("id") for r in self.baseline.get(table, [])}:
                            self.owned[table].add(row["id"])
                try:
                    data = response.json()
                    for row in data if isinstance(data, list) else [data]:
                        if isinstance(row, dict) and row.get("id"):
                            if hasattr(self, "baseline") and row["id"] not in {
                                    r.get("id") for r in self.baseline.get(table, [])}:
                                self.owned[table].add(row["id"])
                except (ValueError, TypeError):
                    pass

    def open(self, landing_url):
        assert urlsplit(landing_url).path == f"/{self.SLUG}/brand-brief", "BISCUIT-Auto only"
        # Hydrate account feature flags on the authenticated entry screen before
        # mounting Matrix. Its drag setting is initialized from those flags.
        # This follows normal sidebar navigation; no flags are forced in tests.
        self.goto(landing_url)
        self.page.wait_for_load_state("networkidle")
        self.page.get_by_role("button", name="Differentiator Matrix", exact=True).click()
        expect(self.main.get_by_role("heading", name="Differentiator Matrix", exact=True)).to_be_visible()
        self.page.wait_for_load_state("networkidle")
        assert urlsplit(self.page.url).path == f"/{self.SLUG}{self.PATH}"
        assert hasattr(self, "headers"), "Matrix authenticated read not observed"

    @property
    def main(self):
        return self.page.locator("main")

    @property
    def dialog(self):
        return self.page.get_by_role("dialog").last

    @property
    def name(self):
        return self.dialog.locator("#name")

    @property
    def context(self):
        return self.dialog.locator("#context")

    @property
    def description(self):
        return self.dialog.get_by_placeholder(self.CONTENT, exact=True)

    def tab(self, name):
        # Customized Content/Position tabs include an accessible Override badge.
        self.dialog.get_by_role("tab", name=re.compile(r"^" + re.escape(name) + r"(?:\s+Override)?$")).click()

    def select(self, label, value):
        self.dialog.get_by_role("combobox", name=label, exact=True).click()
        self.page.get_by_role("option", name=value, exact=True).click()

    def add(self, name=None, *, level=1, parent=None, item_type="Product"):
        self.main.get_by_role("button", name="Add Item", exact=True).click()
        expect(self.name).to_be_visible()
        if item_type != "Product":
            self.select("Type", item_type)
        if level != 1:
            self.select("Level", str(level))
        if parent:
            self.select("Parent Item", parent)
        if name is not None:
            self.name.fill(name)

    def content(self, text, innovation=None, statement="Description", justification=None):
        self.tab("Content")
        self.dialog.get_by_role("radio", name=statement, exact=True).check()
        self.description.fill(text)
        if innovation is not None:
            self.dialog.get_by_role("combobox", name="Innovation Type", exact=False).click()
            self.page.get_by_role("option", name=innovation, exact=True).click()
        if justification is not None:
            button = self.dialog.get_by_role("button", name="Innovation Justification (Optional)", exact=True)
            if button.get_attribute("aria-expanded") != "true":
                button.click()
            self.dialog.get_by_placeholder("Explain why this innovation type was selected...", exact=True).fill(justification)

    def position(self, problem, teaching, outcome):
        self.tab("Position")
        for placeholder, value in (("e.g., You're spending money on marketing, but you can't tell what's actually working.", problem),
                                   ("What concept or approach do you teach?", teaching),
                                   ("What is the desired outcome for your audience?", outcome)):
            self.dialog.get_by_placeholder(placeholder, exact=True).fill(value)

    def dismiss_notifications(self):
        # Use stable toast IDs: indexed button locators can detach or retarget
        # as an older auto-expiring notification leaves the DOM.
        ids = self.page.get_by_role("alert").evaluate_all("es=>es.map(e=>e.id)")
        for notification_id in ids:
            toast = self.page.locator("[role='alert'][id=" + json.dumps(notification_id) + "]")
            try:
                toast.get_by_role("button").click(timeout=1500)
            except PlaywrightTimeoutError:
                # Natural expiry is a valid dismissal. A still-present blocked
                # notification remains a failure, rather than being ignored.
                expect(toast).to_have_count(0, timeout=15000)
            else:
                expect(toast).to_have_count(0, timeout=15000)
        expect(self.page.get_by_role("alert")).to_have_count(0, timeout=15000)

    def save(self, new=False):
        self.dismiss_notifications()
        with self.page.expect_response(lambda r: "/rest/v1/" in r.url
                                       and r.request.method in {"POST", "PATCH"}
                                       and urlsplit(r.url).path.rsplit("/", 1)[-1] in self.TABLES) as saved:
            self.dialog.get_by_role("button", name="Add Item" if new else "Save", exact=True).click()
        self.assert_response_ok(saved.value)
        expect(self.page.get_by_role("dialog")).to_have_count(0, timeout=25000)
        self.page.wait_for_load_state("networkidle")
        assert all(w["status"] < 400 for w in self.writes), "Matrix save request failed"

    def reject(self, message, new=False):
        self.dismiss_notifications()
        before = len(self.writes)
        self.dialog.get_by_role("button", name="Add Item" if new else "Save", exact=True).click()
        expect(self.page.get_by_role("alert").filter(has_text=message)).to_be_visible()
        self.page.wait_for_load_state("networkidle")
        assert len(self.writes) == before, "Rejected form persisted data"

    def cancel(self, escape=False):
        if escape:
            self.page.keyboard.press("Escape")
        else:
            self.dismiss_notifications()
            self.dialog.get_by_role("button", name="Cancel", exact=True).click()
        expect(self.page.get_by_role("dialog")).to_have_count(0)

    def card(self, row_id):
        return self.main.locator(f"#matrix-item-{row_id}")

    def edit(self, row):
        self.card(row["id"]).get_by_text(self.title(row), exact=True).click()
        expect(self.name).to_have_value(self.title(row))

    def create(self, suffix="A", **kwargs):
        name = self.prefix + "-" + suffix
        self.add(name, **kwargs)
        self.save(new=True)
        return self.named(name)

    def reload(self):
        self.page.reload()
        self.page.wait_for_load_state("networkidle")

    @property
    def visible_rows(self):
        return self.main.locator("[data-matrix-level]")

    def search(self, text):
        self.main.get_by_role("searchbox", name="Search matrix items", exact=True).fill(text)

    def filter(self, label, value):
        self.main.get_by_role("combobox", name=label, exact=True).click(timeout=30000)
        option = self.page.get_by_role("option", name=value, exact=True)
        expect(option).to_be_visible(timeout=15000)
        option.click(timeout=30000)
        self.page.keyboard.press("Escape")

    def visible_ids(self):
        return self.visible_rows.evaluate_all("es=>es.map(e=>e.id.replace('matrix-item-',''))")

    def delete_dialog(self, row):
        self.edit(row)
        self.dialog.get_by_role("button", name="Delete", exact=True).click()
        confirm = self.page.get_by_role("alertdialog", name="Delete Matrix Item", exact=True)
        expect(confirm).to_be_visible()
        expect(confirm.get_by_role("button", name="Delete", exact=True)).to_be_enabled(timeout=20000)
        return confirm

    def pick_up(self, row, target=None):
        handle = self.card(row["id"]).get_by_role("button", name="Drag to move or reorder this item", exact=True)
        handle.scroll_into_view_if_needed()
        if target:
            self.card(target["id"]).scroll_into_view_if_needed()
        hb = handle.bounding_box()
        assert hb and 0 <= hb["y"] <= self.page.viewport_size["height"]
        x, y = hb["x"] + hb["width"] / 2, hb["y"] + hb["height"] / 2
        self.page.mouse.move(x, y)
        self.page.mouse.down()
        self.page.mouse.move(x, y + 8, steps=3)
        expect(handle).to_have_attribute("aria-pressed", "true")
        return x

    def drop_on(self, row, target, allowed=True):
        x = self.pick_up(row, target)
        box = self.card(target["id"]).bounding_box()
        self.page.mouse.move(x, box["y"] + box["height"] / 2, steps=20)
        expect(self.card(target["id"])).to_have_class(re.compile("bg-blue" if allowed else "bg-red"))
        if allowed:
            with self.page.expect_response(lambda r: "/rest/v1/differentiator_items" in r.url and r.request.method in {"POST", "PATCH"}):
                self.page.mouse.up()
            expect(self.page.get_by_role("alert").filter(has_text="Item Moved")).to_be_visible(timeout=25000)
        else:
            self.page.mouse.up()
        expect(self.card(row["id"]).get_by_role("button", name="Drag to move or reorder this item", exact=True)).not_to_have_attribute("aria-pressed", "true")
        self.page.wait_for_load_state("networkidle")

    def promote(self, row):
        self.pick_up(row)
        banner = self.page.get_by_text("Drop here to promote to Level 1", exact=True)
        expect(banner).to_be_visible()
        box = banner.bounding_box()
        self.page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2, steps=20)
        with self.page.expect_response(lambda r: "/rest/v1/differentiator_items" in r.url and r.request.method in {"POST", "PATCH"}):
            self.page.mouse.up()
        expect(self.page.get_by_role("alert").filter(has_text="Item Moved")).to_be_visible(timeout=25000)
        self.page.wait_for_load_state("networkidle")

    def clone_draft(self):
        self.dismiss_notifications()
        self.main.get_by_role("button", name="Clone to Draft", exact=True).click()
        expect(self.main.get_by_role("button", name="Replace Draft", exact=True)).to_be_enabled(timeout=30000)
        expect(self.main.get_by_role("tab", name=re.compile(r"^Draft \("))).to_be_visible(timeout=15000)
        self.page.wait_for_load_state("networkidle")

    def version(self, name):
        self.main.get_by_role("tab", name=re.compile(r"^" + re.escape(name) + r" \(")).click()
        self.page.wait_for_load_state("networkidle")

    def seed_candidate(self, suffix):
        response = self.page.request.get(self.api_base.replace("/rest/v1/", "/auth/v1/user"), headers=self.headers)
        assert response.ok, f"Read authenticated identity: HTTP {response.status}"
        payload = {"brand_id": self.BRAND_ID, "user_id": response.json()["id"],
                   "name": self.prefix + "-" + suffix, "status": "candidate"}
        response = self.page.request.post(self.api_base + "brand_groups", data=payload,
            headers={**self.headers, "Prefer": "return=representation"})
        assert response.ok, f"Seed Candidate: HTTP {response.status}"
        row = response.json()[0]
        assert row["status"] == "candidate", "Never activate a Segment fixture"
        self.owned["brand_groups"].add(row["id"])
        return row

    def target(self, name):
        self.main.get_by_role("textbox", name="Segment / Persona", exact=True).click()
        self.page.get_by_role("option", name=name, exact=False).click()
        self.page.wait_for_load_state("networkidle")

    @staticmethod
    def title(row):
        return row[f"l{row['level']}"]

    def named(self, name):
        matches = [r for r in self.items() if self.title(r) == name and not r.get("deleted_at")]
        assert len(matches) == 1, f"Expected exactly one item {name!r}; got {len(matches)}"
        self.owned["differentiator_items"].add(matches[0]["id"])
        return matches[0]

    def rows(self, table, query):
        response = self.page.request.get(self.api_base + table + "?" + query, headers=self.headers)
        assert response.ok, f"Read {table}: HTTP {response.status}"
        return deepcopy(response.json())

    def items(self):
        mids = [r["id"] for r in self.rows("differentiator_matrices", f"select=id&brand_id=eq.{self.BRAND_ID}")]
        return self.related("differentiator_items", "matrix_id", mids)

    def related(self, table, column, ids):
        return self.rows(table, f"select=*&{column}=in.({','.join(sorted(ids))})&order=id.asc") if ids else []

    def content_row(self, row_id):
        item = next(r for r in self.items() if r["id"] == row_id)
        overrides = [r for r in self.related("differentiator_item_segment_values", "matrix_item_id", [row_id])
                     if r.get("segment_id") is None and not r.get("deleted_at")]
        assert len(overrides) <= 1, "Duplicate Default overrides"
        if overrides:
            for field in ("description", "positioning_element", "innovation", "innovation_justification"):
                if overrides[0].get(field) is not None:
                    item[field] = overrides[0][field]
        return item

    def positions(self, row_id):
        return [r for r in self.rows("positioning_statements", f"select=*&brand_id=eq.{self.BRAND_ID}&matrix_item_id=eq.{row_id}&order=id.asc")
                if not r.get("deleted_at")]

    def snapshot(self):
        state = {}
        for table in ("differentiator_matrices", "brand_groups", "brand_personas", "offer_core_stub"):
            state[table] = self.rows(table, f"select=*&brand_id=eq.{self.BRAND_ID}&order=id.asc")
        state["differentiator_items"] = self.related("differentiator_items", "matrix_id", [r["id"] for r in state["differentiator_matrices"]])
        state["positioning_statements"] = self.rows("positioning_statements", f"select=*&brand_id=eq.{self.BRAND_ID}&order=id.asc")
        state["positioning_statement_targets"] = self.related("positioning_statement_targets", "positioning_statement_id", [r["id"] for r in state["positioning_statements"]])
        state["differentiator_item_segment_values"] = self.related("differentiator_item_segment_values", "matrix_item_id", [r["id"] for r in state["differentiator_items"]])
        state["brands"] = self.rows("brands", f"select=id,settings,brand_brief_data&id=eq.{self.BRAND_ID}")
        return state

    def begin(self, artifact_dir):
        self.baseline = self.snapshot()
        path = Path(artifact_dir) / "state" / (self.prefix + ".json")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.baseline, indent=2))
        return self.baseline

    @staticmethod
    def normalize(rows):
        return sorted((json.dumps({k: v for k, v in r.items() if k != "updated_at"}, sort_keys=True)
                       for r in rows))

    def api_delete(self, table, column, ids):
        if ids:
            response = self.page.request.delete(self.api_base + table + f"?{column}=in.({','.join(sorted(ids))})", headers=self.headers)
            assert response.ok, f"Cleanup {table}: HTTP {response.status}"

    def restore(self, state):
        # Finish saves before unmounting. Always unmount and attempt restoration
        # even if the test left a dialog/failed operation pending.
        try:
            self.page.wait_for_load_state("networkidle", timeout=20000)
        finally:
            self.page.goto("about:blank")
            current = self.snapshot()
            oldids = lambda table: {r["id"] for r in state[table]}
            for row in current["differentiator_items"]:
                if row["id"] not in oldids("differentiator_items") and self.title(row).startswith(self.prefix):
                    self.owned["differentiator_items"].add(row["id"])
            # Any relations newly attached to an owned item are owned too, even
            # when the app returned minimal responses.
            item_ids = self.owned["differentiator_items"] - oldids("differentiator_items")
            pos_ids = {r["id"] for r in current["positioning_statements"] if r.get("matrix_item_id") in item_ids} - oldids("positioning_statements")
            self.owned["positioning_statements"].update(pos_ids)
            self.api_delete("positioning_statement_targets", "positioning_statement_id", pos_ids)
            self.api_delete("positioning_statements", "id", pos_ids)
            self.api_delete("differentiator_item_segment_values", "matrix_item_id", item_ids)
            self.api_delete("brand_groups", "id", self.owned["brand_groups"] - oldids("brand_groups"))
            # Deleting all owned items together permits parent-child FK handling.
            self.api_delete("differentiator_items", "id", item_ids)
            self.api_delete("differentiator_matrices", "id", self.owned["differentiator_matrices"] - oldids("differentiator_matrices"))
            for table in ("differentiator_matrices", "differentiator_items", "positioning_statements",
                          "positioning_statement_targets", "differentiator_item_segment_values"):
                existing = {r["id"]: r for r in current[table]}
                for row in state[table]:
                    assert row["id"] in existing, f"Original {table} row missing"
                    if self.normalize([row]) != self.normalize([existing[row["id"]]]):
                        payload = {k: v for k, v in row.items() if k not in {"id", "created_at", "updated_at"}}
                        response = self.page.request.patch(self.api_base + table + "?id=eq." + row["id"], headers=self.headers, data=payload)
                        assert response.ok, f"Restore {table}: HTTP {response.status}"
            restored = self.snapshot()
            for table, originals in state.items():
                # Matrix UI is barred from writing Brands. Changes to unrelated
                # Brief fields indicate a competing writer: report the conflict
                # without overwriting somebody else's edits during cleanup.
                assert self.normalize(restored[table]) == self.normalize(originals), f"State mismatch after cleanup: {table}"
