"""Delete confirmation, cancellation and owned subtree/Position cleanup."""
import pytest
from playwright.sync_api import expect

pytestmark = [pytest.mark.e2e, pytest.mark.mutating]


def test_delete_cancel_then_owned_subtree_removes_only_descendants_and_positions(matrix, matrix_backup):
    """DM-20 / TC_269: disclosed child deletion preserves unrelated brand rows."""
    parent = matrix.create("Parent")
    child = matrix.create("Child", level=2, parent=parent["l1"])
    matrix.edit(child)
    matrix.content("Child description", "Sustaining")
    matrix.position("Problem", "Teaching", "Outcome")
    matrix.save()
    ids = {parent["id"], child["id"]}
    pos = matrix.positions(child["id"])
    assert len(pos) == 1
    before = matrix.snapshot()
    confirm = matrix.delete_dialog(parent)
    expect(confirm).to_contain_text("delete all sub-rows")
    confirm.get_by_role("button", name="Cancel", exact=True).click()
    matrix.cancel(escape=True)
    assert matrix.normalize(matrix.items()) == matrix.normalize(before["differentiator_items"])
    confirm = matrix.delete_dialog(parent)
    with matrix.page.expect_response(lambda r: "/rest/v1/differentiator_items" in r.url and r.request.method in {"PATCH", "DELETE"}):
        confirm.get_by_role("button", name="Delete", exact=True).click()
    expect(confirm).to_be_hidden(timeout=20000)
    expect(matrix.page.get_by_role("dialog")).to_have_count(0)
    matrix.reload()
    rows = matrix.items()
    assert all(r.get("deleted_at") for r in rows if r["id"] in ids)
    assert len([r for r in rows if r["id"] in ids]) == 2
    assert not matrix.positions(child["id"])
    assert not matrix.related("positioning_statement_targets", "positioning_statement_id", [pos[0]["id"]])
    assert matrix.normalize([r for r in rows if r["id"] not in ids]) == matrix.normalize([r for r in before["differentiator_items"] if r["id"] not in ids])
