"""Focused regression coverage for Customers → Segments (manual CRUD only)."""

import re

import pytest
from playwright.sync_api import expect

pytestmark = [pytest.mark.customers, pytest.mark.e2e]


class OptionalSegmentValueNotCleared(AssertionError):
    """Only the independently confirmed omitted-clear-payload outcome is expected."""


@pytest.mark.mutating
def test_segment_minimal_create_candidate_and_reload(segments, segments_backup):
    """SEG-002: name-only create persists Candidate without invented required fields."""
    row = segments.create()
    assert row["status"] == "candidate"
    assert row["priority"] is None
    assert row["offer_stub_id"] is None
    assert row["assumptions"] == []
    segments.reload()
    segments.edit(row["name"])
    expect(segments.summary).to_have_value("")
    segments.status_step()
    expect(segments.priority).to_have_value("")
    expect(segments.dialog.get_by_role("combobox", name="Status", exact=True)).to_contain_text("Candidate")
    segments.cancel()


@pytest.mark.regression
@pytest.mark.parametrize("blank", ["", "   "], ids=["empty", "whitespace"])
def test_segment_name_required_before_advancing(segments, blank):
    """SEG-005: meaningful required-name validation, including whitespace."""
    before = segments.rows("brand_groups")
    segments.add(blank)
    expect(segments.dialog.get_by_role("button", name="Next", exact=True)).to_be_disabled()
    segments.name.press("Enter")
    expect(segments.name).to_be_visible()
    segments.cancel(escape=False)
    assert segments.rows("brand_groups") == before


@pytest.mark.mutating
@pytest.mark.parametrize("priority", ["1", "10"], ids=["minimum", "maximum"])
def test_segment_priority_endpoints_persist(segments, segments_backup, priority):
    """SEG-014: stated 1–10 boundaries persist in the editor and database."""
    row = segments.create()
    segments.edit(row["name"])
    segments.status_step()
    segments.priority.fill(priority)
    segments.save()
    assert segments.row_named(row["name"])["priority"] == int(priority)
    segments.reload()
    segments.edit(row["name"])
    segments.status_step()
    expect(segments.priority).to_have_value(priority)
    segments.cancel()


@pytest.mark.mutating
@pytest.mark.parametrize("entered,clamped", [("0", "1"), ("11", "10"), ("-1", "1")])
def test_segment_priority_outside_range_is_clamped(segments, segments_backup, entered, clamped):
    """SEG-015: the live NumberInput clamps out-of-range values on blur."""
    row = segments.create()
    segments.edit(row["name"])
    segments.status_step()
    segments.priority.fill(entered)
    segments.priority.blur()
    expect(segments.priority).to_have_value(clamped)
    segments.save()
    assert segments.row_named(row["name"])["priority"] == int(clamped)


@pytest.mark.mutating
def test_segment_wizard_back_navigation_and_cancel_discard(segments, segments_backup):
    """SEG-011/012: draft navigation keeps content; Escape discards every unsaved field."""
    row = segments.create(summary="Original summary")
    segments.edit(row["name"])
    segments.summary.fill("Unsaved summary")
    segments.next()
    segments.fill_editor("jtbd", "Unsaved job")
    segments.next()
    segments.priority.fill("4")
    segments.back()
    expect(segments.editor("jtbd")).to_have_text("Unsaved job")
    segments.back()
    expect(segments.summary).to_have_value("Unsaved summary")
    segments.cancel()
    assert segments.row_named(row["name"]) == row
    segments.reload()
    segments.edit(row["name"])
    expect(segments.summary).to_have_value("Original summary")
    segments.next()
    expect(segments.editor("jtbd")).to_have_text("")
    segments.cancel()


