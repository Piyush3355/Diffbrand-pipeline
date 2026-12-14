"""Brand Core Identity / Value Discipline: TC_BC_005–006 and manual regressions."""

import pytest
from playwright.sync_api import expect

pytestmark = [pytest.mark.brand_core, pytest.mark.e2e]


@pytest.mark.regression
@pytest.mark.parametrize("width", [1440, 375], ids=["desktop", "mobile"])
def test_value_discipline_dropdown_bounds(identity_page, width):
    """UI BUGS BUG_35: dropdown aligns with its input and has bounding borders."""
    i = identity_page
    i.page.set_viewport_size({"width": width, "height": 900})
    i.edit("Value Discipline")
    field = i.dialog.get_by_role("textbox", name="Value Discipline")
    field.click()
    option = i.page.get_by_role("option", name="Operational Excellence", exact=True)
    expect(option).to_be_visible()
    metrics = option.evaluate("""el => {
        const popup = el.closest('.mantine-Select-dropdown');
        if (!popup) throw new Error('Inspected dropdown container missing');
        const b = popup.getBoundingClientRect(), s = getComputedStyle(popup);
        return {left:b.left, right:b.right, width:b.width,
                rightBorder:parseFloat(s.borderRightWidth),
                bottomBorder:parseFloat(s.borderBottomWidth),
                borderStyle:s.borderRightStyle,
                borderColor:s.borderRightColor};
    }""")
    box = field.bounding_box()
    assert abs(metrics["left"] - box["x"]) <= 2, metrics
    assert abs(metrics["width"] - box["width"]) <= 2, metrics
    assert metrics["right"] <= width + 1, metrics
    assert metrics["rightBorder"] > 0 and metrics["bottomBorder"] > 0, metrics
    assert metrics["borderStyle"] not in ("none", "hidden"), metrics
    assert metrics["borderColor"] != "rgba(0, 0, 0, 0)", metrics
    i.page.keyboard.press("Escape")
    i.cancel()


def test_value_discipline_editor_options_and_roles(identity_page):
    i = identity_page
    i.edit("Value Discipline")
    expect(i.save_button).to_be_disabled()
    i.dialog.get_by_role("textbox", name="Value Discipline").click()
    assert i.page.get_by_role("option").all_inner_texts() == [
        "Operational Excellence", "Product Leadership", "Customer Intimacy"]
    i.page.keyboard.press("Escape")
    i.dialog.get_by_role("button", name="Context", exact=True).click()
    expect(i.dialog.get_by_role("textbox", name="Context")).to_be_visible()
    i.cancel()


@pytest.mark.parametrize("escape", [False, True], ids=["cancel", "escape"])
def test_value_discipline_discard(identity_page, auth_session, escape):
    i = identity_page
    before = i.snapshot()
    i.edit("Value Discipline")
    i.select_discipline("Operational Excellence")
    i.dialog.get_by_role("button", name="Context", exact=True).click()
    i.dialog.get_by_role("textbox", name="Context").fill("Unsaved QA context")
    i.cancel(escape=escape)
    i.open(auth_session.landing_url)
    assert i.snapshot() == before


@pytest.mark.edge_case
def test_value_discipline_mobile(identity_page):
    i = identity_page
    i.page.set_viewport_size({"width": 375, "height": 812})
    i.edit("Value Discipline")
    assert i.dialog.evaluate("el => el.scrollWidth <= el.clientWidth + 1")
    expect(i.save_button).to_be_in_viewport()
    i.cancel()


@pytest.mark.mutating
@pytest.mark.critical
@pytest.mark.parametrize("label", [
    "Operational Excellence", "Product Leadership", "Customer Intimacy"])
def test_value_discipline_save_reload(identity_page, identity_backup, auth_session, label):
    i = identity_page
    i.edit("Value Discipline")
    if i.dialog.get_by_role("textbox", name="Value Discipline").input_value() == label:
        other = "Product Leadership" if label != "Product Leadership" else "Customer Intimacy"
        i.select_discipline(other)
        i.save()
        i.edit("Value Discipline")
    i.select_discipline(label)
    assert i.dialog.get_by_role("textbox", name="Value Discipline").input_value() == label
    assert i.save_button.is_enabled(), i.dialog.aria_snapshot()
    i.save()
    expect(i.card("Value Discipline")).to_contain_text(label)
    i.open(auth_session.landing_url)
    expect(i.card("Value Discipline")).to_contain_text(label)
    rows = i.api_get("brand_identity_value_discipline")
    assert any(row["value_discipline"] == label for row in rows)


@pytest.mark.mutating
@pytest.mark.security
def test_value_discipline_context_literal_sanitized(identity_page, identity_backup, auth_session):
    i = identity_page
    i.page.add_init_script("window.__identityXss = false")
    context = '<img src=x onerror="window.__identityXss=true"> \' OR 1=1; --'
    i.edit("Value Discipline")
    i.dialog.get_by_role("button", name="Context", exact=True).click()
    i.dialog.get_by_role("textbox", name="Context").fill(context)
    i.dialog.get_by_role("button", name="Value", exact=True).click()
    i.select_discipline("Customer Intimacy")
    i.save()
    i.open(auth_session.landing_url)
    assert i.page.evaluate("window.__identityXss") is False
    expect(i.card("Value Discipline").locator("img[onerror], script")).to_have_count(0)
    assert any(row.get("context") == context for row in i.api_get("brand_identity_value_discipline"))
