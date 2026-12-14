"""Brand Core Identity / Brand Promise manual Statement and Context."""

import pytest
from playwright.sync_api import expect

pytestmark = [pytest.mark.brand_core, pytest.mark.e2e]


@pytest.mark.regression
@pytest.mark.edge_case
@pytest.mark.parametrize("blank", ["", "   ", chr(10) + chr(9)], ids=["empty", "spaces", "newline-tab"])
def test_brand_promise_blank_submission_blocked(identity_page, blank):
    """DEV BUG_66 / DIFFBRAND-870: reject blank bodies without a backend write."""
    i = identity_page
    i.edit("Brand Promise")
    writes = []
    def capture(request):
        if "/rest/v1/" in request.url and request.method in {"POST", "PATCH", "DELETE"}:
            writes.append((request.method, request.url.split("?")[0]))
    i.page.on("request", capture)
    try:
        i.dialog.locator("#brand_promise_statement").fill(blank)
        expect(i.save_button).to_be_disabled()
        i.cancel()
        assert not writes, f"Blank form dispatched writes: {writes}"
    finally:
        i.page.remove_listener("request", capture)


@pytest.mark.mutating
@pytest.mark.regression
def test_brand_promise_code_block_contained(identity_page, identity_backup, auth_session):
    """UI BUG_43: long code must wrap or scroll within the card at 375px."""
    i = identity_page
    i.edit("Brand Promise")
    editor = i.dialog.locator("#brand_promise_statement")
    editor.fill("IdentityCodeQA" * 120)
    editor.press("ControlOrMeta+a")
    i.dialog.get_by_role("button", name="Code Block", exact=True).click()
    i.save()
    i.open(auth_session.landing_url)
    i.assert_code_block_contained("Brand Promise")
    i.page.set_viewport_size({"width": 375, "height": 812})
    i.assert_code_block_contained("Brand Promise")

CONTEXT_FIELDS = (
    "Supporting Commitment",
    "Value Discipline Alignment",
    "Identity Alignment",
    "How This Promise Could Fail",
)


class PromiseMarkdownPreferenceReset(AssertionError):
    """Brand Promise Markdown Format reopens checked after an unchecked save."""


def _statement(dialog):
    return dialog.locator("#brand_promise_statement")


@pytest.mark.mutating
@pytest.mark.regression
def test_brand_promise_raw_markdown_bold(identity_page, identity_backup, auth_session):
    """DEV- BUGS BUG_29: literal Markdown syntax must render as bold."""
    i = identity_page
    i.edit("Brand Promise")
    _statement(i.dialog).fill("**Promise Markdown QA**")
    i.save()
    i.open(auth_session.landing_url)
    expect(i.card("Brand Promise").locator("strong")).to_have_text("Promise Markdown QA")
    expect(i.card("Brand Promise")).not_to_contain_text("**")


def _context(dialog, label):
    return dialog.get_by_role("textbox", name=label, exact=True)


def test_brand_promise_editor_fields(identity_page):
    i = identity_page
    i.edit("Brand Promise")
    expect(_statement(i.dialog)).to_have_attribute("contenteditable", "true")
    expect(i.dialog.get_by_role("checkbox", name="Markdown Format")).to_be_checked()
    expect(i.save_button).to_be_disabled()
    i.dialog.get_by_role("button", name="Context", exact=True).click()
    for label in CONTEXT_FIELDS:
        expect(_context(i.dialog, label)).to_be_visible()
    i.cancel()


@pytest.mark.parametrize("escape", [False, True], ids=["cancel", "escape"])
def test_brand_promise_discard(identity_page, auth_session, escape):
    i = identity_page
    before = i.snapshot()
    i.edit("Brand Promise")
    _statement(i.dialog).fill("Unsaved Promise QA")
    i.dialog.get_by_role("button", name="Context", exact=True).click()
    _context(i.dialog, "Supporting Commitment").fill("Unsaved commitment QA")
    i.cancel(escape=escape)
    i.open(auth_session.landing_url)
    assert i.snapshot()["brand_identity_promise"] == before["brand_identity_promise"]
    expect(i.card("Brand Promise")).not_to_contain_text("Unsaved Promise QA")


