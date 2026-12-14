# Differentiator Matrix automation

Run from the repository directory. Keep other BISCUIT-Auto edits and automation paused until completion. All mutating cases run sequentially, snapshot current state, remove owned fixtures, and verify restored content. No AI generation, Segment activation, publication or competitor monitoring is executed.

## Full suite, headless, one line per case

```bash
cd /home/sb-ubuntu/Documents/diffra-pipeline/diffbrand-qa-automation
rtk proxy env DIFFBRAND_WORKSPACE=bddZxE1Ds3ca1mxAO4Wx E2E_HEADED=false E2E_ALLOW_MUTATIONS=true .venv/bin/pytest -vv src/modules/differentiator_matrix/tests/ --junitxml=artifacts/reports/matrix-full.xml
```

For headed execution, change `E2E_HEADED=false` to `E2E_HEADED=true`. Do not add `-n` to the full suite.

## Read-only subset

```bash
rtk proxy env DIFFBRAND_WORKSPACE=bddZxE1Ds3ca1mxAO4Wx E2E_HEADED=false .venv/bin/pytest -vv src/modules/differentiator_matrix/tests/ -m "not mutating"
```

Sequential execution has been verified; parallel UI action stability is not established. Strict XFAILs identify confirmed current defects; an unexpected failure still fails normally, and a fixed defect causes XPASS(strict) until its marker is reviewed.

Each pytest run refreshes `artifacts/reports/bug_report.html`. The scoped `artifacts/reports/differentiator-matrix/bug_report.html` now retains only MATRIX-DRAFT-001. Current suite: **26 cases, one strict XFAIL** after four other XFAIL cases were removed at user request on 2026-12-14. No live rerun was performed for this cleanup. The historical full run was 25 passed and 5 XFAIL across 30 cases; see coverage for evidence and remaining gaps.

See [coverage.md](coverage.md), [confirmed-bugs.md](confirmed-bugs.md), [manual-cases.md](manual-cases.md) and the approved [test-plan.md](test-plan.md). Manual/pending coverage is not represented as executed.
