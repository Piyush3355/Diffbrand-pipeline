"""Approved manual Campaign cases, with owned fixtures and exact restoration."""
from datetime import date
import json
import re
from urllib.parse import parse_qs, urlsplit

import pytest
from playwright.sync_api import expect

pytestmark = [pytest.mark.e2e, pytest.mark.campaigns, pytest.mark.mutating]


def test_create_evergreen_draft_links_existing_offer_and_persists(campaigns, campaign_backup):
    """CMP-02: manual creation preserves the selected offer and Draft defaults."""
    row = campaigns.create()
    offer = next(r for r in campaign_backup['brand_offer_core'] if r['name'] == campaigns.OFFER_NAME)
    assert row['offer_core'] == offer['id']
    assert row['status'] == 'Draft' and row['evergreen_campaign'] is True
    assert row['start_date'] is None and row['end_date'] is None
    assert row['testing_mix'] == {'brand': {'now': 70, 'next': 20, 'new': 10}, 'sales': {'now': 70, 'next': 20, 'new': 10}}
    assert json.loads(row['geography']) == [{'country': 'United States', 'state': '', 'county': '', 'zipCodes': []}]
    campaigns.reload()
    expect(campaigns.row(row['name'])).to_contain_text(campaigns.OFFER_NAME)
    campaigns.edit(row)
    expect(campaigns.offer_core_input).to_have_value(campaigns.OFFER_NAME)
    expect(campaigns.dialog.get_by_role('checkbox', name='Evergreen campaign', exact=True)).to_be_checked()
    campaigns.cancel()
    assert campaigns.named(row['name']) == row


def test_required_name_and_offer_block_submission(campaigns, campaign_backup):
    """CMP-03: independently missing required fields cannot submit data."""
    campaigns.open_create_form()
    campaigns.name_input.fill(campaigns.prefix)
    campaigns.country('United States')
    campaigns.dialog.get_by_role('checkbox', name='Evergreen campaign', exact=True).check()
    campaigns.reject()
    campaigns.offer_core_input.click()
    campaigns.page.get_by_role('option', name=campaigns.OFFER_NAME, exact=True).click()
    for value in ('', '   '):
        campaigns.name_input.fill(value)
        campaigns.reject()
    assert campaigns.writes == []
    campaigns.cancel()


def test_country_is_required_and_dependents_disabled_without_it(campaigns, campaign_backup):
    """CMP-07: an incomplete geography region is rejected without a write."""
    campaigns.prepare(country=None)
    for field in campaigns.dialog.get_by_placeholder('Select a country first', exact=True).all():
        expect(field).to_be_disabled()
    expect(campaigns.dialog.get_by_placeholder('Type a ZIP/postal code and press Enter', exact=True)).to_be_disabled()
    campaigns.reject('Each geography region must have a country selected.')
    assert campaigns.campaigns() == campaign_backup['brand_campaigns']
    campaigns.cancel()


@pytest.mark.regression
def test_non_evergreen_end_date_required_on_create_and_edit(campaigns, campaign_backup):
    """CMP-04 / DIFFBRAND-891: no missing End Date in Add or Edit."""
    start = date.today().replace(day=20)
    name = campaigns.prepare(evergreen=False)
    campaigns.date('Start date', start)
    campaigns.reject()
    assert campaigns.campaigns() == campaign_backup['brand_campaigns']
    campaigns.dialog.get_by_role('checkbox', name='Evergreen campaign', exact=True).check()
    campaigns.save()
    row = campaigns.named(name)
    campaigns.edit(row)
    campaigns.dialog.get_by_role('checkbox', name='Evergreen campaign', exact=True).uncheck()
    campaigns.date('Start date', start)
    campaigns.reject()
    assert campaigns.named(name) == row
    campaigns.cancel()


