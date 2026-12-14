"""Default inheritance and independent segment overrides in an isolated Draft."""
import pytest
from playwright.sync_api import expect

pytestmark = [pytest.mark.e2e, pytest.mark.mutating]


def check_values(matrix, row, description, problem):
    matrix.edit(row)
    matrix.tab("Content")
    expect(matrix.description).to_have_value(description)
    matrix.tab("Position")
    expect(matrix.dialog.get_by_role("textbox", name="Problem", exact=False)).to_have_value(problem)
    matrix.cancel()


def revert_dialog(matrix):
    matrix.dialog.get_by_role("button", name="Revert to Default", exact=True).click()
    confirm = matrix.page.get_by_role("alertdialog", name="Revert to Default?", exact=True)
    expect(confirm).to_be_visible()
    return confirm


def confirm_revert(matrix):
    confirm = revert_dialog(matrix)
    confirm.get_by_role("button", name="Revert to Default", exact=True).click()
    expect(confirm).to_be_hidden(timeout=20000)
    matrix.page.wait_for_load_state("networkidle")


def test_draft_segment_overrides_isolate_targets_and_revert_content_position_independently(matrix, matrix_backup):
    """TC_DM_010: A customization survives Default edits; B inherits; reverts are independent."""
    assert not any(r["status"] == "draft" for r in matrix_backup["differentiator_matrices"]), "Preserve an existing Draft before this scenario"
    root = matrix.create("Inheritance")
    matrix.edit(root)
    matrix.content("Default description", "Sustaining")
    matrix.position("Default problem", "Default teaching", "Default outcome")
    matrix.save()
    active_before = matrix.snapshot()
    a = matrix.seed_candidate("TargetA")
    b = matrix.seed_candidate("TargetB")
    matrix.clone_draft()
    matrix.reload()
    matrix.version("Draft")
    draft = next(r for r in matrix.rows("differentiator_matrices", f"select=*&brand_id=eq.{matrix.BRAND_ID}") if r["status"] == "draft")
    copy = next(r for r in matrix.items() if r["matrix_id"] == draft["id"] and matrix.title(r) == matrix.title(root))

    matrix.target(a["name"])
    check_values(matrix, copy, "Default description", "Default problem")
    matrix.edit(copy)
    matrix.content("A customized description", "Radical", "Differentiator")
    matrix.position("A problem", "A teaching", "A outcome")
    matrix.save()
    matrix.reload()
    matrix.version("Draft")
    matrix.target(a["name"])
    check_values(matrix, copy, "A customized description", "A problem")
    matrix.target(b["name"])
    check_values(matrix, copy, "Default description", "Default problem")
    matrix.target("Default")
    check_values(matrix, copy, "Default description", "Default problem")
    matrix.edit(copy)
    matrix.content("Updated Default description", "Sustaining")
    matrix.position("Updated Default problem", "Updated Default teaching", "Updated Default outcome")
    matrix.save()
    matrix.target(b["name"])
    check_values(matrix, copy, "Updated Default description", "Updated Default problem")
    matrix.target(a["name"])
    check_values(matrix, copy, "A customized description", "A problem")

    matrix.edit(copy)
    matrix.tab("Content")
    before_cancel, writes = matrix.snapshot(), len(matrix.writes)
    revert_dialog(matrix).get_by_role("button", name="Cancel", exact=True).click()
    expect(matrix.description).to_have_value("A customized description")
    assert len(matrix.writes) == writes
    after_cancel = matrix.snapshot()
    for table in before_cancel:
        assert matrix.normalize(after_cancel[table]) == matrix.normalize(before_cancel[table])
    confirm_revert(matrix)
    expect(matrix.description).to_have_value("Updated Default description")
    matrix.tab("Position")
    expect(matrix.dialog.get_by_role("textbox", name="Problem", exact=False)).to_have_value("A problem")
    confirm_revert(matrix)
    expect(matrix.dialog.get_by_role("textbox", name="Problem", exact=False)).to_have_value("Updated Default problem")
    matrix.cancel()
    matrix.reload()
    matrix.version("Draft")
    matrix.target(a["name"])
    check_values(matrix, copy, "Updated Default description", "Updated Default problem")

    overrides = matrix.related("differentiator_item_segment_values", "matrix_item_id", [copy["id"]])
    assert not [r for r in overrides if r.get("segment_id") in {a["id"], b["id"]} and not r.get("deleted_at")]
    positions = matrix.positions(copy["id"])
    assert len(positions) == 1 and positions[0]["problem"] == "Updated Default problem"
    targets = matrix.related("positioning_statement_targets", "positioning_statement_id", [r["id"] for r in positions])
    assert len(targets) == 1 and targets[0]["target_type"] == "all"
    groups = matrix.rows("brand_groups", f"select=id,status&brand_id=eq.{matrix.BRAND_ID}")
    assert all(r["status"] == "candidate" for r in groups if r["id"] in {a["id"], b["id"]})
    active_ids = {r["id"] for r in active_before["differentiator_items"]}
    assert matrix.normalize([r for r in matrix.items() if r["id"] in active_ids]) == matrix.normalize(active_before["differentiator_items"])
    active_positions = matrix.related("positioning_statements", "matrix_item_id", active_ids)
    assert matrix.normalize(active_positions) == matrix.normalize(active_before["positioning_statements"])
    active_targets = matrix.related("positioning_statement_targets", "positioning_statement_id", [r["id"] for r in active_positions])
    assert matrix.normalize(active_targets) == matrix.normalize(active_before["positioning_statement_targets"])
    active_matrix_ids = {r["id"] for r in active_before["differentiator_matrices"]}
    matrices = matrix.rows("differentiator_matrices", f"select=*&brand_id=eq.{matrix.BRAND_ID}")
    assert matrix.normalize([r for r in matrices if r["id"] in active_matrix_ids]) == matrix.normalize(active_before["differentiator_matrices"])