@pytest.mark.mutating
def test_segment_all_lenses_context_and_assumptions_roundtrip(segments, segments_backup):
    """SEG-003/019/020/021/022: every analysis field survives save, reload and editing."""
    row = segments.create(suffix="Café-日本-🎯", summary="Café 日本 🎯\nOperations leaders")
    segments.edit(row["name"])
    segments.next()
    segments.fill_editor("jtbd", "Predictable leads\nWithout hiring a new team")
    segments.fill_editor("traditional-variables", "B2B, 10–50 staff, India")
    segments.pair("innovation-details", "Sustaining innovation", "Explain reliability before purchase")
    segments.context()
    for field in segments.ANALYSIS:
        segments.pair(field, "Value: " + field, "Context: " + field)
    segments.dialog.get_by_role("combobox", name="Pursuit score", exact=True).click()
    segments.page.get_by_role("option", name="3 / 5", exact=True).click()
    for index in range(2):
        segments.dialog.get_by_role("button", name="Add assumption", exact=True).click()
        segments.pair(f"assumption-{index}", f"Budget assumption {index}", f"Validate assumption {index}")
    segments.next()
    segments.priority.fill("2")
    segments.save()
    saved = segments.row_named(row["name"])
    assert saved["pursuit_score"] == 3
    assert saved["priority"] == 2
    assert len(saved["assumptions"]) == 2
    segments.reload()
    segments.edit(row["name"])
    expect(segments.summary).to_have_value("Café 日本 🎯\nOperations leaders")
    segments.next()
    expect(segments.editor("jtbd")).to_contain_text("Predictable leads")
    expect(segments.editor("jtbd")).to_contain_text("Without hiring a new team")
    expect(segments.editor("traditional-variables")).to_have_text("B2B, 10–50 staff, India")
    segments.assert_pair("innovation-details", "Sustaining innovation", "Explain reliability before purchase")
    segments.context()
    for field in segments.ANALYSIS:
        segments.assert_pair(field, "Value: " + field, "Context: " + field)
    expect(segments.dialog.get_by_role("combobox", name="Pursuit score", exact=True)).to_contain_text("3 / 5")
    for index in range(2):
        segments.assert_pair(f"assumption-{index}", f"Budget assumption {index}", f"Validate assumption {index}")
    segments.cancel()
    # A targeted Summary update must preserve every hidden analysis object.
    segments.edit(row["name"])
    segments.summary.fill("Updated summary only")
    segments.status_step()
    segments.save()
    updated = segments.row_named(row["name"])
    for field in ("jtbd_details", "traditional_variables", "innovation_details", "validity",
                  "lens_scores", "pursuit", "assumptions", "pursuit_score", "priority"):
        assert updated[field] == saved[field], f"Summary edit changed {field}"


@pytest.mark.mutating
def test_segment_remove_middle_assumption_preserves_value_context_pairs(segments, segments_backup):
    """SEG-024: deleting a middle nested row must not swap or resurrect another row."""
    row = segments.create()
    segments.edit(row["name"])
    segments.next()
    segments.context()
    for index in range(3):
        segments.dialog.get_by_role("button", name="Add assumption", exact=True).click()
        segments.pair(f"assumption-{index}", f"Assumption {index}", f"Evidence {index}")
    segments.dialog.get_by_role("button", name="Remove", exact=True).nth(1).click()
    segments.dialog.get_by_role("button", name="Add assumption", exact=True).click()
    segments.pair("assumption-2", "Replacement assumption", "Replacement evidence")
    segments.next()
    segments.save()
    segments.reload()
    segments.edit(row["name"])
    segments.next()
    segments.context()
    for index, value, context in ((0, "Assumption 0", "Evidence 0"),
                                  (1, "Assumption 2", "Evidence 2"),
                                  (2, "Replacement assumption", "Replacement evidence")):
        segments.assert_pair(f"assumption-{index}", value, context)
    removes = segments.dialog.get_by_role("button", name="Remove", exact=True)
    for _ in range(3):
        removes.last.click()
    expect(removes).to_have_count(0)
    segments.next()
    segments.save()
    assert segments.row_named(row["name"])["assumptions"] == []


