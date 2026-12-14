"""Approved Matrix manual editor plan DM-01–10 and DM-23."""
import pytest
from playwright.sync_api import expect

pytestmark = [pytest.mark.e2e, pytest.mark.mutating]




def test_minimal_item_and_unicode_context_persist(matrix, matrix_backup):
    """DM-01: manual creation is exactly once and survives a hard reload."""
    name = matrix.prefix + "-Café-日本語"
    matrix.add(name)
    matrix.context.fill("Café 日本語\nSecond line")
    matrix.save(new=True)
    row = matrix.named(name)
    matrix.reload()
    matrix.edit(row)
    expect(matrix.name).to_have_value(name)
    expect(matrix.context).to_have_value("Café 日本語\nSecond line")
    matrix.cancel()
    assert matrix.named(name)["context"] == "Café 日本語\nSecond line"


@pytest.mark.parametrize("invalid", ["", "   "], ids=["empty", "whitespace"])
def test_name_required_and_single_character_allowed(matrix, matrix_backup, invalid):
    """DM-02: reject missing names, without inventing a length minimum."""
    before = matrix.items()
    matrix.add(invalid)
    matrix.reject("Enter a name for this item", new=True)
    assert matrix.items() == before
    matrix.name.fill("A")
    matrix.save(new=True)
    row = matrix.named("A")
    matrix.reload()
    expect(matrix.card(row["id"])).to_contain_text("A")


def test_three_levels_preserve_parent_ids_paths_and_ancestor_names(matrix, matrix_backup):
    """DM-03: hierarchy is persisted, not merely visually nested."""
    root = matrix.create("Root")
    child = matrix.create("Child", level=2, parent=root["l1"])
    leaf = matrix.create("Leaf", level=3, parent=child["l2"])
    matrix.reload()
    child, leaf = matrix.named(child["l2"]), matrix.named(leaf["l3"])
    assert child["parent_id"] == root["id"]
    assert leaf["parent_id"] == child["id"]
    assert child["path"] == [root["id"], child["id"]]
    assert leaf["path"] == [root["id"], child["id"], leaf["id"]]
    assert leaf["l1"] == root["l1"] and leaf["l2"] == child["l2"]
    for row in (root, child, leaf):
        expect(matrix.card(row["id"])).to_be_visible()


def test_parent_required_and_flagship_forces_root_level(matrix, matrix_backup):
    """DM-04: lower levels cannot save without a parent; Flagship is pinned L1."""
    matrix.add(matrix.prefix + "-Flagship", level=2)
    matrix.reject("Choose a parent for this Level 2 item", new=True)
    matrix.select("Type", "Flagship")
    expect(matrix.dialog.get_by_role("combobox", name="Level", exact=True)).to_be_disabled()
    expect(matrix.dialog.get_by_role("combobox", name="Level", exact=True)).to_have_text("1")
    expect(matrix.dialog.get_by_role("combobox", name="Parent Item", exact=True)).to_be_disabled()
    matrix.save(new=True)
    row = matrix.named(matrix.prefix + "-Flagship")
    assert row["level"] == 1 and row["parent_id"] is None and row["type"] == "Flagship"


def populate_all(matrix, name):
    matrix.add(name)
    matrix.context.fill("Context before edit")
    matrix.content("Manual description 日本語", "Sustaining", "Differentiator", "Justification before edit")
    matrix.position("Slow reporting", "One shared source", "Clear decisions")
    matrix.save(new=True)
    return matrix.named(name)


def assert_content(matrix, row_id):
    content = matrix.content_row(row_id)
    assert content["description"] == "Manual description 日本語"
    assert content["positioning_element"] == "Differentiator"
    assert content["innovation"] == "Sustaining"
    assert content["innovation_justification"] == "Justification before edit"
    positions = matrix.positions(row_id)
    assert len(positions) == 1
    pos = positions[0]
    assert (pos["problem"], pos["teaching_concept"], pos["dream_outcome"]) == (
        "Slow reporting", "One shared source", "Clear decisions")
    targets = matrix.related("positioning_statement_targets", "positioning_statement_id", [pos["id"]])
    assert len(targets) == 1 and targets[0]["target_type"] == "all"


def test_completion_order_and_complete_position_persist(matrix, matrix_backup):
    """DM-05: prerequisites unlock fields; all manual content and targets persist."""
    name = matrix.prefix + "-Full"
    matrix.add(name)
    matrix.tab("Content")
    expect(matrix.dialog.get_by_role("combobox", name="Innovation Type", exact=True)).to_be_disabled()
    matrix.tab("Position")
    expect(matrix.dialog.get_by_role("textbox", name="Problem", exact=True)).to_be_disabled()
    matrix.content("Manual description 日本語", "Sustaining", "Differentiator", "Justification before edit")
    matrix.position("Slow reporting", "One shared source", "Clear decisions")
    matrix.save(new=True)
    row = matrix.named(name)
    matrix.reload()
    assert_content(matrix, row["id"])
    matrix.edit(row)
    matrix.tab("Content")
    expect(matrix.description).to_have_value("Manual description 日本語")
    matrix.tab("Position")
    expect(matrix.dialog.get_by_role("textbox", name="Problem", exact=False)).to_have_value("Slow reporting")


