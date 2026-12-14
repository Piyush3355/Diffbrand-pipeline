"""Valid Matrix CSV schema, quoted content and hierarchy persistence."""
import csv
import io
import pytest
from playwright.sync_api import expect

pytestmark = [pytest.mark.e2e, pytest.mark.mutating]
HEADERS = ["Type", "Level", "L1", "L2", "L3", "Statement Type", "Description Statement", "Innovation", "Context"]






def csv_bytes(rows):
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(HEADERS)
    writer.writerows(rows)
    return output.getvalue().encode("utf-8")


def upload(matrix, name, data, mime="text/csv"):
    matrix.dismiss_notifications()
    matrix.main.get_by_role("button", name="More matrix actions", exact=True).click()
    with matrix.page.expect_file_chooser() as picker:
        matrix.page.get_by_role("menuitem", name="Import CSV", exact=True).click()
    picker.value.set_files({"name": name, "mimeType": mime, "buffer": data})


def test_valid_csv_quoted_unicode_hierarchy_imports_once_and_persists(matrix, matrix_backup):
    """DM-22 / TC_261: quoted CSV preserves names, hierarchy and pre-existing rows."""
    dialogs = []
    matrix.page.on("dialog", lambda dialog: (dialogs.append(dialog.type), dialog.dismiss()))
    payload = '<img src=x onerror=alert(1)> \' OR 1=1 --'
    root = matrix.prefix + '-Root, Café'
    child = matrix.prefix + '-Child "quoted"'
    leaf = matrix.prefix + '-日本語 ' + payload
    before = matrix.items()
    upload(matrix, "valid.csv", csv_bytes([
        ["Product", 1, root, "", "", "Description", "", "", "Root context"],
        ["Value", 2, root, child, "", "Description", "", "", "Child context"],
        ["Value", 3, root, child, leaf, "Description", "", "", payload],
    ]))
    expect(matrix.page.get_by_role("alert").filter(has_text="Import successful")).to_be_visible(timeout=25000)
    matrix.page.wait_for_load_state("networkidle")
    matrix.reload()
    r, c, l = matrix.named(root), matrix.named(child), matrix.named(leaf)
    assert r["level"] == 1 and r["parent_id"] is None
    assert c["level"] == 2 and c["parent_id"] == r["id"]
    assert l["level"] == 3 and l["parent_id"] == c["id"]
    assert l["l1"] == root and l["l2"] == child
    assert l["context"] == payload
    for row in (r, c, l):
        expect(matrix.card(row["id"])).to_contain_text(matrix.title(row))
    assert not dialogs
    assert matrix.card(l["id"]).locator("script, img[onerror], [onload]").count() == 0
    current = matrix.items()
    assert {r["id"] for r in current} == {r["id"] for r in before} | {r["id"], c["id"], l["id"]}
    old_ids = {row["id"] for row in before}
    assert matrix.normalize([row for row in current if row["id"] in old_ids]) == matrix.normalize(before)




