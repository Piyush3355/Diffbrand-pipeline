"""Manual Draft cloning/isolation without generation or publication."""
import pytest
from playwright.sync_api import expect
from src.modules.differentiator_matrix.tests.test_item_editor import populate_all

pytestmark = [pytest.mark.e2e, pytest.mark.mutating]


class MatrixDraftPathMismatch(AssertionError):
    """Only a copied owned path still pointing to the source Active IDs."""


@pytest.mark.xfail(reason="MATRIX-DRAFT-001 (unfiled): Clone to Draft copies Active path IDs without remapping (independently reproduced)", strict=True, raises=MatrixDraftPathMismatch)
def test_clone_draft_remaps_relations_isolates_edits_and_replace_cancel_preserves(matrix, matrix_backup):
    """DM-21: copied IDs are distinct, Position targets exact, Active remains live."""
    assert not any(r["status"] == "draft" for r in matrix_backup["differentiator_matrices"]), "Existing Draft needs an explicit preservation path"
    row = populate_all(matrix, matrix.prefix + "-Version")
    matrix.add(matrix.prefix + "-VersionChild", level=2, parent=matrix.title(row))
    matrix.content("Completed child description", "Sustaining")
    matrix.position("Child problem", "Child teaching", "Child outcome")
    matrix.save(new=True)
    active = matrix.snapshot()
    active_matrix = next(r for r in active["differentiator_matrices"] if r["status"] == "active")
    matrix.clone_draft()
    matrices = matrix.rows("differentiator_matrices", f"select=*&brand_id=eq.{matrix.BRAND_ID}")
    draft = next(r for r in matrices if r["status"] == "draft")
    assert draft["id"] != active_matrix["id"]
    all_rows = matrix.items()
    copies = [r for r in all_rows if r["matrix_id"] == draft["id"] and not r.get("deleted_at")]
    originals = [r for r in active["differentiator_items"] if r["matrix_id"] == active_matrix["id"] and not r.get("deleted_at")]
    assert len(copies) == len(originals)
    assert not ({r["id"] for r in copies} & {r["id"] for r in originals})
    by_name = lambda rows: {matrix.title(r): r for r in rows}
    old, new = by_name(originals), by_name(copies)
    assert set(old) == set(new)
    fields = ("type", "level", "l1", "l2", "l3", "description", "innovation", "positioning_element", "context")
    id_map = {original["id"]: new[name]["id"] for name, original in old.items()}
    stale_paths = []
    for name, copy in new.items():
        assert all(copy.get(f) == old[name].get(f) for f in fields)
        if old[name]["parent_id"]:
            parent_name = matrix.title(next(r for r in originals if r["id"] == old[name]["parent_id"]))
            assert copy["parent_id"] == new[parent_name]["id"]
        if name.startswith(matrix.prefix):
            expected_path = [id_map[old_id] for old_id in old[name]["path"]]
            if copy["path"] != expected_path:
                assert copy["path"] == old[name]["path"], "Unexpected path corruption differs from confirmed defect"
                stale_paths.append((name, copy["path"], expected_path))
    copy = new[matrix.title(row)]
    positions = matrix.positions(copy["id"])
    assert len(positions) == 1 and positions[0]["problem"] == "Slow reporting"
    targets = matrix.related("positioning_statement_targets", "positioning_statement_id", [positions[0]["id"]])
    assert len(targets) == 1 and targets[0]["target_type"] == "all"
    matrix.version("Draft")
    matrix.edit(copy)
    matrix.name.fill(matrix.prefix + "-DraftOnly")
    matrix.save()
    for _ in range(3):
        matrix.version("Active")
        expect(matrix.card(row["id"])).to_contain_text(matrix.title(row))
        expect(matrix.card(copy["id"])).to_have_count(0)
        matrix.version("Draft")
        expect(matrix.card(copy["id"])).to_contain_text(matrix.prefix + "-DraftOnly")
        expect(matrix.card(row["id"])).to_have_count(0)
    before = matrix.snapshot()
    matrix.main.get_by_role("button", name="Replace Draft", exact=True).click()
    confirm = matrix.page.get_by_role("alertdialog", name="Replace current draft with a copy of Active?", exact=True)
    expect(confirm).to_contain_text("does not affect the Active Matrix")
    confirm.get_by_role("button", name="Cancel", exact=True).click()
    after = matrix.snapshot()
    for table in before:
        assert matrix.normalize(after[table]) == matrix.normalize(before[table])
    persisted_active = [r for r in after["differentiator_items"] if r["matrix_id"] == active_matrix["id"]]
    assert matrix.normalize(persisted_active) == matrix.normalize(active["differentiator_items"])
    if stale_paths:
        matrix.page._qa_bug_target_selector = "[role='tab'][aria-selected='true']"
        raise MatrixDraftPathMismatch("MATRIX-DRAFT-001: copied owned paths still use Active IDs: " + repr(stale_paths))
