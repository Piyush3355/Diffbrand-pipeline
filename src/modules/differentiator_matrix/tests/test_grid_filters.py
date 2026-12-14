"""Approved search, compound filters, hierarchy and workbook regressions."""
import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.e2e




@pytest.mark.security
def test_search_special_characters_and_clear_restore_exact_rows(matrix):
    """DM-11 / TC_DM_006/007/011: literal search, no regex errors or data writes."""
    originals = matrix.items()
    baseline_ids = {r["id"] for r in originals if not r.get("deleted_at")}
    search = matrix.main.get_by_role("searchbox", name="Search matrix items", exact=True)
    for text in (matrix.prefix + "-no-match", "% ^ & * [ (", "<script>alert(1)</script>", "' OR 1=1 --"):
        matrix.search(text)
        expect(matrix.visible_rows).to_have_count(0)
        expect(matrix.main.get_by_text("No items found", exact=True)).to_be_visible()
    matrix.search("LexFlex")
    expect(matrix.visible_rows).to_have_count(1)
    expect(matrix.visible_rows.first).to_contain_text("LexFlex")
    search.fill("")
    expect(matrix.visible_rows).to_have_count(len(baseline_ids))
    assert set(matrix.visible_ids()) == baseline_ids
    assert matrix.items() == originals




def test_filters_use_or_within_field_and_and_between_fields(matrix):
    """DM-11: match exact persisted values rather than expected hardcoded counts."""
    rows = [r for r in matrix.items() if not r.get("deleted_at")]
    matrix.filter("Item Type", "Service")
    matrix.filter("Description Type", "Differentiator")
    matrix.filter("Description Type", "Unique Mechanism")
    matrix.filter("Innovation Type", "Sustaining")
    expected = {r["id"] for r in rows if r["type"] == "Service" and r["positioning_element"] in {"Differentiator", "Unique Mechanism"} and r["innovation"] == "Sustaining"}
    expect(matrix.visible_rows).to_have_count(len(expected))
    assert set(matrix.visible_ids()) == expected
    matrix.filter("Item Type", "Service")  # toggle off
    matrix.filter("Item Type", "Product")
    expect(matrix.visible_rows).to_have_count(0)
    expect(matrix.main.get_by_text("No items found", exact=True)).to_be_visible()
    matrix.reload()
    expect(matrix.visible_rows).to_have_count(len(rows))


@pytest.mark.mutating
def test_level_and_individual_collapse_restore_only_correct_descendants(matrix, matrix_backup):
    """DM-13: global and branch collapse keep other branches and saved data intact."""
    root = matrix.create("Root")
    child = matrix.create("Child", level=2, parent=root["l1"])
    leaf = matrix.create("Leaf", level=3, parent=child["l2"])
    other = matrix.create("Other")
    before = matrix.items()
    matrix.main.get_by_role("button", name="Collapse L3s", exact=True).click()
    expect(matrix.card(leaf["id"])).to_have_count(0)
    expect(matrix.card(child["id"])).to_be_visible()
    matrix.main.get_by_role("button", name="Expand L3s", exact=True).click()
    expect(matrix.card(leaf["id"])).to_be_visible()
    matrix.main.get_by_role("button", name="Collapse L2s", exact=True).click()
    expect(matrix.card(child["id"])).to_have_count(0)
    expect(matrix.card(leaf["id"])).to_have_count(0)
    expect(matrix.card(other["id"])).to_be_visible()
    matrix.main.get_by_role("button", name="Expand L2s", exact=True).click()
    expect(matrix.card(child["id"])).to_be_visible()
    matrix.card(root["id"]).locator("button.expand-button").click()
    expect(matrix.card(child["id"])).to_have_count(0)
    expect(matrix.card(other["id"])).to_be_visible()
    matrix.card(root["id"]).locator("button.expand-button").click()
    expect(matrix.card(child["id"])).to_be_visible()
    assert matrix.items() == before


@pytest.mark.mutating
def test_sidebar_rename_and_navigation_follow_owned_root(matrix, matrix_backup):
    """DM-14 / TC_DM_026/027: saved hierarchy and sidebar identity remain synchronized."""
    row = matrix.create("Before")
    matrix.edit(row)
    name = matrix.prefix + "-After"
    matrix.name.fill(name)
    matrix.save()
    matrix.reload()
    sidebar = matrix.page.get_by_role("button", name=name, exact=True)
    expect(sidebar).to_be_visible()
    sidebar.click()
    expect(matrix.card(row["id"])).to_be_in_viewport()
    assert matrix.named(name)["id"] == row["id"]


@pytest.mark.regression
@pytest.mark.accessibility
@pytest.mark.parametrize("width", [1440, 768, 375], ids=["desktop", "tablet", "mobile"])
def test_filter_document_flow_and_scrolling_badges(matrix, width):
    """DM-15 / BUG_23/24/26: no initial overlap; badges remain within their row on scroll."""
    matrix.page.set_viewport_size({"width": width, "height": 900})
    matrix.filter("Item Type", "Service")
    matrix.filter("Description Type", "Differentiator")
    matrix.filter("Description Type", "Description")
    header = matrix.main.locator("[data-matrix-filter-header]")
    # Opening mobile selects scrolls the page. Check normal document flow at
    # the top, before testing intentional sticky behavior during scrolling.
    header.evaluate("e=>{for(let p=e.parentElement;p;p=p.parentElement){p.scrollTop=0;p.scrollLeft=0;} window.scrollTo(0,0);}")
    rows = matrix.visible_rows
    expect(rows.first).to_be_visible()
    hb, rb = header.bounding_box(), rows.first.bounding_box()
    assert hb and rb and rb["y"] >= hb["y"] + hb["height"], "Filters overlap initial grid rows"
    last = rows.last
    last.scroll_into_view_if_needed()
    badge = last.locator(".mantine-Badge-root").filter(has_text="Sustaining").first
    expect(badge).to_be_visible()
    rb, bb = last.bounding_box(), badge.bounding_box()
    assert rb and bb and rb["y"] <= bb["y"] and bb["y"] + bb["height"] <= rb["y"] + rb["height"], "Innovation badge detached vertically from its own row"
    # Trial performs actual hit testing without invoking any row action or AI.
    # The item title is the manual editor entry point. Drag availability is a
    # separate feature flag and is not an oracle for this layout regression.
    last.locator("span.text-sm.font-medium").first.click(trial=True)
