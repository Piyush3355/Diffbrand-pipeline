"""Segments fixtures prohibit parallel mutations and verify full restoration."""

from urllib.parse import urlsplit

import pytest

from src.modules.customers.pages.segments_page import SegmentsPage


@pytest.fixture
def segments(request, page, auth_session, network_guard):
    errors = []
    blocked_functions = []
    def block_functions(route):
        blocked_functions.append(route.request.url)
        route.abort()
    # The inspected manual workflow uses REST only. Edge functions are outside
    # this suite's scope and may invoke paid AI (notably Active activation).
    page.route("**/functions/v1/**", block_functions)
    unexpected_writes = []
    if request.node.get_closest_marker("mutating") is None:
        def read_only_rest(route):
            req = route.request
            is_read_rpc = urlsplit(req.url).path in {
                "/rest/v1/rpc/get_enabled_feature_flags",
                "/rest/v1/rpc/get_brand_credit_summary",
            }
            if req.method in {"GET", "HEAD", "OPTIONS"} or is_read_rpc:
                route.continue_()
            else:
                unexpected_writes.append((req.method, req.url))
                route.abort()
        page.route("**/rest/v1/**", read_only_rest)
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("console", lambda message: errors.append(message.text)
            if message.type == "error" and not any(
                host in message.location.get("url", "")
                for host in ("clarity.ms", "/__l5e/trackevents")) else None)
    view = SegmentsPage(page)
    view.open(auth_session.landing_url)
    yield view
    assert not errors, "Browser errors: " + "\n".join(errors)
    assert not blocked_functions, "Unexpected Edge function attempt was blocked: " + str(blocked_functions)
    assert not unexpected_writes, "Read-only test attempted to persist data: " + str(unexpected_writes)


@pytest.fixture
def segments_backup(request, settings, segments):
    assert settings.allow_mutations, "Run with E2E_ALLOW_MUTATIONS=true"
    assert not hasattr(request.config, "workerinput"), "Mutating Segments tests must run sequentially"
    state = segments.snapshot()
    try:
        yield state
    finally:
        segments.restore(state)