@pytest.mark.mutating
@pytest.mark.parametrize("field", [
    pytest.param("summary", marks=pytest.mark.xfail(
        reason="SEGMENTS-CLEAR-001 (unfiled): clearing Summary omits description from PATCH; old text returns",
        strict=True, raises=OptionalSegmentValueNotCleared)),
    pytest.param("priority", marks=pytest.mark.xfail(
        reason="SEGMENTS-CLEAR-002 (unfiled): clearing optional Priority omits it from PATCH; old value returns",
        strict=True, raises=OptionalSegmentValueNotCleared)),
    "jtbd",
])
def test_segment_clear_optional_content_persists(segments, segments_backup, field):
    """SEG-010: actual populated optional content clears without restoring stale values."""
    row = segments.create(summary="Summary to clear")
    segments.edit(row["name"])
    segments.next()
    segments.fill_editor("jtbd", "Job to clear")
    segments.next()
    segments.priority.fill("2")
    segments.save()
    segments.edit(row["name"])
    if field == "summary":
        segments.summary.fill("")
        expect(segments.summary).to_have_value("")
    segments.next()
    if field == "jtbd":
        segments.fill_editor("jtbd", "")
    segments.next()
    if field == "priority":
        segments.priority.fill("")
        expect(segments.priority).to_have_value("")
    segments.save()
    segments.reload()
    segments.edit(row["name"])
    if field == "summary":
        segments.summary.focus()
        if (segments.summary.input_value() == "Summary to clear"
                and segments.row_named(row["name"])["description"] == "Summary to clear"):
            raise OptionalSegmentValueNotCleared("Summary reverted after saving an empty value")
        expect(segments.summary).to_have_value("")
    segments.next()
    if field == "jtbd":
        expect(segments.editor("jtbd")).to_have_text("")
    segments.next()
    if field == "priority":
        segments.priority.focus()
        if (segments.priority.input_value() == "2"
                and segments.row_named(row["name"])["priority"] == 2):
            raise OptionalSegmentValueNotCleared("Optional Priority reverted after saving an empty value")
        expect(segments.priority).to_have_value("")
    segments.cancel()
    if field == "priority":
        assert segments.row_named(row["name"])["priority"] is None


@pytest.mark.mutating
def test_segment_membership_add_remove_and_shared_persona_integrity(segments, segments_backup):
    """SEG-029/030/031: one persona may belong to two segments without duplicate/lost joins."""
    a = segments.create("A")
    b = segments.create("B")
    p1 = segments.seed_fixture("brand_personas", a, "P1")
    p2 = segments.seed_fixture("brand_personas", a, "P2")
    segments.reload()
    segments.edit(a["name"])
    segments.toggle_member(p1["name"])
    segments.toggle_member(p2["name"])
    segments.status_step()
    segments.save()
    segments.edit(b["name"])
    segments.toggle_member(p1["name"])
    segments.status_step()
    segments.save()
    assert segments.members(a["id"]) == {p1["id"], p2["id"]}
    assert segments.members(b["id"]) == {p1["id"]}
    segments.reload()
    segments.edit(a["name"])
    expect(segments.dialog).to_contain_text(p1["name"])
    expect(segments.dialog).to_contain_text(p2["name"])
    segments.toggle_member(p1["name"])
    segments.status_step()
    segments.save()
    assert segments.members(a["id"]) == {p2["id"]}
    assert segments.members(b["id"]) == {p1["id"]}
    segments.edit(a["name"])
    segments.toggle_member(p2["name"])
    segments.status_step()
    segments.save()
    assert segments.members(a["id"]) == set()
    assert segments.members(b["id"]) == {p1["id"]}
    live_personas = {r["id"] for r in segments.rows("brand_personas") if not r["deleted_at"]}
    assert {p1["id"], p2["id"]} <= live_personas


@pytest.mark.mutating
def test_segment_delete_confirmation_cancel_and_membership_cleanup(segments, segments_backup):
    """TC_SEG_04 / SEG-040/041: explicit confirmation; deletion never deletes a shared persona."""
    row = segments.create()
    persona = segments.seed_fixture("brand_personas", row, "P1")
    segments.reload()
    segments.edit(row["name"])
    segments.toggle_member(persona["name"])
    segments.status_step()
    segments.save()
    confirm = segments.delete_confirmation(row["name"])
    assert segments.row_named(row["name"])["deleted_at"] is None
    confirm.get_by_role("button", name="Cancel", exact=True).click()
    expect(confirm).to_be_hidden()
    segments.reload()
    assert segments.members(row["id"]) == {persona["id"]}
    confirm = segments.delete_confirmation(row["name"])
    confirm.get_by_role("button", name="Continue", exact=True).click()
    expect(confirm).to_be_hidden(timeout=20000)
    segments.page.wait_for_load_state("networkidle")
    segments.reload()
    expect(segments.main.get_by_role("heading", name=row["name"], exact=True)).to_have_count(0)
    persisted = next(r for r in segments.rows("brand_groups") if r["id"] == row["id"])
    assert persisted["deleted_at"] is not None
    assert segments.members(row["id"]) == set()
    assert any(r["id"] == persona["id"] and r["deleted_at"] is None
               for r in segments.rows("brand_personas"))


