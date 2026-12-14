"""Brand Core fixtures enforce sequential writes and exact state restoration."""

import pytest

from src.modules.brand_core.pages.description_page import DescriptionPage
from src.modules.brand_core.pages.identity_page import IdentityPage


@pytest.fixture
def description_page(page, auth_session, network_guard):
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("console", lambda message: errors.append(message.text) if message.type == "error"
            and not any(host in message.location.get("url", "") for host in
                        ("clarity.ms", "/__l5e/trackevents")) else None)
    description = DescriptionPage(page)
    description.open(auth_session.landing_url)
    yield description
    assert not errors, "Browser errors: " + "\n".join(errors)


@pytest.fixture
def description_backup(request, settings, description_page, auth_session):
    assert settings.allow_mutations, "Run with E2E_ALLOW_MUTATIONS=true"
    assert not hasattr(request.config, "workerinput"), "Run mutating tests without xdist"
    snapshot = description_page.snapshot()
    try:
        yield snapshot
    finally:
        description_page.restore(snapshot, auth_session.landing_url)


@pytest.fixture
def identity_page(page, auth_session, network_guard):
    identity = IdentityPage(page)
    identity.open(auth_session.landing_url)
    return identity


@pytest.fixture
def identity_backup(request, settings, identity_page):
    assert settings.allow_mutations, "Run with E2E_ALLOW_MUTATIONS=true"
    assert not hasattr(request.config, "workerinput"), "Run mutating tests without xdist"
    snapshot = identity_page.snapshot()
    try:
        yield snapshot
    finally:
        identity_page.restore(snapshot)
