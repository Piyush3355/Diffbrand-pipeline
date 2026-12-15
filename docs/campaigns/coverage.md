# Campaigns coverage

Approved scope on 2026-12-14. Current implementation: **19 cases: 16 manual Campaign cases and 3 read-only Offer Core cases**, in dedicated `test_campaigns.py` and `test_offer_core.py` files. **2026-12-15 update: one strict XFAIL, CAMPAIGNS-SEARCH-001, for the independently confirmed page-2 search response race.** The corrected pagination case verifies ordinary pagination and page-1 search before controlling the real response order. Targeted headed and headless results are recorded separately below; the complete suite was not rerun for this maintenance change. The other 18 cases last passed in the 2026-12-14 full run. Every executed mutating teardown verified cleanup.

Historical 2026-12-14 complete run: 19 passed in 372.23 seconds. This did not establish freedom from the intermittent response-order defect discovered on 2026-12-15.

| Plan/source | Implemented protection | Status |
|---|---|---|
| CMP-02 / TC_CMP_011, TC_271/274 | Manual evergreen Draft creation, exact offer ID, defaults, reload/reopen | Implemented; focused pass |
| CMP-03 / TC_CMP_021 | Missing offer, empty and whitespace name; rejection with no write | Implemented; focused pass |
| CMP-04 / DIFFBRAND-891 | Non-evergreen End required in Add and Edit | Implemented; focused pass |
| CMP-05/06 / TC_CMP_016/026/027 | Earlier End rejected, valid dates saved; evergreen clears dates, reverse transition persists | Implemented; focused pass |
| CMP-07 | Country required; disabled children; changing US/Tennessee/Nashville to Canada clears persisted descendants and preserves second UK region | Two cases, focused pass; visible stale labels documented separately |
| CMP-08 / DIFFBRAND-883 | Reported bad payload, symbols, min-1/min/min+1/max-1/max/max+1, saved tokens; UK postal sample in second-region case | Implemented; focused pass |
| CMP-09 / TC_CMP_028 | Presets 10/30/60; slider 0/1/99/100/50; complementary Sales and persistence | Implemented; focused pass |
| CMP-10 / TC_CMP_030/031 | Brand/Sales mix handle boundaries, totals/ranges, independent Reset, reload persistence | Implemented; focused pass |
| CMP-11 | Unicode rename, multi-paragraph goals, both optional fields populated then commagenuinely cleared | Implemented; focused pass |
| CMP-12 | Cancel Add and Escape Edit discard multiple fields; original row unchanged | Implemented; focused pass |
| CMP-13 | Inert HTML/SQL-like text in Name/Goals/Kill Criteria; reload/editor rendering, no script execution, sibling preserved | Implemented; focused pass; no SQLi immunity claim |
| CMP-14 / global UI BUG_43 | Actual rendered code block, desktop/375px containment, mobile edit and focused Name field | Implemented; focused pass; limited accessibility coverage |
| CMP-15 / TC_CMP_012–014/020 | Search and status/Matrix intersection, no-match state | Implemented; focused pass |
| CMP-16 / live action | Archive Cancel/confirm, exact status, sibling integrity and offer/allocations preserved | Implemented; focused pass; Delete absent |
| CMP-18 | Eleven Drafts created through UI, both pages exactly cover IDs/names, exact search and return to first-page records | Updated 2026-12-15: ordinary pagination/page-1 search verified; strict XFAIL for the controlled stale offset-10 response overwriting the exact offset-0 result |
| OC-04 / TC_CMP_003–009 | Existing-name search, injection-like/5,000-character nonmatches, clearing, matching Matrix/Process and disjoint Matrix, mobile horizontal scroll/action access | Three read-only cases; focused pass |

## Restrictions and remaining gaps

Offer Core OC-01/02/03/05/06: no manual editor exposed; Edit opens the existing AI questionnaire with rendered output. No offer mutation/Complete/Regenerate is executed. CMP-01 missing-offer path was inspected when empty, but is not a permanent executable test against the now-populated brand. Publication and generation remain excluded. Segment filter has only All; multi-segment diversity is not claimed.

Same-day dates, phase deselection semantics, backend payload enforcement, Viewer/RLS, existing-offer deletion races, deterministic repeated-submit latency and linked Social Posts icon containment require additional prerequisites. See manual cases for exact steps and cleanup. These are documented gaps, not pytest skips or verified manual results.

## Evidence and corrected test assumptions

Historical full-run artifact: `artifacts/reports/campaigns-full-verified.xml` (2026-12-14). Current targeted artifacts: `campaigns-pagination-headed-2026-12-15.xml` and `campaigns-pagination-headless-2026-12-15.xml`. Scoped report: `artifacts/reports/campaigns/bug_report.html`; see [confirmed-bugs.md](confirmed-bugs.md) for the retained known defect. Superseded test-assumption failures are archived under `artifacts/reports/history/campaigns-test-corrections-2026-12-14/`, after passing reruns for those same cases. Focused results include `offer-core-readonly.xml`, `campaigns-basic.xml`, `campaigns-dates-edit-rerun.xml`, `campaigns-clear.xml`, `campaigns-boundaries.xml`, `campaigns-mix.xml`, `campaigns-integrity-security.xml` and `campaigns-remaining.xml`. Earlier XML can include superseded locator/timing assumptions; they are historical and are not confirmed product bugs.

The form validates each geography region's Country. Required-field rejection does not universally disable submit. Rich-text changes use real keyboard editing and explicit blur to Name; tabbing out of Kill Criteria can open the Status dropdown. Add Campaign waits for the exact `brands?select=campaign_settings` response, whose asynchronous completion resets the form. Calendar selection waits for popover closure. Zero-width mix segments are measured from the always-visible legend. Pagination waits for matching search and offset responses, then for pending requests and exact row names. A skeleton count alone cannot establish that data has rendered. Exact record coverage, search narrowing and return to first-page results are verified.

Independent checks of apparent stale optional text established a correct null PATCH and empty reopened field. Country-change verification established a correct persisted reset while stale visible descendant labels were observed. CAMPAIGNS-SEARCH-001 is now independently confirmed and retained as a strict XFAIL. It is a local issue ID, not a Jira key; no Jira issue was created.

The inspected public frontend bundle confirmed that the Add dialog fetches brand Campaign defaults asynchronously and resets fields on initialization. The helper now waits for that exact response. The temporary downloaded inspection file was removed; no investigation helper is part of the repository.

Final independent read-only comparison: `artifacts/reports/campaigns/final-state-verification.json` confirms zero mismatched tables, zero Campaigns (matching the baseline), one original Offer Core preserved, and restoration successful.

2026-12-15 synchronization correction: search response predicates now match the exact decoded `name=ilike.%<search>%`, brand ID, offset and limit. A shared run prefix could match a different pending search. UI rows are asserted directly against the matching response; the test no longer reads the changing DOM again after that assertion. Despite those corrections, the headed test reproduced a real empty-state overwrite. Independent inspection confirmed two reads (offset 0 containing the Campaign and offset 10 containing no rows). Controlled verification held the real offset-10 response until the correct row was visible, then released it unchanged and observed the row replaced by the empty state. The strict XFAIL is restricted to that precise condition; setup, normal pagination/search, network and cleanup failures remain failures.

Targeted maintenance verification on 2026-12-15: the changed regression produced the expected narrow strict XFAIL in headed mode (58.01s) and headless mode (62.00s), with zero unexpected failures or teardown errors. Both runs completed the normal pagination and page-1 search assertions before the controlled stale-response check and restored their snapshots. No complete-suite rerun is claimed for this change.