@pytest.mark.mutating
def test_segment_status_inline_and_wizard_remain_consistent(segments, segments_backup):
    """SEG-035/036: cancel AI activation; roundtrip safe Candidate/Inactive transitions."""
    row = segments.create(summary="Keep this summary through status changes")
    status = segments.card(row["name"]).get_by_role("combobox", name="Segment status", exact=True)
    status.click()
    segments.page.get_by_role("option", name="Active", exact=True).click()
    activation = segments.page.get_by_role("dialog", name=re.compile(r"^Activate Segment"))
    expect(activation).to_be_visible()
    expect(activation).to_contain_text("AI Orchestrator")
    # Confirmation starts paid AI generation. Only cancellation is authorized.
    activation.get_by_role("button", name="Cancel", exact=True).click()
    expect(activation).to_be_hidden()
    expect(status).to_have_text("Candidate")
    assert segments.row_named(row["name"])["status"] == "candidate"
    segments.reload()
    segments.edit(row["name"])
    segments.status_step()
    wizard_status = segments.dialog.get_by_role("combobox", name="Status", exact=True)
    expect(wizard_status).to_contain_text("Candidate")
    wizard_status.click()
    segments.page.get_by_role("option", name="Inactive -- set aside", exact=True).click()
    segments.save()
    segments.reload()
    expect(status).to_have_text("Inactive")
    segments.set_safe_inline_status(row["name"], "Candidate")
    restored_status = segments.row_named(row["name"])
    assert restored_status["status"] == "candidate"
    assert restored_status["description"] == row["description"]
    assert restored_status["priority"] == row["priority"]


@pytest.mark.mutating
def test_segment_offer_stub_relation_and_filter_intersection(segments, segments_backup):
    """SEG-032/044: relation changes persist; filter shows only that stub's segments."""
    a = segments.create("A")
    b = segments.create("B")
    unassigned = segments.create("Unassigned")
    matrix_item = segments_backup["differentiator_items"][0]["id"]
    o1 = segments.seed_fixture("offer_core_stub", a, "O1", matrix_item)
    o2 = segments.seed_fixture("offer_core_stub", a, "O2", matrix_item)
    segments.reload()
    for row, stub in ((a, o1), (b, o2)):
        segments.edit(row["name"])
        segments.select_stub(stub["name"])
        segments.status_step()
        segments.save()
        assert segments.row_named(row["name"])["offer_stub_id"] == stub["id"]
    segments.reload()
    filter_box = segments.main.get_by_role("textbox", name="Offer Core Stub", exact=True)
    for stub, visible, absent in ((o1, a, b), (o2, b, a)):
        filter_box.click()
        segments.page.get_by_role("option", name=stub["name"], exact=True).click()
        expect(segments.main.get_by_role("heading", name=visible["name"], exact=True)).to_be_visible()
        expect(segments.main.get_by_role("heading", name=absent["name"], exact=True)).to_have_count(0)
        expect(segments.main.get_by_role("heading", name=unassigned["name"], exact=True)).to_have_count(0)
    filter_box.click()
    segments.page.get_by_role("option", name="All", exact=True).click()
    segments.edit(a["name"])
    segments.select_stub(o2["name"])
    segments.status_step()
    segments.save()
    segments.reload()
    assert segments.row_named(a["name"])["offer_stub_id"] == o2["id"]
    filter_box.click()
    segments.page.get_by_role("option", name=o1["name"], exact=True).click()
    expect(segments.main.get_by_role("heading", name="No segments match this offer core stub", exact=True)).to_be_visible()