@pytest.mark.edge_case
def test_date_order_and_evergreen_round_trip_persist_without_stale_dates(campaigns, campaign_backup):
    """CMP-05/06: End before Start rejected; dated/evergreen transitions persist."""
    start, early, end = (date.today().replace(day=n) for n in (20, 19, 21))
    name = campaigns.prepare(evergreen=False)
    campaigns.date('Start date', start)
    campaigns.date('End date', early)
    campaigns.reject()
    campaigns.dismiss_notifications()
    campaigns.date('End date', end)
    campaigns.save()
    row = campaigns.named(name)
    assert row['start_date'][:10] == start.isoformat() and row['end_date'][:10] == end.isoformat()
    campaigns.reload()
    campaigns.edit(row)
    campaigns.dialog.get_by_role('checkbox', name='Evergreen campaign', exact=True).check()
    for label in ('Start date', 'End date'):
        expect(campaigns.dialog.get_by_role('button', name=label, exact=True)).to_be_disabled()
        expect(campaigns.dialog.get_by_role('button', name=label, exact=True)).to_have_text('Select date')
    campaigns.save()
    row = campaigns.named(name)
    assert row['evergreen_campaign'] is True and row['start_date'] is None and row['end_date'] is None
    campaigns.reload()
    campaigns.edit(row)
    campaigns.dialog.get_by_role('checkbox', name='Evergreen campaign', exact=True).uncheck()
    campaigns.date('Start date', start)
    campaigns.date('End date', end)
    campaigns.save()
    row = campaigns.named(name)
    assert row['evergreen_campaign'] is False
    assert row['start_date'][:10] == start.isoformat() and row['end_date'][:10] == end.isoformat()


def test_edit_name_and_optional_content_then_clear_persists(campaigns, campaign_backup):
    """CMP-11: rename and rich-text clearing preserve offer and allocation data."""
    row = campaigns.create()
    campaigns.edit(row)
    name = campaigns.prefix + '-Café 日本語'
    campaigns.name_input.fill(name)
    campaigns.fill_editor('goals', 'Qualified leads\nSecond line')
    campaigns.fill_editor('kill_criteria', 'Stop if no qualified enquiries')
    campaigns.save()
    saved = campaigns.named(name)
    assert saved['id'] == row['id'] and saved['offer_core'] == row['offer_core']
    assert saved['testing_mix'] == row['testing_mix']
    assert 'Qualified leads' in saved['goals'] and 'Stop if' in saved['kill_criteria']
    campaigns.reload()
    campaigns.edit(saved)
    expect(campaigns.editor('goals')).to_contain_text('Second line')
    expect(campaigns.editor('kill_criteria')).to_contain_text('Stop if')
    campaigns.fill_editor('goals', '')
    campaigns.fill_editor('kill_criteria', '')
    campaigns.save()
    cleared = campaigns.named(name)
    assert cleared['goals'] in (None, '') and cleared['kill_criteria'] in (None, '')
    campaigns.reload()
    campaigns.edit(cleared)
    expect(campaigns.editor('goals')).to_have_text('')
    expect(campaigns.editor('kill_criteria')).to_have_text('')
    campaigns.cancel()


def test_cancel_add_and_escape_edit_discard_multiple_fields(campaigns, campaign_backup):
    """CMP-12: discard touches no saved data and does not submit on Escape."""
    campaigns.prepare('unsaved')
    campaigns.fill_editor('goals', 'Unsaved goals')
    campaigns.cancel()
    assert campaigns.writes == []
    row = campaigns.create()
    campaigns.edit(row)
    campaigns.name_input.fill(campaigns.prefix + '-discard')
    campaigns.fill_editor('goals', 'Discard goals')
    campaigns.dialog.get_by_role('button', name=re.compile('^Growth ')).click()
    before_writes = len(campaigns.writes)
    campaigns.cancel(escape=True)
    assert len(campaigns.writes) == before_writes
    campaigns.reload()
    assert campaigns.named(row['name']) == row
    campaigns.edit(row)
    expect(campaigns.editor('goals')).to_have_text('')
    expect(campaigns.dialog.get_by_role('slider')).to_have_attribute('aria-valuenow', '10')
    campaigns.cancel()


