"""Compatibility export for Page Objects using the shared BasePage."""

from pages.base_page import (
    HTTP_FAILURE_STATUSES,
    REACT_ERROR_BOUNDARY_TEXT,
    REACT_ROLE_CRASH_TEXT,
    BasePage,
    ResponsePredicate,
)

__all__ = [
    "BasePage",
    "HTTP_FAILURE_STATUSES",
    "REACT_ERROR_BOUNDARY_TEXT",
    "REACT_ROLE_CRASH_TEXT",
    "ResponsePredicate",
]