@pytest.mark.mutating
def test_segment_more_than_ten_records_edit_the_correct_id(segments, segments_backup):
    """SEG-043/034: an item beyond ten remains reachable and editing it preserves other rows."""
    first = segments.create()
    rows = segments.seed_list(first, 10)
    segments.reload()
    for row in [first] + rows:
        expect(segments.main.get_by_role("heading", name=row["name"], exact=True)).to_be_visible()
    # List is newest-first: the UI-created record predates the ten fixtures.
    target = first
    segments.edit(target["name"])
    segments.summary.fill("Only the eleventh record was edited")
    segments.status_step()
    segments.save()
    segments.reload()
    persisted = {r["id"]: r for r in segments.rows("brand_groups")}
    assert persisted[target["id"]]["description"] == "Only the eleventh record was edited"
    for row in rows:
        assert persisted[row["id"]] == row


@pytest.mark.mutating
def test_segment_long_summary_see_more_toggle_preserves_content(segments, segments_backup):
    """TC_SEG_05: repeated See more/less remains usable and does not mutate saved content."""
    summary = "A buyer needs predictable leads and reliable delivery. " * 100
    row = segments.create(summary=summary)
    card = segments.card(row["name"])
    toggle = card.get_by_role("button", name=re.compile(r"^See (more|less)$", re.I))
    expect(toggle).to_be_visible()
    for _ in range(10):
        toggle.click()
    card.get_by_role("button", name="See more", exact=True).click()
    expect(card).to_contain_text(summary.strip())
    assert segments.row_named(row["name"]) == row


@pytest.mark.security
@pytest.mark.mutating
def test_segment_xss_and_sql_like_text_are_inert_and_preserved(segments, segments_backup):
    """SEG-055/057: actual stored plain fields remain inert on list, reload and edit."""
    xss = '<img src=x onerror="window.__segmentXss=1">'
    name = segments.prefix + " ' OR '1'='1 --"
    summary = xss + "\n<script>window.__segmentXss=1</script>"
    before_ids = {r["id"] for r in segments.rows("brand_groups")}
    segments.add(name, summary)
    segments.next()
    segments.next()
    segments.save()
    assert not segments.page.evaluate("Boolean(window.__segmentXss)")
    segments.reload()
    card = segments.card(name)
    expect(card).to_contain_text(xss)
    assert card.locator("script,img[onerror]").count() == 0
    assert not segments.page.evaluate("Boolean(window.__segmentXss)")
    saved = segments.row_named(name)
    assert saved["description"] == summary
    assert {r["id"] for r in segments.rows("brand_groups")} == before_ids | {saved["id"]}
    segments.edit(name)
    expect(segments.summary).to_have_value(summary)
    segments.cancel()


@pytest.mark.security
@pytest.mark.mutating
def test_segment_rich_paste_removes_executable_html_and_keeps_formatting(segments, segments_backup):
    """SEG-056: paste HTML through the real editor, then inspect persisted/reloaded rich text."""
    row = segments.create()
    segments.edit(row["name"])
    segments.next()
    editor = segments.editor("jtbd")
    editor.click()
    html = ('<p>Safe <strong>evidence</strong></p>'
            '<script>window.__segmentXss=1</script>'
            '<span onmouseover="window.__segmentXss=1">Visible text</span>'
            '<a href="javascript:window.__segmentXss=1">Unsafe link</a>')
    editor.evaluate("""(el, html) => {
        const data = new DataTransfer();
        data.setData('text/html', html);
        data.setData('text/plain', 'Safe evidence Visible text Unsafe link');
        el.dispatchEvent(new ClipboardEvent('paste', {clipboardData:data, bubbles:true, cancelable:true}));
    }""", html)
    expect(editor).to_contain_text("Safe evidence")
    expect(editor.locator("strong")).to_have_text("evidence")
    assert editor.locator("script,[onmouseover],a[href^='javascript:']").count() == 0
    assert not segments.page.evaluate("Boolean(window.__segmentXss)")
    segments.next()
    segments.save()
    segments.reload()
    segments.edit(row["name"])
    segments.next()
    expect(editor).to_contain_text("Safe evidence")
    expect(editor.locator("strong")).to_have_text("evidence")
    assert editor.locator("script,[onmouseover],a[href^='javascript:']").count() == 0
    assert not segments.page.evaluate("Boolean(window.__segmentXss)")
    segments.cancel()