@pytest.mark.edge_case
def test_phase_presets_and_brand_allocation_boundaries_persist(campaigns, campaign_backup):
    """CMP-09: complementary percentages and actual presets, without phase-policy guesses."""
    name = campaigns.prepare()
    slider = campaigns.dialog.get_by_role('slider')
    for phase, value in (('Startup', 10), ('Growth', 30), ('Mature', 60)):
        campaigns.dialog.get_by_role('button', name=re.compile('^' + phase + ' ')).click()
        expect(slider).to_have_attribute('aria-valuenow', str(value))
        expect(campaigns.dialog).to_contain_text(f'Sales Activation: {100-value}%')
    for value in (0, 1, 99, 100, 50):
        campaigns.allocation(value)
        expect(campaigns.dialog).to_contain_text(f'Sales Activation: {100-value}%')
    campaigns.save()
    row = campaigns.named(name)
    assert row['branding_percentage'] == 50 and row['sales_activation_percentage'] == 50
    campaigns.reload()
    campaigns.edit(row)
    expect(slider).to_have_attribute('aria-valuenow', '50')
    campaigns.cancel()


@pytest.mark.edge_case
def test_testing_mix_extremes_reset_isolation_and_persistence(campaigns, campaign_backup):
    """CMP-10: both distributions stay bounded and each Reset affects its own mix."""
    name = campaigns.prepare()
    default = {'now': 70, 'next': 20, 'new': 10}
    for kind in ('brand', 'sales'):
        for handle, percent in (('now', 100), ('now', 0), ('split', 100), ('split', 0), ('now', 40), ('split', 80)):
            campaigns.reset_mix(kind)
            campaigns.drag_mix(kind, handle, percent)
            mix = campaigns.mix(kind)
            assert set(mix) == {'now', 'next', 'new'}
            if handle == 'now' and percent in (0, 100):
                assert mix['now'] == percent
            assert sum(mix.values()) == 100 and all(0 <= v <= 100 for v in mix.values())
    sales = campaigns.mix('sales')
    campaigns.reset_mix('brand')
    assert campaigns.mix('brand') == default
    assert campaigns.mix('sales') == sales
    campaigns.drag_mix('brand', 'now', 35)
    brand = campaigns.mix('brand')
    campaigns.reset_mix('sales')
    assert campaigns.mix('sales') == default and campaigns.mix('brand') == brand
    campaigns.save()
    row = campaigns.named(name)
    assert row['testing_mix'] == {'brand': brand, 'sales': default}
    campaigns.reload()
    campaigns.edit(row)
    assert campaigns.mix('brand') == brand and campaigns.mix('sales') == default
    campaigns.cancel()


@pytest.mark.regression
@pytest.mark.edge_case
def test_postal_reported_payload_length_boundaries_and_persistence(campaigns, campaign_backup):
    """CMP-08 / DIFFBRAND-883: actual UI contract is 3–10 alphanumeric/space/hyphen characters."""
    name = campaigns.prepare()
    field = campaigns.dialog.get_by_placeholder('Type a ZIP/postal code and press Enter', exact=True)
    for invalid in ('12', '12345678901', '12#45', '000000000000000000002#@$$#^^'):
        field.fill(invalid)
        field.press('Enter')
        expect(field).to_have_attribute('aria-invalid', 'true')
        expect(campaigns.dialog).to_contain_text('Enter a ZIP / postal code of 3 to 10 characters')
    valid = ['123', '1234', '37203', '123456789', '1234567890']
    for code in valid:
        field.fill(code)
        field.press('Enter')
        expect(field).to_have_value('')
        expect(field).to_have_attribute('aria-invalid', 'false')
    campaigns.save()
    row = campaigns.named(name)
    assert json.loads(row['geography'])[0]['zipCodes'] == valid
    campaigns.reload()
    campaigns.edit(row)
    for code in valid:
        expect(campaigns.dialog.get_by_text(code, exact=True)).to_be_visible()
    campaigns.cancel()


