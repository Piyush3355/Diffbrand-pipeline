"""Share of Search (SoS) and Market Share of Search (MSS) scoring helpers."""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal


def parse_volume(raw: str) -> Decimal:
    """Parse UI volume strings such as '1,234', '12.4K', '3.2M' into an exact Decimal."""
    cleaned = raw.strip().replace(",", "").replace(" ", "").upper()
    if cleaned.endswith("%"):
        cleaned = cleaned[:-1]
    multiplier = Decimal("1")
    if cleaned.endswith("K"):
        multiplier = Decimal("1000")
        cleaned = cleaned[:-1]
    elif cleaned.endswith("M"):
        multiplier = Decimal("1000000")
        cleaned = cleaned[:-1]
    elif cleaned.endswith("B"):
        multiplier = Decimal("1000000000")
        cleaned = cleaned[:-1]
    if cleaned == "":
        raise ValueError(f"Cannot parse volume from '{raw}'")
    return Decimal(cleaned) * multiplier


def parse_percentage(raw: str) -> Decimal:
    cleaned = raw.strip().replace("%", "").replace(",", "")
    return Decimal(cleaned)


def share_of_search(brand_volume: Decimal, total_volume: Decimal, *, places: int = 1) -> Decimal:
    """SoS % = (Brand Volume / Total Volume) * 100, half-up rounded."""
    if total_volume == 0:
        raise ZeroDivisionError("Total market volume is 0; SoS is undefined")
    ratio = (brand_volume / total_volume) * Decimal("100")
    quantize = Decimal("1").scaleb(-places)
    return ratio.quantize(quantize, rounding=ROUND_HALF_UP)


def mss_score(
    brand_volume: Decimal,
    competitor_volume: Decimal,
    category_volume: Decimal,
    *,
    places: int = 1,
) -> Decimal:
    """
    MSS = brand / (brand + competitors + category) * 100.

    Used when the UI splits Total Market into brand + competitors + category buckets.
    """
    total = brand_volume + competitor_volume + category_volume
    return share_of_search(brand_volume, total, places=places)


def assert_percentages_equal(expected: Decimal, actual: Decimal, *, places: int = 1) -> None:
    quantize = Decimal("1").scaleb(-places)
    left = expected.quantize(quantize, rounding=ROUND_HALF_UP)
    right = actual.quantize(quantize, rounding=ROUND_HALF_UP)
    if left != right:
        raise AssertionError(f"Percentage mismatch: expected {left}% got {right}%")
