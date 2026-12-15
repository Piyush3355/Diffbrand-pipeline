# Campaigns and Offer Core automation

Use the authorized BISCUIT-Auto Manager account. Keep other brand writes paused during execution. The full suite runs sequentially because Campaign fixtures share a brand. Every mutating case saves a fresh snapshot, creates only owned Drafts and removes them in `finally`, comparing the original Campaigns, offers, brand settings/Brief, Segments, Personas and Matrix state afterward. AI functions and unowned browser writes are blocked. The existing offer remains unchanged.

```bash
cd /home/sb-ubuntu/Documents/diffra-pipeline/diffbrand-qa-automation
rtk proxy env DIFFBRAND_WORKSPACE=bddZxE1Ds3ca1mxAO4Wx E2E_HEADED=false E2E_ALLOW_MUTATIONS=true .venv/bin/pytest -vv src/modules/campaigns/tests/ --junitxml=artifacts/reports/campaigns-full.xml
```

For headed execution change `E2E_HEADED=false` to `E2E_HEADED=true`. Do not add `-n` to the full suite.

Offer Core read-only subset:

```bash
rtk proxy env DIFFBRAND_WORKSPACE=bddZxE1Ds3ca1mxAO4Wx E2E_HEADED=false .venv/bin/pytest -vv src/modules/campaigns/tests/test_offer_core.py
```

See [coverage.md](coverage.md), [manual-cases.md](manual-cases.md) and the approved [test-plan.md](test-plan.md). Offer Core Edit currently opens an AI questionnaire; manual content edits and generation are excluded. The live Campaign menu supports Archive rather than Delete. No absent action is manufactured for automation.

Known regression: `CAMPAIGNS-SEARCH-001` is a strict XFAIL for a stale page-2 response replacing a narrowed page-1 search result. Ordinary page-1 search and pagination assertions run before the controlled race check. See [confirmed-bugs.md](confirmed-bugs.md).