def test_country_change_clears_dependents_and_preserves_second_region(campaigns, campaign_backup):
    """CMP-07: stale state/city cannot survive changing the first region's country."""
    name = campaigns.prepare()
    state = campaigns.dialog.get_by_placeholder('Select state / province', exact=True)
    state.click()
    state.fill('Tennessee')
    campaigns.dialog.locator('.stdropdown-item').filter(has_text=re.compile(r'Tennessee\s*$')).click()
    city = campaigns.dialog.get_by_placeholder('Select city', exact=True)
    city.click()
    city.fill('Nashville')
    campaigns.dialog.locator('.stdropdown-item').filter(has_text=re.compile(r'Nashville\s*$')).click()
    campaigns.dialog.get_by_role('button', name='Add region', exact=True).click()
    campaigns.country('United Kingdom', region=1)
    postal = campaigns.dialog.get_by_placeholder('Type a ZIP/postal code and press Enter', exact=True).nth(1)
    postal.fill('SW1A 1AA')
    postal.press('Enter')
    expect(postal).to_have_value('')
    campaigns.country('Canada', region=0)
    expect(campaigns.dialog.get_by_placeholder('Select a state first', exact=True).nth(0)).to_be_disabled()
    campaigns.save()
    row = campaigns.named(name)
    regions = json.loads(row['geography'])
    assert regions[0] == {'country': 'Canada', 'state': '', 'county': '', 'zipCodes': []}
    assert regions[1] == {'country': 'United Kingdom', 'state': '', 'county': '', 'zipCodes': ['SW1A 1AA']}
    campaigns.reload()
    campaigns.edit(row)
    expect(campaigns.dialog.get_by_placeholder('Select country', exact=True).nth(0)).to_have_value(re.compile('Canada'))
    expect(campaigns.dialog.get_by_placeholder('Select country', exact=True).nth(1)).to_have_value(re.compile('United Kingdom'))
    expect(campaigns.dialog.get_by_text('SW1A 1AA', exact=True)).to_be_visible()
    campaigns.cancel()


def test_archive_cancel_then_confirm_preserves_other_campaigns(campaigns, campaign_backup):
    """CMP-16 adapted: live Campaign actions expose Archive, not Delete."""
    row = campaigns.create()
    sibling = campaigns.create('sibling')
    campaigns.dismiss_notifications()
    campaigns.action(row['name'], 'Archive')
    confirm = campaigns.page.get_by_role('alertdialog', name='Archive campaign', exact=True)
    expect(confirm).to_contain_text(row['name'])
    confirm.get_by_role('button', name='Cancel', exact=True).click()
    expect(confirm).to_have_count(0)
    campaigns.page.keyboard.press('Escape')
    assert campaigns.named(row['name']) == row
    campaigns.action(row['name'], 'Archive')
    with campaigns.page.expect_response(lambda r: '/rest/v1/brand_campaigns' in r.url and r.request.method == 'PATCH') as saved:
        confirm.get_by_role('button', name='Archive', exact=True).click()
    assert saved.value.ok
    expect(confirm).to_have_count(0)
    campaigns.reload()
    archived = next(r for r in campaigns.campaigns() if r['id'] == row['id'])
    assert archived['status'] == 'Archived'
    assert campaigns.named(sibling['name']) == sibling
    assert archived['offer_core'] == row['offer_core'] and archived['testing_mix'] == row['testing_mix']


