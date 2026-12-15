"""Observed manual Campaign workflow; only owned Drafts may be changed."""
from __future__ import annotations

import json
import re
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from uuid import uuid4

from playwright.sync_api import expect, TimeoutError as PlaywrightTimeoutError
from src.core.base_page import BasePage


class CampaignsPage(BasePage):
    PATH = '/campaigns'
    SLUG = 'bddZxE1Ds3ca1mxAO4Wx'
    BRAND_ID = 'a8609737-d0d3-4f18-8e27-d0f837228ab2'
    OFFER_NAME = 'Custom Automation Platform (Flagship - L1) Offer Core for Default'

    def __init__(self, page):
        super().__init__(page)
        self.prefix = 'QA-CMP-' + uuid4().hex[:10]
        self.writes = []
        self.owned = set()
        page.on('response', self._observe)

    def _observe(self, response):
        req = response.request
        table = urlsplit(response.url).path.rsplit('/', 1)[-1]
        if table in {'brand_campaigns', 'brand_offer_core'} and req.method == 'GET':
            self.api_base = response.url.split('/rest/v1/')[0] + '/rest/v1/'
            self.headers = {k: v for k, v in req.all_headers().items()
                            if k.lower() in {'authorization', 'apikey'}}
        if table == 'brand_campaigns' and req.method in {'POST', 'PATCH', 'DELETE'}:
            self.writes.append({'method': req.method, 'status': response.status,
                                'body': req.post_data_json})
            if response.ok and req.method == 'POST':
                try:
                    data = response.json()
                    for row in data if isinstance(data, list) else [data]:
                        if isinstance(row, dict) and row.get('name', '').startswith(self.prefix):
                            self.owned.add(row['id'])
                except ValueError:
                    pass

    @property
    def main(self):
        return self.page.locator('main')

    @property
    def dialog(self):
        return self.page.get_by_role('dialog').filter(has=self.page.get_by_role('textbox', name='Name', exact=True))

    @property
    def name_input(self):
        return self.dialog.get_by_role('textbox', name='Name', exact=True)

    @property
    def offer_core_input(self):
        return self.dialog.get_by_role('textbox', name='Offer Core', exact=True)

    @property
    def submit(self):
        return self.dialog.get_by_role('button', name=re.compile(r'^(Create Campaign|Save Changes)$'))

    def open(self, landing_url):
        assert urlsplit(landing_url).path == f'/{self.SLUG}/brand-brief', 'BISCUIT-Auto only'
        self.goto_workspace_path(self.PATH, landing_url)
        expect(self.main.get_by_role('heading', name='Campaigns', exact=True)).to_be_visible()
        self.page.wait_for_load_state('networkidle')
        assert hasattr(self, 'headers'), 'Authenticated campaign read must finish'

    def open_create_form(self):
        # The dialog asynchronously fetches brand defaults and then resets its
        # fields. An enabled Offer selector alone does not mean this has finished.
        with self.page.expect_response(lambda r: urlsplit(r.url).path.endswith('/brands')
                and 'campaign_settings' in parse_qs(urlsplit(r.url).query).get('select', [''])[0]) as defaults:
            self.main.get_by_role('button', name='Add Campaign', exact=True).click()
        assert defaults.value.ok, 'Campaign defaults request failed'
        defaults.value.finished()
        expect(self.name_input).to_be_visible()
        expect(self.offer_core_input).to_be_enabled(timeout=25000)
        self.page.wait_for_load_state('networkidle')
        expect(self.dialog.locator('[contenteditable=true]')).to_have_count(2)

    def prepare(self, suffix='A', evergreen=True, country='United States'):
        self.open_create_form()
        self.dialog.get_by_role('checkbox', name='Evergreen campaign', exact=True).set_checked(evergreen)
        if country:
            self.country(country)
        self.offer_core_input.click()
        option = self.page.get_by_role('option', name=self.OFFER_NAME, exact=True)
        expect(option).to_be_visible()
        option.click()
        expect(option).to_have_count(0)
        expect(self.offer_core_input).to_have_value(self.OFFER_NAME)
        self.name_input.fill(self.prefix + '-' + suffix)
        expect(self.name_input).to_have_value(self.prefix + '-' + suffix)
        return self.prefix + '-' + suffix

    def editor(self, field):
        return self.dialog.locator('[contenteditable=true]').nth({'goals': 0, 'kill_criteria': 1}[field])

    def fill_editor(self, field, text):
        editor = self.editor(field)
        editor.click()
        editor.press('ControlOrMeta+A')
        editor.press('Backspace')
        for index, line in enumerate(text.split('\n')):
            if index:
                editor.press('Enter')
            if line:
                self.page.keyboard.insert_text(line)
        self.name_input.click()
        expect(editor).to_have_text(text, use_inner_text=True)

    def cancel(self, escape=False):
        self.dismiss_notifications()
        if escape:
            self.page.keyboard.press('Escape')
        else:
            self.dialog.get_by_role('button', name='Cancel', exact=True).click()
        expect(self.dialog).to_have_count(0)

    def rows(self, table, query):
        response = self.page.request.get(self.api_base + table + '?' + query, headers=self.headers)
        assert response.ok, f'Read {table}: HTTP {response.status}'
        return response.json()

    def campaigns(self):
        return self.rows('brand_campaigns', f'select=*&brand_id=eq.{self.BRAND_ID}&order=id.asc')

    def offers(self):
        return self.rows('brand_offer_core', f'select=*&brand_id=eq.{self.BRAND_ID}&order=id.asc')

    def snapshot(self):
        state = {t: self.rows(t, f'select=*&brand_id=eq.{self.BRAND_ID}&order=id.asc')
                 for t in ('brand_campaigns', 'brand_offer_core', 'brand_groups', 'brand_personas', 'differentiator_matrices')}
        state['brands'] = self.rows('brands', f'select=id,settings,brand_brief_data&id=eq.{self.BRAND_ID}')
        mids = [r['id'] for r in state['differentiator_matrices']]
        state['differentiator_items'] = self.rows('differentiator_items', 'select=*&matrix_id=in.(' + ','.join(mids) + ')&order=id.asc') if mids else []
        return state

    def begin(self, artifacts_dir):
        self.baseline = self.snapshot()
        target = Path(artifacts_dir) / 'state' / (self.prefix + '.json')
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(self.baseline, indent=2))
        return self.baseline

    @staticmethod
    def normalize(rows):
        return sorted(json.dumps(row, sort_keys=True) for row in rows)

    def restore(self, before):
        try:
            self.page.wait_for_load_state('networkidle', timeout=20000)
        finally:
            self.page.goto('about:blank')
            old_ids = {r['id'] for r in before['brand_campaigns']}
            for row in self.campaigns():
                if row.get('name', '').startswith(self.prefix) and row['id'] not in old_ids:
                    self.owned.add(row['id'])
            for row_id in self.owned - old_ids:
                response = self.page.request.delete(self.api_base + 'brand_campaigns?id=eq.' + row_id + '&brand_id=eq.' + self.BRAND_ID, headers=self.headers)
                assert response.ok, f'Clean owned Campaign: HTTP {response.status}'
            after = self.snapshot()
            # Original Campaigns/offers are never edited by this suite. Preserve
            # external writes and report conflicts rather than overwrite them.
            for table in before:
                assert self.normalize(after[table]) == self.normalize(before[table]), f'State changed after cleanup: {table}'

    def reload(self):
        self.page.reload()
        self.page.wait_for_load_state('networkidle')

    def _matches_list_response(self, response, search, offset):
        """Match the requested filter, not another request sharing its prefix."""
        parts = urlsplit(response.url)
        query = parse_qs(parts.query)
        return (
            response.request.method == 'GET'
            and parts.path.endswith('/rest/v1/brand_campaigns')
            and query.get('brand_id') == ['eq.' + self.BRAND_ID]
            and query.get('name') == ['ilike.%' + search + '%']
            and query.get('offset', ['0']) == [str(offset)]
            and query.get('limit') == ['10']
        )

    def _rendered_list_response(self, response):
        assert response.ok, f'Campaign list: HTTP {response.status}'
        rows = response.json()
        assert isinstance(rows, list), 'Campaign list response must be an array'
        self.page.wait_for_load_state('networkidle')
        if rows:
            # Assert the DOM once against the completed response. Reading the
            # live cells again after this assertion can capture the next render
            # (including its loading/empty row) instead of the asserted result.
            expect(self.main.locator('tbody tr td:first-child')).to_have_text(
                [row['name'] for row in rows], timeout=15000)
        else:
            expect(self.main.get_by_text('No campaigns found.', exact=True)).to_be_visible()
        return rows

    def search_results(self, text):
        with self.page.expect_response(
                lambda r: self._matches_list_response(r, text, 0)) as loaded:
            self.main.get_by_role('textbox', name='Search by name', exact=True).fill(text)
        return self._rendered_list_response(loaded.value)

    def list_page(self, number, search):
        with self.page.expect_response(
                lambda r: self._matches_list_response(r, search, (number - 1) * 10)) as loaded:
            self.main.get_by_role('button', name=str(number), exact=True).click()
        return self._rendered_list_response(loaded.value)

    def named(self, name):
        rows = [r for r in self.campaigns() if r['name'] == name and not r.get('deleted_at')]
        assert len(rows) == 1, f'Expected one Campaign named {name!r}, got {len(rows)}'
        self.owned.add(rows[0]['id'])
        return rows[0]

    def save(self):
        self.dismiss_notifications()
        with self.page.expect_response(lambda r: '/rest/v1/brand_campaigns' in r.url and r.request.method in {'POST', 'PATCH'}, timeout=25000) as saved:
            self.submit.click()
        assert saved.value.ok, f'Campaign save: HTTP {saved.value.status}'
        expect(self.dialog).to_have_count(0, timeout=25000)
        self.page.wait_for_load_state('networkidle')

    def create(self, suffix='A'):
        name = self.prepare(suffix)
        self.save()
        return self.named(name)

    def country(self, name, region=0):
        field = self.dialog.get_by_placeholder('Select country', exact=True).nth(region)
        field.click()
        field.fill(name)
        self.dialog.locator('.stdropdown-item').filter(has_text=re.compile(r'\b' + re.escape(name) + r'$')).click()
        expect(field).to_have_value(re.compile(re.escape(name)))

    def row(self, name):
        return self.main.locator('tbody tr').filter(has=self.page.get_by_role('cell', name=name, exact=True))

    def action(self, name, action):
        self.row(name).locator('button[aria-haspopup=menu]').click()
        self.page.get_by_role('menuitem', name=action, exact=True).click()

    def edit(self, row):
        assert row['id'] in self.owned, 'Only owned Campaigns may be edited'
        self.action(row['name'], 'Edit')
        expect(self.name_input).to_have_value(row['name'])

    def date(self, label, value):
        field = self.dialog.get_by_role('button', name=label, exact=True)
        field.click()
        day = self.page.get_by_role('button', name=f'{value.day} {value:%B %Y}', exact=True)
        day.click()
        expect(day).to_have_count(0)
        expect(field).to_have_attribute('aria-expanded', 'false')
        expect(field).to_have_text(f'{value:%B} {value.day}, {value.year}')

    def reject(self, message=None):
        self.dismiss_notifications()
        count = len(self.writes)
        if self.submit.is_enabled():
            self.submit.click()
            if message is not None:
                expect(self.page.get_by_role('alert').filter(has_text=message)).to_be_visible()
        else:
            expect(self.submit).to_be_disabled()
        self.page.wait_for_load_state('networkidle')
        assert len(self.writes) == count, 'Rejected Campaign was written'
        expect(self.dialog).to_be_visible()

    def allocation(self, value):
        slider = self.dialog.get_by_role('slider')
        slider.focus()
        slider.press('Home')
        for _ in range(value):
            slider.press('ArrowRight')
        expect(slider).to_have_attribute('aria-valuenow', str(value))

    def mix(self, kind):
        bar = self.dialog.locator(f'[data-testing-mix-bar={kind}]')
        text = bar.locator('xpath=..').inner_text()
        return {key.lower(): int(value) for key, value in re.findall(r'(Now|Next|New): (\d+)%', text)}

    def drag_mix(self, kind, handle, percent):
        bar = self.dialog.locator(f'[data-testing-mix-bar={kind}]')
        thumb = bar.locator('[title^="Drag to adjust Now"]' if handle == 'now' else '[title^="Drag to adjust Next/New"]')
        thumb.scroll_into_view_if_needed()
        box, target = thumb.bounding_box(), bar.bounding_box()
        self.page.mouse.move(box['x'] + box['width']/2, box['y'] + box['height']/2)
        self.page.mouse.down()
        self.page.mouse.move(target['x'] + target['width'] * percent / 100, target['y'] + target['height']/2, steps=12)
        self.page.mouse.up()

    def reset_mix(self, kind):
        self.dialog.get_by_text(kind.title(), exact=True).locator('xpath=..').get_by_role('button', name='Reset', exact=True).click()

    def dismiss_notifications(self):
        for alert_id in self.page.get_by_role('alert').evaluate_all('es=>es.map(e=>e.id)'):
            alert = self.page.locator('[role=alert][id=' + json.dumps(alert_id) + ']')
            try:
                alert.get_by_role('button').click(timeout=1500)
            except PlaywrightTimeoutError:
                expect(alert).to_have_count(0, timeout=15000)
            else:
                expect(alert).to_have_count(0, timeout=15000)
