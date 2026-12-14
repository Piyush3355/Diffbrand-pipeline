"""Read-only Offer Core list; generation and questionnaire actions are excluded."""
import re
from playwright.sync_api import expect
from src.modules.campaigns.pages.campaigns_page import CampaignsPage


class OfferCorePage(CampaignsPage):
    PATH = '/offer-core'

    def open(self, landing_url):
        assert '/' + self.SLUG + '/brand-brief' in landing_url, 'BISCUIT-Auto only'
        self.goto_workspace_path(self.PATH, landing_url)
        expect(self.main.get_by_role('heading', name='Brand Offer Core', exact=True)).to_be_visible()
        self.page.wait_for_load_state('networkidle')
        expect(self.main.get_by_role('row').filter(has_text=self.OFFER_NAME)).to_be_visible(timeout=25000)

    @property
    def search(self):
        return self.main.get_by_role('textbox', name='Search offer core', exact=True)

    def result_names(self):
        return self.main.locator('tbody tr').evaluate_all("es=>es.filter(e=>e.querySelectorAll('td').length===7).map(e=>e.querySelector('td').innerText)")

    def filter(self, label, value):
        self.main.get_by_role('textbox', name=label, exact=True).click()
        self.page.get_by_role('option', name=value, exact=True).click()
        self.page.wait_for_load_state('networkidle')
