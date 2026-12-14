"""Brand Core Identity / Core Values: TC_BC_007–012 and manual regressions."""

import pytest
from playwright.sync_api import expect

pytestmark = [pytest.mark.brand_core, pytest.mark.e2e]


def _values(dialog):
    return dialog.get_by_role("textbox", name="Value", exact=True)


def _descriptions(dialog):
    return dialog.get_by_role("textbox", name="Value description", exact=True)


def test_core_values_editor_structure(identity_page):
    i = identity_page
    i.edit("Core Values")
    expect(_values(i.dialog)).to_have_count(1)
    expect(_descriptions(i.dialog)).to_have_count(1)
    expect(i.save_button).to_be_disabled()
    i.dialog.get_by_role("button", name="Add Value").click()
    expect(_values(i.dialog)).to_have_count(2)
    i.cancel()


@pytest.mark.parametrize("escape", [False, True], ids=["cancel", "escape"])
def test_core_values_discard(identity_page, auth_session, escape):
    i = identity_page
    before = i.snapshot()
    i.edit("Core Values")
    _values(i.dialog).first.fill("Unsaved QA value")
    _descriptions(i.dialog).first.fill("Unsaved QA description")
    i.cancel(escape=escape)
    i.open(auth_session.landing_url)
    assert i.snapshot() == before


@pytest.mark.edge_case
def test_core_values_mobile(identity_page):
    i = identity_page
    i.page.set_viewport_size({"width": 375, "height": 812})
    i.edit("Core Values")
    assert i.dialog.evaluate("el => el.scrollWidth <= el.clientWidth + 1")
    expect(i.dialog.get_by_role("button", name="Add Value")).to_be_visible()
    i.cancel()


@pytest.mark.mutating
@pytest.mark.critical
def test_core_values_create_reload(identity_page, identity_backup, auth_session):
    i = identity_page
    i.edit("Core Values")
    _values(i.dialog).first.fill("Transparency")
    _descriptions(i.dialog).first.fill("We share the numbers behind every decision.")
    i.dialog.get_by_role("button", name="Add Value").click()
    _values(i.dialog).last.fill("Care")
    _descriptions(i.dialog).last.fill("We treat every customer with respect.")
    i.save()
    i.open(auth_session.landing_url)
    expect(i.card("Core Values")).to_contain_text("Transparency")
    expect(i.card("Core Values")).to_contain_text("Care")
    i.edit("Core Values")
    labels = [field.input_value() for field in _values(i.dialog).all()]
    assert {"Transparency", "Care"} <= set(labels)
    i.cancel()


@pytest.mark.mutating
@pytest.mark.critical
def test_core_values_delete_one_row(identity_page, identity_backup, auth_session):
    i = identity_page
    i.edit("Core Values")
    _values(i.dialog).first.fill("Keep QA")
    _descriptions(i.dialog).first.fill("This value remains.")
    i.dialog.get_by_role("button", name="Add Value").click()
    _values(i.dialog).last.fill("Delete QA")
    _descriptions(i.dialog).last.fill("This value is removed.")
    i.save()
    i.edit("Core Values")
    expect(_values(i.dialog)).to_have_count(2)
    i.dialog.locator("button.text-destructive").last.click()
    expect(_values(i.dialog)).to_have_count(1)
    i.save()
    i.open(auth_session.landing_url)
    expect(i.card("Core Values")).to_contain_text("Keep QA")
    expect(i.card("Core Values")).not_to_contain_text("Delete QA")


@pytest.mark.mutating
@pytest.mark.edge_case
def test_core_values_blank_and_whitespace_title(identity_page, identity_backup):
    i = identity_page
    i.edit("Core Values")
    _values(i.dialog).first.fill("   ")
    _descriptions(i.dialog).first.fill("A description without a valid title")
    expect(i.save_button).to_be_disabled()
    i.cancel()


@pytest.mark.mutating
@pytest.mark.regression
def test_core_values_duplicates_preserve_data(identity_page, identity_backup):
    """TC_BC_011 permits duplicates when all three rows remain intact."""
    i = identity_page
    i.edit("Core Values")
    _values(i.dialog).first.fill("Integrity")
    _descriptions(i.dialog).first.fill("We do what we say.")
    for _ in range(2):
        i.dialog.get_by_role("button", name="Add Value").click()
        _values(i.dialog).last.fill("Integrity")
        _descriptions(i.dialog).last.fill("We do what we say.")
    i.save()
    i.page.reload()
    i.page.wait_for_load_state("networkidle")
    i.edit("Core Values")
    expect(_values(i.dialog)).to_have_count(3)
    for field in _values(i.dialog).all():
        expect(field).to_have_value("Integrity")
    for field in _descriptions(i.dialog).all():
        expect(field).to_have_value("We do what we say.")
    i.cancel()


@pytest.mark.mutating
@pytest.mark.security
def test_core_values_html_and_sql_literal(identity_page, identity_backup, auth_session):
    i = identity_page
    i.page.add_init_script("window.__coreValuesXss = false")
    payload = '<img src=x onerror="window.__coreValuesXss=true"> \' OR 1=1; --'
    i.edit("Core Values")
    _values(i.dialog).first.fill("Security QA")
    _descriptions(i.dialog).first.fill(payload)
    i.save()
    i.open(auth_session.landing_url)
    assert i.page.evaluate("window.__coreValuesXss") is False
    expect(i.card("Core Values").locator("img[onerror], script")).to_have_count(0)
    expect(i.card("Core Values")).to_contain_text("OR 1=1; --")


@pytest.mark.mutating
@pytest.mark.security
def test_core_values_title_html_is_inert(identity_page, identity_backup, auth_session):
    """TC_BC_012: HTML in the value title must not create executable DOM."""
    i = identity_page
    i.page.add_init_script("window.__valueTitleXss = false")
    payload = "<b>Integrity</b><img src=x onerror='window.__valueTitleXss=true'>"
    i.edit("Core Values")
    _values(i.dialog).first.fill(payload)
    _descriptions(i.dialog).first.fill("Title sanitization regression.")
    i.save()
    i.open(auth_session.landing_url)
    card = i.card("Core Values")
    assert i.page.evaluate("window.__valueTitleXss") is False
    expect(card.locator("img[onerror], script")).to_have_count(0)
    expect(card.locator("b")).to_have_count(0)
    expect(card).to_contain_text("Integrity")