@pytest.mark.edge_case
def test_brand_promise_mobile(identity_page):
    i = identity_page
    i.page.set_viewport_size({"width": 375, "height": 812})
    i.edit("Brand Promise")
    assert i.dialog.evaluate("el => el.scrollWidth <= el.clientWidth + 1")
    i.dialog.get_by_role("button", name="Context", exact=True).click()
    assert i.dialog.evaluate("el => el.scrollWidth <= el.clientWidth + 1")
    i.cancel()


@pytest.mark.mutating
@pytest.mark.critical
def test_brand_promise_statement_context_reload(identity_page, identity_backup, auth_session):
    i = identity_page
    i.edit("Brand Promise")
    _statement(i.dialog).fill("Every customer gets clear, reliable service.")
    i.dialog.get_by_role("button", name="Context", exact=True).click()
    values = {
        "Supporting Commitment": "We publish service metrics weekly.",
        "Value Discipline Alignment": "Operational Excellence means dependable delivery.",
        "Identity Alignment": "Our mission and values demand transparency.",
        "How This Promise Could Fail": "A customer receives an unanswered complaint.",
    }
    for label, value in values.items():
        _context(i.dialog, label).fill(value)
    i.save()
    i.open(auth_session.landing_url)
    expect(i.card("Brand Promise")).to_contain_text("Every customer gets clear, reliable service.")
    i.edit("Brand Promise")
    expect(_statement(i.dialog)).to_contain_text("Every customer gets clear, reliable service.")
    i.dialog.get_by_role("button", name="Context", exact=True).click()
    for label, value in values.items():
        expect(_context(i.dialog, label)).to_have_value(value)
    i.cancel()


@pytest.mark.mutating
@pytest.mark.edge_case
@pytest.mark.parametrize("value", ["A", "Café 🥐 नमस्ते 漢字"],
                         ids=["one-character", "unicode"])
def test_brand_promise_statement_boundaries(identity_page, identity_backup, auth_session, value):
    i = identity_page
    i.edit("Brand Promise")
    _statement(i.dialog).fill(value)
    i.save()
    i.open(auth_session.landing_url)
    expect(i.card("Brand Promise")).to_contain_text(value)


@pytest.mark.mutating
@pytest.mark.security
def test_brand_promise_xss_sql_literal(identity_page, identity_backup, auth_session):
    i = identity_page
    i.page.add_init_script("window.__promiseXss = false")
    payload = "<img src=x onerror='window.__promiseXss=true'> ' OR 1=1; --"
    i.edit("Brand Promise")
    _statement(i.dialog).fill(payload)
    i.save()
    i.open(auth_session.landing_url)
    assert i.page.evaluate("window.__promiseXss") is False
    expect(i.card("Brand Promise").locator("img[onerror], script")).to_have_count(0)
    expect(i.card("Brand Promise")).to_contain_text("OR 1=1; --")


@pytest.mark.mutating
@pytest.mark.regression
def test_brand_promise_bold_format_persists(identity_page, identity_backup, auth_session):
    i = identity_page
    i.edit("Brand Promise")
    editor = _statement(i.dialog)
    editor.fill("Promise QA bold")
    editor.press("ControlOrMeta+a")
    i.dialog.get_by_role("button", name="Bold", exact=True).click()
    i.save()
    i.open(auth_session.landing_url)
    expect(i.card("Brand Promise").locator("strong")).to_contain_text("Promise QA bold")


@pytest.mark.mutating
@pytest.mark.regression
@pytest.mark.xfail(
    reason="BC-IDENTITY-005: Brand Promise Markdown Format resets to checked after save/reload; reproduced twice on 2026-12-10 (UI BUG_42)",
    strict=True, raises=PromiseMarkdownPreferenceReset)
def test_brand_promise_markdown_preference_persists(identity_page, identity_backup, auth_session):
    i = identity_page
    i.edit("Brand Promise")
    _statement(i.dialog).fill("Promise Markdown preference QA")
    i.dialog.get_by_role("checkbox", name="Markdown Format").uncheck()
    i.save()
    i.open(auth_session.landing_url)
    i.edit("Brand Promise")
    try:
        expect(i.dialog.get_by_role("checkbox", name="Markdown Format")).not_to_be_checked()
    except AssertionError as exc:
        raise PromiseMarkdownPreferenceReset("Brand Promise Markdown Format reopened checked") from exc
    i.cancel()
