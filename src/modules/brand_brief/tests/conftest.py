"""Shared fixtures for Brand Brief tests with automatic state restoration."""

from __future__ import annotations

from collections.abc import Generator

import pytest
from playwright.sync_api import Page

from src.core.conftest import AuthSession
from src.modules.brand_brief.pages.brand_brief_page import (
    BrandBriefPage,
    BusinessProfileSnapshot,
    ContactInfoSnapshot,
    CustomersSnapshot,
    IndustrySnapshot,
    SuccessSnapshot,
    SwotSnapshot,
)
from src.modules.brand_brief.pages.brand_brief_sections_page import (
    AssetsSnapshot,
    BrandBriefSectionsPage,
    DesignVocabularySnapshot,
    IdentitySnapshot,
)
from src.utils.api_interceptor import NetworkGuard


@pytest.fixture
def brand_brief_page(
    page: Page,
    auth_session: AuthSession,
    network_guard: NetworkGuard,
) -> BrandBriefPage:
    """Open the Brand Brief page with active network & UI crash guards."""
    brief = BrandBriefPage(page)
    brief.open(auth_session.landing_url)
    return brief


@pytest.fixture
def contact_info_backup(
    brand_brief_page: BrandBriefPage,
    auth_session: AuthSession,
    allow_workspace_mutations: None,
) -> Generator[ContactInfoSnapshot, None, None]:
    """Snapshot Contact Information before a mutating test and restore it after."""
    snapshot = brand_brief_page.snapshot_contact_info()
    try:
        yield snapshot
    finally:
        brand_brief_page.open(auth_session.landing_url)
        brand_brief_page.restore_contact_info(snapshot)


@pytest.fixture
def business_profile_backup(
    brand_brief_page: BrandBriefPage,
    auth_session: AuthSession,
    allow_workspace_mutations: None,
) -> Generator[BusinessProfileSnapshot, None, None]:
    """Snapshot Business Profile before a mutating test and restore it after."""
    snapshot = brand_brief_page.snapshot_business_profile()
    try:
        yield snapshot
    finally:
        brand_brief_page.open(auth_session.landing_url)
        brand_brief_page.restore_business_profile(snapshot)


@pytest.fixture
def industry_backup(
    brand_brief_page: BrandBriefPage,
    auth_session: AuthSession,
    allow_workspace_mutations: None,
) -> Generator[IndustrySnapshot, None, None]:
    """Snapshot Industry & Competitors before a mutating test and restore cleanly."""
    snapshot = brand_brief_page.snapshot_industry()
    try:
        yield snapshot
    finally:
        brand_brief_page.open(auth_session.landing_url)
        brand_brief_page.restore_industry(snapshot)


@pytest.fixture
def customers_backup(
    brand_brief_page: BrandBriefPage,
    auth_session: AuthSession,
    allow_workspace_mutations: None,
) -> Generator[CustomersSnapshot, None, None]:
    """Snapshot Customers (TAM/SAM/SOM) before a mutating test and restore cleanly."""
    snapshot = brand_brief_page.snapshot_customers()
    try:
        yield snapshot
    finally:
        brand_brief_page.open(auth_session.landing_url)
        brand_brief_page.restore_customers(snapshot)


@pytest.fixture
def success_backup(
    brand_brief_page: BrandBriefPage,
    auth_session: AuthSession,
    allow_workspace_mutations: None,
) -> Generator[SuccessSnapshot, None, None]:
    """Snapshot Success section before a mutating test and restore cleanly."""
    snapshot = brand_brief_page.snapshot_success()
    try:
        yield snapshot
    finally:
        brand_brief_page.open(auth_session.landing_url)
        brand_brief_page.restore_success(snapshot)


@pytest.fixture
def swot_backup(
    brand_brief_page: BrandBriefPage,
    auth_session: AuthSession,
    allow_workspace_mutations: None,
) -> Generator[SwotSnapshot, None, None]:
    """Snapshot SWOT Analysis before a mutating test and restore cleanly."""
    snapshot = brand_brief_page.snapshot_swot()
    try:
        yield snapshot
    finally:
        brand_brief_page.open(auth_session.landing_url)
        brand_brief_page.restore_swot(snapshot)


@pytest.fixture
def sections_page(
    page: Page,
    auth_session: AuthSession,
    network_guard: NetworkGuard,
) -> BrandBriefSectionsPage:
    """Open the authenticated Brand Brief workspace for sections 1.7+."""
    bp = BrandBriefSectionsPage(page)
    bp.open(auth_session.landing_url)
    return bp


@pytest.fixture
def assets_backup(
    sections_page: BrandBriefSectionsPage,
    auth_session: AuthSession,
    allow_workspace_mutations: None,
) -> Generator[AssetsSnapshot, None, None]:
    snapshot = sections_page.snapshot_assets()
    try:
        yield snapshot
    finally:
        sections_page.open(auth_session.landing_url)
        sections_page.restore_assets(snapshot)
        sections_page.open(auth_session.landing_url)
        assert sections_page.snapshot_assets() == snapshot, "Assets content was not restored"


@pytest.fixture
def identity_backup(
    sections_page: BrandBriefSectionsPage,
    auth_session: AuthSession,
    allow_workspace_mutations: None,
) -> Generator[IdentitySnapshot, None, None]:
    snapshot = sections_page.snapshot_identity()
    try:
        yield snapshot
    finally:
        sections_page.open(auth_session.landing_url)
        sections_page.restore_identity(snapshot)


@pytest.fixture
def design_vocab_backup(
    sections_page: BrandBriefSectionsPage,
    auth_session: AuthSession,
    allow_workspace_mutations: None,
) -> Generator[DesignVocabularySnapshot, None, None]:
    snapshot = sections_page.snapshot_design_vocab()
    try:
        yield snapshot
    finally:
        sections_page.open(auth_session.landing_url)
        sections_page.restore_design_vocab(snapshot)


