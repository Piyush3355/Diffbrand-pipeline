"""OC-04: literal search and usable existing-offer references without AI."""
import pytest
from playwright.sync_api import expect

pytestmark = [pytest.mark.e2e, pytest.mark.campaigns]


@pytest.mark.security
def test_offer_search_matches_existing_name_and_inert_no_results(offers):
    """TC_CMP_003/007/008: verify real populated data, then literal nonmatches."""
    original = offers.result_names()
    assert offers.OFFER_NAME in original
    for text in ('Custom Automation', offers.OFFER_NAME):
        offers.search.fill(text)
        expect(offers.main.get_by_role('cell', name=offers.OFFER_NAME, exact=True)).to_be_visible()
        assert offers.result_names() == [offers.OFFER_NAME]
    dialogs = []
    offers.page.on('dialog', lambda d: (dialogs.append(d.type), d.dismiss()))
    for text in ("' OR 1=1; --", '<script>alert(1)</script>', 'Z' * 5000):
        offers.search.fill(text)
        expect(offers.main.get_by_role('cell', name='No items match your search criteria', exact=True)).to_be_visible()
        assert offers.result_names() == []
    assert not dialogs
    offers.search.fill('')
    expect(offers.main.get_by_role('cell', name=offers.OFFER_NAME, exact=True)).to_be_visible()
    assert offers.result_names() == original


@pytest.mark.accessibility
def test_offer_table_mobile_scroll_preserves_row_actions(offers):
    """TC_CMP_009: one existing offer stays reachable in a scrolling table."""
    offers.page.set_viewport_size({'width': 375, 'height': 812})
    row = offers.main.get_by_role('row').filter(has_text=offers.OFFER_NAME)
    expect(row).to_be_visible()
    action = row.get_by_role('button')
    action.scroll_into_view_if_needed()
    action.click()
    expect(offers.page.get_by_role('menuitem', name='View Content', exact=True)).to_be_visible()
    offers.page.keyboard.press('Escape')
    assert offers.main.get_by_role('table').evaluate('e=>{for(let p=e.parentElement;p;p=p.parentElement){if(p.scrollWidth>p.clientWidth && ["auto","scroll"].includes(getComputedStyle(p).overflowX))return true;}return false;}')