@pytest.mark.security
def test_stored_payloads_remain_inert_and_preserve_other_campaigns(campaigns, campaign_backup):
    """CMP-13: literal text storage/rendering is not evidence of SQLi immunity."""
    sibling = campaigns.create('unchanged')
    name = campaigns.prepare('security')
    payload = '<img src=x onerror=alert(1)> ' + "' OR 1=1 --"
    campaigns.name_input.fill(name + ' ' + payload)
    campaigns.fill_editor('goals', payload + '\nUnicode Café 日本語')
    campaigns.fill_editor('kill_criteria', payload)
    dialogs = []
    campaigns.page.on('dialog', lambda d: (dialogs.append(d.type), d.dismiss()))
    campaigns.save()
    row = campaigns.named(name + ' ' + payload)
    campaigns.reload()
    expect(campaigns.row(row['name'])).to_be_visible()
    campaigns.edit(row)
    expect(campaigns.editor('goals')).to_contain_text('Unicode Café 日本語')
    expect(campaigns.editor('kill_criteria')).to_contain_text("' OR 1=1 --")
    assert campaigns.dialog.locator('script,img[onerror],[onload]').count() == 0
    assert not dialogs
    campaigns.cancel()
    assert campaigns.named(sibling['name']) == sibling


def test_search_status_and_matrix_filters_use_matching_relationships(campaigns, campaign_backup):
    """CMP-15: two owned Drafts, literal search and real status/matrix intersection."""
    first, second = campaigns.create('Alpha'), campaigns.create('Beta')
    search = campaigns.main.get_by_role('textbox', name='Search by name', exact=True)
    search.fill(first['name'])
    expect(campaigns.row(first['name'])).to_be_visible()
    expect(campaigns.row(second['name'])).to_have_count(0)
    status = campaigns.main.get_by_role('textbox', name='Status', exact=True)
    status.click()
    campaigns.page.get_by_role('option', name='Draft', exact=True).click()
    expect(campaigns.row(first['name'])).to_be_visible()
    matrix = campaigns.main.get_by_role('textbox', name='Matrix item', exact=True)
    matrix.click()
    option = campaigns.page.get_by_role('option').filter(has_text='Custom Automation Platform')
    expect(option).to_have_count(1)
    option.click()
    expect(campaigns.row(first['name'])).to_be_visible()
    search.fill('QA-NO-MATCH-' + campaigns.prefix)
    expect(campaigns.main.get_by_text('No campaigns found.', exact=True)).to_be_visible()
    search.fill(campaigns.prefix)
    expect(campaigns.row(first['name'])).to_be_visible()
    expect(campaigns.row(second['name'])).to_be_visible()
    status.click()
    campaigns.page.get_by_role('option', name='Archived', exact=True).click()
    expect(campaigns.main.get_by_text('No campaigns found.', exact=True)).to_be_visible()


class CampaignSearchStaleResponse(AssertionError):
    """A confirmed old-page response replaces the current exact search result."""


@pytest.mark.regression
@pytest.mark.xfail(
    reason='CAMPAIGNS-SEARCH-001 (unfiled): an old page-2 search response overwrites the correct page-1 result (independently reproduced)',
    strict=True, raises=CampaignSearchStaleResponse)
