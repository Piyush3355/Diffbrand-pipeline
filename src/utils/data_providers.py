"""Reusable data matrices for boundary-value and negative E2E scenarios."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class InputCase:
    """A named input and the expected validation outcome."""

    case_id: str
    value: str
    is_valid: bool


@dataclass(frozen=True, slots=True)
class MixCase:
    """Primary and secondary archetype percentages and the expected total."""

    case_id: str
    primary: str
    secondary: str
    expected_total: int | None
    is_valid: bool


@dataclass(frozen=True, slots=True)
class FieldInputCase:
    """A form field and invalid value reported in the manual bug workbook."""

    case_id: str
    field_label: str
    value: str


BRAND_NAME_BOUNDARIES = (
    InputCase("minimum-one-character", "A", True),
    InputCase("maximum-255-characters", "B" * 255, True),
    InputCase("empty-name", "", False),
)

MALFORMED_DOMAIN_CASES = (
    InputCase("scheme-only", "http://", False),
    InputCase("missing-top-level-domain", "no-tld", False),
    InputCase("embedded-whitespace", "space in domain", False),
)

ARCHETYPE_MIX_BOUNDARIES = (
    MixCase("total-99", "99", "0", 99, False),
    MixCase("total-100", "60", "40", 100, True),
    MixCase("primary-100", "100", "0", 100, True),
    MixCase("total-101", "60", "41", 101, False),
    MixCase("empty-percentage", "", "100", None, False),
)

NEGATIVE_BRAND_PROFILE_VALUES = (
    FieldInputCase("negative-client-count", "Current Client Count", "-7"),
    FieldInputCase("negative-founded-year", "Year Founded", "-13"),
    FieldInputCase("negative-employee-count", "Employee Count", "-88"),
)

PERSONA_PROMPT_BOUNDARIES = (
    InputCase("one-character", "Q", True),
    InputCase("maximum-4000-characters", "x" * 4000, True),
    InputCase("over-maximum-4001-characters", "x" * 4001, False),
)

PERSONA_PROMPT_NEGATIVES = (
    InputCase("whitespace-only", "   \t\n  ", False),
    InputCase("sql-select-pattern", "' OR 1=1; --", True),
    InputCase("sql-union-pattern", "' UNION SELECT NULL --", True),
)

CONTENT_EXPORT_UNICODE = "Emoji 🎨 漢字 Кириллица café"

AI_ASSISTANT_DELAY_MS = 30_000