def test_rename_preserves_hidden_tabs_and_position_target(matrix, matrix_backup):
    """DM-06: structural edit does not silently drop content held in other tabs."""
    row = populate_all(matrix, matrix.prefix + "-Before")
    before_targets = matrix.related("positioning_statement_targets", "positioning_statement_id", [matrix.positions(row["id"])[0]["id"]])
    matrix.edit(row)
    matrix.name.fill(matrix.prefix + "-After")
    matrix.save()
    matrix.reload()
    assert matrix.named(matrix.prefix + "-After")["id"] == row["id"]
    assert_content(matrix, row["id"])
    targets = matrix.related("positioning_statement_targets", "positioning_statement_id", [matrix.positions(row["id"])[0]["id"]])
    # Saving a Position replaces target join rows. Preserve the relationship,
    # not the server-generated join row ID/timestamps.
    target_keys = lambda rows: sorted((r["positioning_statement_id"], r["target_type"], r["target_id"] or "") for r in rows)
    assert target_keys(targets) == target_keys(before_targets)


@pytest.mark.parametrize("field", ["context", "justification"])
def test_optional_populated_fields_clear_and_stay_empty(matrix, matrix_backup, field):
    """DM-07: clear actual stored content, then verify UI and normalized record."""
    row = populate_all(matrix, matrix.prefix + "-Clear")
    matrix.edit(row)
    if field == "context":
        matrix.context.fill("")
    else:
        matrix.content("Manual description 日本語", justification="")
    matrix.save()
    matrix.reload()
    current = matrix.content_row(row["id"])
    assert not current["context" if field == "context" else "innovation_justification"]
    matrix.edit(row)
    if field == "context":
        expect(matrix.context).to_have_value("")
    else:
        matrix.tab("Content")
        matrix.dialog.get_by_role("button", name="Innovation Justification (Optional)", exact=True).click()
        expect(matrix.dialog.get_by_placeholder("Explain why this innovation type was selected...", exact=True)).to_have_value("")


def test_cancel_new_and_escape_existing_discard_all_tabs(matrix, matrix_backup):
    """DM-08: cancellation cannot persist new or partially edited data."""
    row = matrix.create()
    before = matrix.snapshot()
    writes = len(matrix.writes)
    matrix.add(matrix.prefix + "-Discard")
    matrix.content("Unsaved", "Radical")
    matrix.position("P", "T", "O")
    matrix.cancel()
    matrix.edit(row)
    matrix.name.fill(matrix.prefix + "-DiscardRename")
    matrix.content("Unsaved existing", "Sustaining")
    matrix.cancel(escape=True)
    matrix.reload()
    assert len(matrix.writes) == writes
    after = matrix.snapshot()
    for table in before:
        assert matrix.normalize(after[table]) == matrix.normalize(before[table])


@pytest.mark.security
def test_stored_injection_like_text_is_inert_and_does_not_change_other_rows(matrix, matrix_backup):
    """DM-09: inert rendering and exact state integrity, not a SQLi/RLS claim."""
    dialogs = []
    matrix.page.on("dialog", lambda d: (dialogs.append(d.type), d.dismiss()))
    payload = '<img src=x onerror=alert(1)> \' OR 1=1 --'
    name = matrix.prefix + payload
    before = matrix.items()
    matrix.add(name)
    matrix.context.fill(payload)
    matrix.content(payload)
    matrix.save(new=True)
    row = matrix.named(name)
    matrix.reload()
    expect(matrix.card(row["id"])).to_contain_text(payload)
    assert matrix.card(row["id"]).locator("script, img[onerror], [onload]").count() == 0
    assert not dialogs
    assert matrix.content_row(row["id"])["description"] == payload
    originals = {r["id"] for r in before}
    assert matrix.normalize([r for r in matrix.items() if r["id"] in originals]) == matrix.normalize(before)




def test_partial_position_and_removed_prerequisite_rejected_without_losing_draft(matrix, matrix_backup):
    """DM-23: Position is complete or empty; invalid saves retain recoverable input."""
    row = matrix.create()
    matrix.edit(row)
    matrix.content("Manual description", "Sustaining")
    matrix.position("Problem draft", "", "")
    matrix.reject("Fill in Problem, Teaching Concept and Dream Outcome")
    assert not matrix.positions(row["id"])
    matrix.position("Problem draft", "Teaching", "Outcome")
    matrix.save()
    matrix.edit(row)
    matrix.tab("Content")
    matrix.description.fill("")
    matrix.reject("Innovation Type needs a Description")
    matrix.tab("Position")
    expect(matrix.dialog.get_by_role("textbox", name="Problem", exact=False)).to_have_value("Problem draft")
    matrix.cancel(escape=True)
    matrix.reload()
    assert matrix.content_row(row["id"])["description"] == "Manual description"
    assert matrix.positions(row["id"])[0]["problem"] == "Problem draft"