def test_pagination_over_ten_owned_drafts_preserves_search_results(campaigns, campaign_backup):
    """CMP-18: eleven manually created Drafts remain reachable across page boundaries."""
    created = [campaigns.create(f'page-{i:02}') for i in range(11)]
    campaigns.dismiss_notifications()
    first = {r['id'] for r in campaigns.search_results(campaigns.prefix)}
    assert len(first) == 10
    second = {r['id'] for r in campaigns.list_page(2, campaigns.prefix)}
    assert len(second) == 1 and not first & second
    assert first | second == {r['id'] for r in created}
    # First verify ordinary page-1 search, matching the manual workflow.
    assert {r['id'] for r in campaigns.list_page(1, campaigns.prefix)} == first
    exact = campaigns.search_results(created[0]['name'])
    assert [(r['id'], r['name']) for r in exact] == [(created[0]['id'], created[0]['name'])]
    restored = {r['id'] for r in campaigns.search_results(campaigns.prefix)}
    assert restored == first

    # A search from page 2 sends both offset-10 and offset-0 reads. Release
    # the real old-page response last so this race does not randomly pass.
    campaigns.list_page(2, campaigns.prefix)
    target = created[0]['name']
    held = []
    pattern = '**/rest/v1/brand_campaigns?*'

    def hold_old_page(route):
        query = parse_qs(urlsplit(route.request.url).query)
        if (route.request.method == 'GET'
                and query.get('brand_id') == ['eq.' + campaigns.BRAND_ID]
                and query.get('name') == ['ilike.%' + target + '%']
                and query.get('offset') == ['10']):
            held.append((route, route.fetch()))
        else:
            route.fallback()

    campaigns.page.route(pattern, hold_old_page)
    try:
        with campaigns.page.expect_response(
                lambda r: campaigns._matches_list_response(r, target, 0)) as current:
            campaigns.main.get_by_role('textbox', name='Search by name', exact=True).fill(target)
        assert current.value.ok
        assert [r['id'] for r in current.value.json()] == [created[0]['id']]
        expect(campaigns.row(target)).to_be_visible()
        assert len(held) == 1, 'Expected one concurrent old-page request'
        route, response = held.pop()
        assert response.ok and response.json() == []
        with campaigns.page.expect_response(
                lambda r: campaigns._matches_list_response(r, target, 10)) as old:
            route.fulfill(response=response)
        old.value.finished()
        try:
            expect(campaigns.main.get_by_text('No campaigns found.', exact=True)).to_be_visible(timeout=5000)
        except AssertionError:
            expect(campaigns.row(target)).to_be_visible()
        else:
            campaigns.main.get_by_role('textbox', name='Search by name', exact=True).focus()
            raise CampaignSearchStaleResponse(
                'Correct offset-0 response contained the exact Campaign and rendered it; '
                'releasing the unchanged empty offset-10 response replaced it with No campaigns found.')
    finally:
        campaigns.page.unroute(pattern, hold_old_page)
        for route, response in held:
            route.fulfill(response=response)


@pytest.mark.regression
@pytest.mark.accessibility
def test_code_block_stays_contained_and_mobile_edit_controls_usable(campaigns, campaign_backup):
    """CMP-14 / global BUG_43: inspect the real rendered pre block at two widths."""
    name = campaigns.prepare('code')
    campaigns.fill_editor('goals', 'X' * 160)
    campaigns.editor('goals').click()
    campaigns.dialog.get_by_role('button', name='Code Block', exact=True).nth(0).click()
    expect(campaigns.editor('goals').locator('pre')).to_have_count(1)
    campaigns.name_input.click()
    campaigns.save()
    row = campaigns.named(name)
    campaigns.dismiss_notifications()
    campaigns.action(name, 'View')
    expect(campaigns.page.get_by_role('heading', name=name, exact=True)).to_be_visible(timeout=25000)
    block = campaigns.main.locator('pre').filter(has_text='X' * 160)
    expect(block).to_be_visible()
    for width in (1440, 375):
        campaigns.page.set_viewport_size({'width': width, 'height': 900})
        assert block.evaluate('e=>{const r=e.getBoundingClientRect(),p=e.parentElement.getBoundingClientRect();return r.left>=p.left-1 && r.right<=p.right+1 && r.right<=innerWidth+1;}'), 'Rendered code block escapes its container'
    campaigns.main.get_by_role('button', name='Back to campaigns', exact=True).click()
    expect(campaigns.row(name)).to_be_visible()
    campaigns.edit(row)
    campaigns.name_input.focus()
    expect(campaigns.name_input).to_be_focused()
    campaigns.submit.scroll_into_view_if_needed()
    expect(campaigns.submit).to_be_visible()
    campaigns.cancel()
