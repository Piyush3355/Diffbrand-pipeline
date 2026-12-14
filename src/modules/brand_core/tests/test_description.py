"""Brand Core Description: TC_BC_001–003, 043–045 and manual edge cases.

TC_BC_004 (AI regeneration) is outside the authorized scope. Description is a
single free-text field: numeric limits, duplicate rows and pagination do not apply.
The sheet marks TC_BC_002 NA; clearing is covered as the observed optional behavior.
"""

import pytest
from playwright.sync_api import expect

pytestmark = [pytest.mark.brand_core, pytest.mark.e2e]


class MarkdownPreferenceReset(AssertionError):
    """Only the independently reproduced preference reset is expected to fail."""


@pytest.mark.smoke
def test_description_editor_hydrates(description_page):
    d = description_page
    d.open_editor()
    expect(d.markdown).to_be_checked()
    expect(d.dialog.get_by_role("button", name="Save", exact=True)).to_be_enabled()
    assert d.editor.inner_text().strip() == (d.saved["description"] or "").strip()
    d.cancel()


@pytest.mark.parametrize("escape", [False, True], ids=["cancel", "escape"])
def test_description_discard(description_page, auth_session, escape):
    d = description_page
    original = d.snapshot()
    d.open_editor()
    d.editor.fill("Unsaved Description QA")
    d.cancel(escape=escape)
    d.open(auth_session.landing_url)
    assert d.saved == original
    d.open_editor()
    expect(d.editor).not_to_contain_text("Unsaved Description QA")
    d.cancel()


@pytest.mark.accessibility
def test_description_keyboard_and_dialog_roles(description_page):
    d = description_page
    d.edit_button.focus()
    d.page.keyboard.press("Enter")
    expect(d.dialog).to_be_visible()
    expect(d.editor).to_have_attribute("aria-label", "Brand description")
    d.dialog.get_by_role("button", name="Save", exact=True).focus()
    d.page.keyboard.press("Tab")
    assert d.dialog.evaluate("el => el.contains(document.activeElement)"), "Focus escaped dialog"
    d.cancel(escape=True)
    expect(d.edit_button).to_be_focused()


@pytest.mark.edge_case
def test_description_mobile_editor(description_page):
    d = description_page
    d.page.set_viewport_size({"width": 375, "height": 812})
    d.assert_no_horizontal_overflow()
    d.open_editor()
    assert d.dialog.evaluate("el => el.scrollWidth <= el.clientWidth + 1")
    expect(d.editor).to_be_visible()
    expect(d.dialog.get_by_role("button", name="Save", exact=True)).to_be_in_viewport()
    d.cancel()


@pytest.mark.mutating
@pytest.mark.critical
@pytest.mark.parametrize("text", [
    "BISCUIT-Auto serves fresh biscuits and welcoming hospitality.",
    "A",
    "Café 🥐 नमस्ते 漢字 — $0, -1 and 3.5 are literal text.",
    "First paragraph.\nSecond paragraph.",
], ids=["happy-path", "one-character", "unicode-and-numbers", "multiline"])
def test_description_save_reload(description_page, description_backup, auth_session, text):
    d = description_page
    d.open_editor()
    d.editor.fill(text)
    d.save()
    expect(d.card).to_contain_text(text)
    d.open(auth_session.landing_url)
    expect(d.card).to_contain_text(text)
    d.open_editor()
    expect(d.editor).to_have_text(text, use_inner_text=True)
    d.cancel()


@pytest.mark.mutating
@pytest.mark.documentation
@pytest.mark.parametrize("empty", ["", "   "], ids=["empty", "whitespace"])
def test_description_clear_optional_field(description_page, description_backup, auth_session, empty):
    d = description_page
    d.open_editor()
    d.editor.fill("Temporary description before clear")
    d.save()
    d.open_editor()
    d.editor.fill(empty)
    d.save()
    d.open(auth_session.landing_url)
    expect(d.card).to_contain_text(d.EMPTY_TEXT)
    assert not (d.saved["description"] or "").strip()


@pytest.mark.mutating
@pytest.mark.edge_case
@pytest.mark.parametrize("text", [" ".join(["biscuits"] * 2001), "B" * 12000],
                         ids=["over-2000-words", "unbroken-12000-characters"])
def test_description_long_text_layout(description_page, description_backup, auth_session, text):
    d = description_page
    d.open_editor()
    d.editor.fill(text)
    d.save()
    d.open(auth_session.landing_url)
    assert d.saved["description"] == text
    d.assert_no_horizontal_overflow()
    d.page.set_viewport_size({"width": 375, "height": 812})
    d.assert_no_horizontal_overflow()


@pytest.mark.mutating
@pytest.mark.security
def test_description_xss_and_sql_literal(description_page, description_backup, auth_session):
    d = description_page
    d.page.add_init_script("window.__descriptionXss = false")
    text = '<img src=x onerror="window.__descriptionXss=true"><script>window.__descriptionXss=true</script> \' OR 1=1; --'
    d.open_editor()
    d.editor.fill(text)
    d.save()
    d.open(auth_session.landing_url)
    assert d.page.evaluate("window.__descriptionXss") is False
    expect(d.card.locator("script, img[onerror]")).to_have_count(0)
    expect(d.card).to_contain_text("OR 1=1; --")
    # Literal SQL-like text persistence is a UI regression check, not a backend SQLi audit.


@pytest.mark.mutating
def test_description_bold_format_persists(description_page, description_backup, auth_session):
    d = description_page
    d.open_editor()
    d.editor.fill("Fresh biscuits")
    d.editor.press("ControlOrMeta+a")
    d.dialog.get_by_role("button", name="Bold", exact=True).click()
    d.save()
    d.open(auth_session.landing_url)
    expect(d.card.locator("strong")).to_have_text("Fresh biscuits")


@pytest.mark.mutating
@pytest.mark.regression
@pytest.mark.xfail(
    reason="BC-DESC-001: Markdown Format resets to checked after save/reload; reproduced twice on 2026-12-10 (related to UI BUG_42)",
    strict=True,
    raises=MarkdownPreferenceReset,
)
def test_description_markdown_preference_persists(description_page, description_backup, auth_session):
    d = description_page
    d.open_editor()
    d.editor.fill("Description Markdown preference QA")
    d.markdown.uncheck()
    expect(d.markdown).not_to_be_checked()
    d.save()
    d.open(auth_session.landing_url)
    d.open_editor()
    d.markdown.focus()
    try:
        expect(d.markdown).not_to_be_checked()
    except AssertionError as exc:
        raise MarkdownPreferenceReset("Saved unchecked Markdown Format reopens checked") from exc
    d.cancel()
