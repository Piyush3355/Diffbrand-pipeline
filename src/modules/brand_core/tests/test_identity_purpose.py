"""Brand Core Identity / Purpose manual editor."""

import pytest
from playwright.sync_api import expect

pytestmark = [pytest.mark.brand_core, pytest.mark.e2e]


@pytest.mark.regression
@pytest.mark.edge_case
@pytest.mark.parametrize("blank", ["", "   ", chr(10) + chr(9)], ids=["empty", "spaces", "newline-tab"])
def test_purpose_blank_submission_blocked(identity_page, blank):
    """DEV BUG_66 / DIFFBRAND-870: reject blank bodies without a backend write."""
    i = identity_page
    i.edit("Purpose")
    writes = []
    def capture(request):
        if "/rest/v1/" in request.url and request.method in {"POST", "PATCH", "DELETE"}:
            writes.append((request.method, request.url.split("?")[0]))
    i.page.on("request", capture)
    try:
        i.dialog.locator("#purpose").fill(blank)
        expect(i.save_button).to_be_disabled()
        i.cancel()
        assert not writes, f"Blank form dispatched writes: {writes}"
    finally:
        i.page.remove_listener("request", capture)


@pytest.mark.mutating
@pytest.mark.regression
def test_purpose_code_block_contained(identity_page, identity_backup, auth_session):
    """UI BUG_43: long code must wrap or scroll within the card at 375px."""
    i = identity_page
    i.edit("Purpose")
    editor = i.dialog.locator("#purpose")
    editor.fill("IdentityCodeQA" * 120)
    editor.press("ControlOrMeta+a")
    i.dialog.get_by_role("button", name="Code Block", exact=True).click()
    i.save()
    i.open(auth_session.landing_url)
    i.assert_code_block_contained("Purpose")
    i.page.set_viewport_size({"width": 375, "height": 812})
    i.assert_code_block_contained("Purpose")
NAME = "Purpose"
FIELD = "#purpose"


class PurposeMarkdownPreferenceReset(AssertionError):
    """Purpose Markdown Format reopens checked after an unchecked save."""


def test_purpose_editor_and_keyboard(identity_page):
    i = identity_page
    i.edit(NAME)
    expect(i.dialog.get_by_role("checkbox", name="Markdown Format")).to_be_checked()
    expect(i.dialog.locator(FIELD)).to_have_attribute("contenteditable", "true")
    expect(i.save_button).to_be_disabled()
    i.cancel(escape=True)


@pytest.mark.parametrize("escape", [False, True], ids=["cancel", "escape"])
def test_purpose_discard(identity_page, auth_session, escape):
    i = identity_page
    before = i.snapshot()
    i.edit(NAME)
    i.dialog.locator(FIELD).fill("Unsaved Purpose QA")
    i.cancel(escape=escape)
    i.open(auth_session.landing_url)
    assert i.snapshot()["brand_identity"] == before["brand_identity"]
    expect(i.card(NAME)).not_to_contain_text("Unsaved Purpose QA")


@pytest.mark.edge_case
def test_purpose_mobile(identity_page):
    i = identity_page
    i.page.set_viewport_size({"width": 375, "height": 812})
    i.edit(NAME)
    assert i.dialog.evaluate("el => el.scrollWidth <= el.clientWidth + 1")
    expect(i.dialog.locator(FIELD)).to_be_visible()
    i.cancel()


@pytest.mark.mutating
@pytest.mark.critical
@pytest.mark.parametrize("value", [
    "BISCUIT-Auto purpose supports every customer.",
    "A",
    "Café 🥐 नमस्ते 漢字",
], ids=["happy-path", "one-character", "unicode"])
def test_purpose_save_reload(identity_page, identity_backup, auth_session, value):
    i = identity_page
    i.edit(NAME)
    i.dialog.locator(FIELD).fill(value)
    i.save()
    i.open(auth_session.landing_url)
    expect(i.card(NAME)).to_contain_text(value)
    i.edit(NAME)
    expect(i.dialog.locator(FIELD)).to_contain_text(value)
    i.cancel()


@pytest.mark.mutating
@pytest.mark.security
def test_purpose_xss_sql_literal(identity_page, identity_backup, auth_session):
    i = identity_page
    i.page.add_init_script("window.__identityStatementXss = false")
    payload = "<img src=x onerror='window.__identityStatementXss=true'> ' OR 1=1; --"
    i.edit(NAME)
    i.dialog.locator(FIELD).fill(payload)
    i.save()
    i.open(auth_session.landing_url)
    assert i.page.evaluate("window.__identityStatementXss") is False
    expect(i.card(NAME).locator("img[onerror], script")).to_have_count(0)
    expect(i.card(NAME)).to_contain_text("OR 1=1; --")


@pytest.mark.mutating
@pytest.mark.regression
def test_purpose_bold_format_persists(identity_page, identity_backup, auth_session):
    i = identity_page
    i.edit(NAME)
    editor = i.dialog.locator(FIELD)
    editor.fill("Purpose QA bold")
    editor.press("ControlOrMeta+a")
    i.dialog.get_by_role("button", name="Bold", exact=True).click()
    i.save()
    i.open(auth_session.landing_url)
    expect(i.card(NAME).locator("strong")).to_contain_text("Purpose QA bold")


@pytest.mark.mutating
@pytest.mark.regression
@pytest.mark.xfail(
    reason="BC-IDENTITY-004: Purpose Markdown Format resets to checked after save/reload; reproduced twice on 2026-12-10 (UI BUG_42)",
    strict=True, raises=PurposeMarkdownPreferenceReset)
def test_purpose_markdown_preference_persists(identity_page, identity_backup, auth_session):
    i = identity_page
    i.edit(NAME)
    i.dialog.locator(FIELD).fill("Purpose Markdown preference QA")
    i.dialog.get_by_role("checkbox", name="Markdown Format").uncheck()
    i.save()
    i.open(auth_session.landing_url)
    i.edit(NAME)
    try:
        expect(i.dialog.get_by_role("checkbox", name="Markdown Format")).not_to_be_checked()
    except AssertionError as exc:
        raise PurposeMarkdownPreferenceReset("Purpose Markdown Format reopened checked") from exc
    i.cancel()

