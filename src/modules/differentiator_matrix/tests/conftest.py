"""No generation, no parallel mutations, verified brand restoration."""
from urllib.parse import urlsplit
import pytest
from src.modules.differentiator_matrix.pages.matrix_page import MatrixPage


@pytest.fixture
def matrix(request, page, auth_session, network_guard):
    forbidden, errors = [], []
    def protect(route):
        req = route.request
        path = urlsplit(req.url).path
        read_rpc = path in {"/rest/v1/rpc/get_enabled_feature_flags", "/rest/v1/rpc/get_brand_credit_summary"}
        is_write = req.method not in {"GET", "HEAD", "OPTIONS"} and not read_rpc
        allowed_table = path.rsplit("/", 1)[-1] in MatrixPage.TABLES
        if "/functions/v1/" in path or (
            "/rest/v1/" in path and is_write and (
                request.node.get_closest_marker("mutating") is None or not allowed_table)):
            forbidden.append((req.method, path))
            route.abort()
        else:
            route.continue_()
    page.route("**/*", protect)
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" and not any(
        h in msg.location.get("url", "") for h in ("clarity.ms", "/__l5e/trackevents")) else None)
    view = MatrixPage(page)
    view.open(auth_session.landing_url)
    yield view
    assert not forbidden, f"Forbidden generation/write attempt: {forbidden}"
    assert not errors, "Browser errors: " + "\n".join(errors)


@pytest.fixture
def matrix_backup(request, settings, matrix):
    assert settings.allow_mutations, "Set E2E_ALLOW_MUTATIONS=true"
    assert not hasattr(request.config, "workerinput"), "Matrix mutations must run sequentially"
    state = matrix.begin(settings.artifacts_dir)
    try:
        yield state
    finally:
        matrix.restore(state)
