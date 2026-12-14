"""Matrix completion integrity and permitted/forbidden structural moves."""
import pytest
from playwright.sync_api import expect

pytestmark = [pytest.mark.e2e, pytest.mark.mutating]


def test_children_first_and_reverse_clearing_preserve_complete_ancestors(matrix, matrix_backup):
    """DM-19: parent completion and descendant clearing obey the same dependency."""
    parent = matrix.create("Parent")
    child = matrix.create("Child", level=2, parent=parent["l1"])
    matrix.edit(parent)
    matrix.tab("Content")
    expect(matrix.description).to_be_disabled()
    expect(matrix.dialog.get_by_text("Fill the description of 1 child row first", exact=False)).to_be_visible()
    matrix.cancel()
    matrix.edit(child)
    matrix.content("Completed child")
    matrix.save()
    matrix.edit(parent)
    matrix.content("Completed parent")
    matrix.save()
    matrix.edit(child)
    matrix.tab("Content")
    matrix.description.fill("")
    matrix.reject("Clear the description of the parent row")
    matrix.cancel(escape=True)
    matrix.add(matrix.prefix + "-Incomplete", level=2, parent=parent["l1"])
    matrix.reject("The parent already has a description", new=True)
    matrix.cancel(escape=True)
    matrix.edit(parent)
    matrix.content("")
    matrix.save()
    matrix.edit(child)
    matrix.content("")
    matrix.save()
    matrix.reload()
    assert not matrix.content_row(parent["id"])["description"]
    assert not matrix.content_row(child["id"])["description"]


def test_keyboard_cancel_then_pointer_reparent_and_promote_persist(matrix, matrix_backup):
    """DM-18: cancel writes nothing; valid moves preserve item identity and paths."""
    root = matrix.create("RootA")
    leaf = matrix.create("Leaf", level=2, parent=root["l1"])
    other = matrix.create("RootB")
    original_ids = {r["id"] for r in matrix.items()}
    before = matrix.items()
    writes = len(matrix.writes)
    handle = matrix.card(leaf["id"]).get_by_role("button", name="Drag to move or reorder this item", exact=True)
    handle.focus()
    matrix.page.keyboard.press("Space")
    expect(handle).to_have_attribute("aria-pressed", "true")
    # Deployed KeyboardSensor calls handleStart before attaching keydown in
    # setTimeout. Wait through painting so Escape reaches the mounted sensor.
    matrix.page.evaluate("()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))")
    matrix.page.keyboard.press("Escape")
    expect(handle).not_to_have_attribute("aria-pressed", "true")
    assert len(matrix.writes) == writes
    assert matrix.items() == before
    matrix.drop_on(leaf, other)
    current = matrix.named(leaf["l2"])
    assert current["parent_id"] == other["id"] and current["level"] == 2
    assert current["path"] == [other["id"], leaf["id"]]
    assert current["l1"] == other["l1"]
    matrix.dismiss_notifications()
    matrix.promote(current)
    matrix.reload()
    promoted = matrix.named(leaf["l2"])
    assert promoted["level"] == 1 and promoted["parent_id"] is None
    assert promoted["path"] == [leaf["id"]]
    assert {r["id"] for r in matrix.items()} == original_ids


def test_root_with_level_three_descendants_cannot_be_nested(matrix, matrix_backup):
    """DM-17: invalid move cannot truncate a tree or create an illegal fourth level."""
    root = matrix.create("RootA")
    child = matrix.create("Child", level=2, parent=root["l1"])
    matrix.create("Leaf", level=3, parent=child["l2"])
    other = matrix.create("RootB")
    # Protect the hidden subtree too, and keep both drop targets together rather
    # than dragging through an auto-scrolling viewport edge.
    matrix.card(root["id"]).locator("button.expand-button").click()
    before, writes = matrix.items(), len(matrix.writes)
    matrix.drop_on(root, other, allowed=False)
    assert len(matrix.writes) == writes
    assert matrix.items() == before
    matrix.reload()
    assert matrix.items() == before