@pytest.mark.accessibility
@pytest.mark.mutating
def test_segment_saved_code_block_and_mobile_wizard_remain_contained(segments, segments_backup):
    """UI BUG_43 / SEG-026/063: saved code is contained and wizard actions remain usable at 375px."""
    row = segments.create()
    segments.edit(row["name"])
    segments.next()
    editor = segments.editor("jtbd")
    segments.fill_editor("jtbd", "CODE_" + "X" * 200)
    editor.click()
    editor.locator("xpath=../../..").get_by_role("button", name="Code Block", exact=True).click()
    expect(editor.locator("pre")).to_be_visible()
    segments.next()
    segments.save()
    segments.reload()
    segments.edit(row["name"])
    segments.next()
    expect(editor.locator("pre")).to_be_visible()
    for width in (1440, 375):
        segments.page.set_viewport_size({"width": width, "height": 900 if width == 1440 else 812})
        editor.scroll_into_view_if_needed()
        segments.page.wait_for_function("""el => {
            const pre = el.querySelector('pre');
            const modal = el.closest('[role=dialog]');
            const box = modal.getBoundingClientRect();
            const p = pre.getBoundingClientRect();
            const style = getComputedStyle(pre);
            return box.left >= -1 && box.right <= innerWidth + 1
                && modal.scrollWidth <= modal.clientWidth + 1
                && p.left >= box.left && p.right <= box.right
                && (pre.scrollWidth <= pre.clientWidth + 1
                    || ['auto','scroll','hidden','clip'].includes(style.overflowX));
        }""", arg=editor.element_handle(), timeout=5000)
    segments.context()
    segments.dialog.get_by_role("button", name="Add assumption", exact=True).click()
    segments.fill_editor("assumption-0-value", "Mobile assumption remains editable")
    segments.next()
    expect(segments.priority).to_be_visible()
    segments.priority.focus()
    expect(segments.priority).to_be_focused()
    segments.cancel()


@pytest.mark.mutating
def test_segment_pursuit_score_options_and_endpoints_persist(segments, segments_backup):
    """SEG-017/018: score is a bounded 1–5 selector, independent of the 1–10 priority."""
    row = segments.create()
    for score in (1, 5):
        segments.edit(row["name"])
        segments.next()
        segments.context()
        field = segments.dialog.get_by_role("combobox", name="Pursuit score", exact=True)
        field.click()
        assert segments.page.get_by_role("option").all_text_contents() == [f"{i} / 5" for i in range(1, 6)]
        segments.page.get_by_role("option", name=f"{score} / 5", exact=True).click()
        segments.next()
        segments.save()
        assert segments.row_named(row["name"])["pursuit_score"] == score
        segments.reload()
        segments.edit(row["name"])
        segments.next()
        segments.context()
        expect(field).to_have_text(f"{score} / 5")
        segments.cancel()


@pytest.mark.regression
def test_segment_tabs_and_empty_suggestions_do_not_write_or_generate(segments):
    """SEG-001/045: viewing saved segments and suggestions is a read-only operation."""
    before = segments.rows("brand_groups")
    writes = []
    def record(request):
        if request.method in {"POST", "PATCH", "DELETE"} and (
            "/functions/v1/" in request.url
            or any(f"/rest/v1/{t}" in request.url for t in ("brand_groups", "brand_group_members"))
        ):
            writes.append((request.method, request.url))
    segments.page.on("request", record)
    try:
        segments.main.get_by_role("button", name="Suggestions", exact=True).click()
        segments.page.wait_for_load_state("networkidle")
        suggestions = [r for r in before if r["is_suggestion"] and not r["deleted_at"]]
        if not suggestions:
            expect(segments.main.get_by_role("heading", name="No suggestions yet", exact=True)).to_be_visible()
        segments.main.get_by_role("button", name="Segments", exact=True).click()
        segments.page.wait_for_load_state("networkidle")
        assert not writes, f"Viewing tabs unexpectedly dispatched writes/generation: {writes}"
        assert segments.rows("brand_groups") == before
    finally:
        segments.page.remove_listener("request", record)
