"""Campaign-only writes, fresh snapshots and sequential owned-data cleanup."""
from urllib.parse import urlsplit, parse_qs
import pytest
from src.modules.campaigns.pages.campaigns_page import CampaignsPage
from src.modules.campaigns.pages.offer_core_page import OfferCorePage


@pytest.fixture
def campaign_guard(request, page, network_guard):
    blocked, errors = [], []
    def protect(route):
        r = route.request
        path = urlsplit(r.url).path
        write = r.method not in {'GET', 'HEAD', 'OPTIONS'}
        read_rpc = path in {'/rest/v1/rpc/get_enabled_feature_flags', '/rest/v1/rpc/get_brand_credit_summary'}
        allowed = path.endswith('/brand_campaigns') and request.node.get_closest_marker('mutating') is not None
        if '/functions/v1/' in path or ('/rest/v1/' in path and write and not read_rpc and not allowed):
            blocked.append((r.method, path))
            route.abort()
        elif path.endswith('/brand_campaigns') and write:
            view = getattr(page, '_qa_campaign_view', None)
            payload = r.post_data_json
            rows = payload if isinstance(payload, list) else [payload]
            query = parse_qs(urlsplit(r.url).query)
            if r.method == 'POST':
                owned_write = view is not None and all(isinstance(row, dict)
                    and row.get('name', '').startswith(view.prefix)
                    and row.get('brand_id') == view.BRAND_ID for row in rows)
            else:
                owned_write = view is not None and query.get('id', [''])[0] in {'eq.' + id for id in view.owned}
            publishes = any(isinstance(row, dict) and str(row.get('status', '')).lower() == 'published' for row in rows)
            if not owned_write or publishes:
                blocked.append((r.method, 'Unowned Campaign write or publication'))
                route.abort()
            else:
                route.continue_()
        else:
            route.continue_()
    page.route('**/*', protect)
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('console', lambda msg: errors.append(msg.text) if msg.type == 'error' and not any(
        host in msg.location.get('url', '') for host in ('clarity.ms', '/__l5e/trackevents')) else None)
    yield
    assert not blocked, f'Forbidden writes/AI: {blocked}'
    assert not errors, 'Browser errors: ' + '\n'.join(errors)


@pytest.fixture
def campaigns(page, auth_session, campaign_guard):
    view = CampaignsPage(page)
    page._qa_campaign_view = view
    view.open(auth_session.landing_url)
    return view


@pytest.fixture
def offers(page, auth_session, campaign_guard):
    view = OfferCorePage(page)
    view.open(auth_session.landing_url)
    before = view.snapshot()
    yield view
    assert view.snapshot() == before, 'Read-only Offer Core test changed brand state'


@pytest.fixture
def campaign_backup(request, settings, campaigns):
    assert settings.allow_mutations, 'Set E2E_ALLOW_MUTATIONS=true'
    assert not hasattr(request.config, 'workerinput'), 'Campaign mutations must run sequentially'
    before = campaigns.begin(settings.artifacts_dir)
    try:
        yield before
    finally:
        campaigns.restore(before)
