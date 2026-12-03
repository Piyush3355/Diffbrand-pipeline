"""Share of Search cards, chart tooltips, and volume extraction."""

from __future__ import annotations

from decimal import Decimal

from playwright.sync_api import Locator, Page, expect

from src.core.base_page import BasePage
from src.utils.math_validators import parse_percentage, parse_volume


class ShareOfSearchPage(BasePage):
    PATH = "/audit/share-of-search"

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    @property
    def total_market_card(self) -> Locator:
        return self.page.get_by_test_id("sos-card-total-market")

    @property
    def competitors_card(self) -> Locator:
        return self.page.get_by_test_id("sos-card-competitors")

    @property
    def category_card(self) -> Locator:
        return self.page.get_by_test_id("sos-card-category")

    @property
    def brand_volume_card(self) -> Locator:
        return self.page.get_by_test_id("sos-card-brand")

    @property
    def sos_percentage_card(self) -> Locator:
        return self.page.get_by_test_id("sos-card-percentage")

    @property
    def chart(self) -> Locator:
        return self.page.get_by_test_id("sos-chart")

    @property
    def chart_tooltip(self) -> Locator:
        return self.page.get_by_test_id("sos-chart-tooltip")

    def open(self) -> None:
        self.goto(self.PATH)
        self.wait_for_visible(self.sos_percentage_card)

    def _volume_from(self, card: Locator) -> Decimal:
        value = card.get_by_test_id("sos-volume").inner_text()
        return parse_volume(value)

    def volumes(self) -> dict[str, Decimal]:
        return {
            "brand": self._volume_from(self.brand_volume_card),
            "total_market": self._volume_from(self.total_market_card),
            "competitors": self._volume_from(self.competitors_card),
            "category": self._volume_from(self.category_card),
        }

    def displayed_card_percentage(self) -> Decimal:
        return parse_percentage(self.sos_percentage_card.inner_text())

    def displayed_chart_percentage(self) -> Decimal:
        self.safe_click(self.chart)
        expect(self.chart_tooltip).to_be_visible()
        tooltip_percent = self.chart_tooltip.get_by_test_id("sos-tooltip-percentage")
        return parse_percentage(tooltip_percent.inner_text())
