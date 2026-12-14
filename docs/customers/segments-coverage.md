# Segments: focused implementation and coverage

The user approved the plan with the explicit requirement to remove irrelevant
and speculative cases. The executable suite is intentionally smaller than the
64-row exploratory inventory. This file describes actual scope, not a claim
that every planned case was automated.

Implementation: `src/modules/customers/tests/test_segments.py`, with
`SegmentsPage` in `src/modules/customers/pages/segments_page.py` and local
fixtures in `src/modules/customers/tests/conftest.py`.

## Relevant automated scenarios

| Test scenario | Plan mapping | Purpose / source |
|---|---|---|
| Minimal Candidate create and reload | SEG-002 | Name-only persistence, blank optional Priority/Offer Stub, no invented required analysis. |
| Empty/whitespace name (2 cases) | SEG-005 | Block navigation without a meaningful required name. |
| Priority 1 and 10 (2 cases) | SEG-014 | Real stated endpoints, UI and persistence. |
| Priority 0, 11 and −1 (3 cases) | SEG-015 | Observed clamping on blur to 1/10, followed by saved-value verification. No invented error message or decimal policy. |
| Wizard Back/Escape discard | SEG-011/012 | Draft retention while navigating and no unintended persistence on discard. |
| Full lens/Context/Assumptions roundtrip and isolated Summary edit | SEG-003/004/007/019/020/021/022 | Unicode name/summary, paragraphs, independent Value/Context pairs, all six analysis fields, Pursuit score, assumptions and Priority. Hidden data must survive a Summary-only edit. |
| Remove middle assumption, replace it, then remove all | SEG-024 | Nested Value/Context pairs must not shift, inherit a removed row or reappear. |
| Clear actual populated Summary, Priority and JTBD (3 cases) | SEG-010 | Real optional-field behavior. Two independently confirmed defects have narrow parameter-level strict xfails; JTBD clearing passes normally. |
| Add/remove/share persona memberships | SEG-029/030/031 | Exact join sets, including the same persona in two segments and removal of the last member. Unrelated group membership and persona records stay intact. The test checks exact sets; it does not separately claim duplicate-reselection coverage. |
| Delete confirmation, Cancel, and confirmed deletion | SEG-040/041; TC_SEG_04 (`Settings!A22:F22`) | Wait for reference checks; first click cannot delete; Cancel preserves membership; explicit Continue soft-deletes only the segment and removes joins without deleting personas. |
| Activation Cancel and safe status transitions | SEG-035/036, narrowed | Active selection opens a paid AI confirmation. Test Cancel only, then Candidate→Inactive through the wizard and Inactive→Candidate inline, waiting for the actual PATCH. |
| Offer stub relation and filtered result intersection | SEG-032/044 | Two stub fixtures, an unassigned segment, correct filter results, relation change, and the actual filtered-empty state. |
| Eleven records and edit the oldest (eleventh) record | SEG-034/043 | All records remain reachable beyond ten; edits target the intended ID and leave every other row unchanged. Current list is not paginated; no pagination UI is invented. |
| Long Summary and repeated See more/less | SEG-027; TC_SEG_05 (`Settings!A23:F23`) | Ten rapid real button clicks, then complete text/content verification. Functional rapid-toggle regression; no brittle two-second CI performance assertion. |
| Stored plain-field XSS/SQL-like text | SEG-055/057 | Inert rendering, saved content, exact row-ID set and reload/editor checks. No claim of complete SQL-injection immunity. |
| Rich HTML paste | SEG-056 | Real editor paste event, safe bold retained, scripts/event handlers/unsafe link protocol absent before and after persistence. This does not establish server-side sanitization. |
| Saved code block and mobile wizard | SEG-026/063; UI BUGS BUG_43 | Saved/reopened JTBD code tested at desktop and 375px, with local containment and reachable Context/Assumption/final-step controls. This covers a representative rich-editor surface, not every field in every module. |
| Pursuit score selector and both endpoints | SEG-017/018 | Options exactly 1–5; scores 1 and 5 roundtrip. Does not force invalid typing into a noneditable selector. |
| Read-only Segments/Suggestions tabs | SEG-001/045 | Viewing tabs cannot write group/membership data or invoke Edge Functions; current empty Suggestions state is verified. |

## Isolation and guards

- Only BISCUIT-Auto and the configured Manager account are permitted.
- All 22 mutating cases take a snapshot before any fixture/test write and
  restore in `finally`, including expected failures. They reject xdist.
- Snapshots include groups, memberships, personas, offer stubs, existing
  Matrix rows/items and Brand Brief mirror content. Original content is
  compared after restoration; server-managed `updated_at` is excluded.
- Records are removed by owned IDs with a unique per-test prefix as recovery
  identification. Original IDs cannot be deleted. Joins are removed before
  their parents. The app is unmounted before restoring shared state to prevent
  delayed UI synchronization from overwriting restored values.
- Dependency rows are small synthetic fixtures inserted directly through
  inspected CRUD contracts. Persona fixtures carry the flag required by the
  selector's query; no model is called. Stub fixtures link to an existing
  brand Matrix item without modifying it. Both kinds are deleted afterward.
- Browser console/page errors and the existing network guard remain active.
  Unexpected Edge Function calls are aborted and fail the suite; the inspected
  manual workflow needs REST only. No assertion failure is treated as a product
  bug without isolating and independently reproducing it.
- Read/draft-only cases additionally block REST writes while allowing the two
  observed read-only RPCs. This keeps invalid-name Enter handling safe to run
  alongside other nonmutating tests, even if a submission regression appears.

## Confirmed bugs

See [segments-confirmed-bugs.md](segments-confirmed-bugs.md):

- **SEGMENTS-CLEAR-001**: clearing Summary omits `description` from PATCH and
  silently retains the prior text.
- **SEGMENTS-CLEAR-002**: clearing optional Priority omits it from PATCH and
  silently retains the prior number.

These are local unfiled references, not invented Jira keys. No current workbook
Segments issue covers these exact defects. The strict xfails accept only the
specific old value returning in both persisted data and the reopened field.

## Deliberately omitted or deferred

| Scope | Decision and reason |
|---|---|
| Confirm Active / Active rollups / Active in-use campaign setup | Restricted manual: activation explicitly starts AI Matrix generation. No confirmation or Active wizard save was executed. |
| TC_SEG_03 in-use deactivation warning | Pending manual M-001 in the original plan. No existing Active/campaign fixture is available in this brand; setting it up invokes restricted activation. Do not claim this sheet case passed. |
| TC_SEG_01/02 generator count and DEV BUG_18 generator polling | Restricted manual M-004. Generator settings are not manual segment Priority; no model invocation or artificial polling-count test is added to this suite. |
| DEV BUG_22 Personas filter status policy | Pending manual M-002. Another module's filter and an explicitly ambiguous source description do not establish a Segments requirement. |
| Duplicate-name rejection, priority uniqueness/decimals, arbitrary name max length | Omitted hard assertions: no agreed policies. Long Summary and real numeric endpoints cover applicable risk without invented restrictions. |
| Markdown checkbox preference persistence | Omitted: the sheet issue is scoped to Brief/Core Identity, and no Segments preference policy is confirmed. Rich-text content persistence is covered. |
| 21-item duplicate list boundary | Omitted: the current list loads all rows; the eleventh-item boundary exposes the stated >10 risk without a redundant second fixture batch. |
| Multi-tenant and Viewer token/role tests | Deferred M-003/M-005: no approved second brand or additional role credentials. Current authorization is one brand/Manager only. |
| Synthetic suggestion acceptance/dismissal | Deferred: no existing suggestion and no approved manual acceptance contract. Viewing the empty tab is covered; generation is prohibited. |
| Two-tab merge policies, replay/lost-acknowledgement guarantees and forced multi-request failures | Deferred: behavior/transaction policies are not established. Do not turn guessed product guarantees into failing tests. |
| Every formatting toolbar button, every Unicode representation, repeated UI-only tests | Omitted repetition: one meaningful rich-paste roundtrip, Unicode workflow, saved code block and mobile interaction exercise distinct risks. |
| UI BUGS BUG_35 populated dropdown geometry | Relevant manual visual follow-up below: selection functionality is covered; functional selection does not prove correct borders or absence of excessive trailing whitespace. No approved visual tolerance is available. |
| Timed ten-click/two-second visual animation review; real screen reader | Manual: functional toggle and keyboard focus checks do not prove animation quality or real assistive-technology announcements. |

### Restricted Active activation procedure

Prerequisites: separate explicit authorization for AI costs, an owned Candidate
segment, snapshots of affected Matrix/rollup records and sufficient cleanup
permissions. Open its inline status selector, select Active, read the Activate
Segment dialog and—only with that separate authorization—confirm. Verify status,
generated suggestion ownership, Matrix/Default behavior and completion requests.
Restore all touched/created records, not only the segment. This procedure is
documented and **has not been executed**. Under current rules choose Cancel.

### Manual shared dropdown appearance regression (UI BUGS BUG_35)

Prerequisites: Manager on BISCUIT-Auto, an owned segment, one owned persona and
one owned offer stub, with snapshots and recorded fixture IDs. At 1440px and
375px, open the segment editor's Member Personas and Offer Core Stub menus,
then the list's Offer Core Stub filter. Inspect the actual option panel, its
right/bottom boundary, input alignment, trailing whitespace, clipping and
scrolling. Expected: bounded, visually coherent menus with every option
reachable and no excessive blank region or missing boundary. Compare with an
approved design baseline when available. Discard edits and apply fixture
cleanup/restoration. This visual review is **not executed**; the automated
selection tests cover function, not this appearance judgment.

## Run

From the repository, headless and sequential, with verbose per-test results:

```bash
cd /home/sb-ubuntu/Documents/diffra-pipeline/diffbrand-qa-automation
rtk proxy env E2E_HEADED=false E2E_SLOW_MO_MS=0 E2E_ALLOW_MUTATIONS=true .venv/bin/pytest -v src/modules/customers/tests/test_segments.py
```

The suite collects 25 cases (22 mutating, 3 read/draft-only). Do not use `-n`
for the full file.

## Verification results — 2026-12-10

- Full current file, headless/sequential: **23 passed, 2 strict xfails** in
  624.51 seconds. No unexpected failures or errors; no explicit skipped tests.
- After hardening the read-only REST guard, reran its same three cases with
  `-n 4 -m "not mutating"`: **3 passed** in 15.06 seconds. These are rechecks of
  existing cases, not three additional coverage cases.
- An independent browser/API check compared every captured collection and
  original content with a pre-suite baseline: **all restored; zero owned test
  rows remain**.
- No generation/activation was confirmed, and no unexpected Edge Function call
  passed the suite guard.
- Test collection/declared markers and `git diff --check` passed.

Evidence in the repository's local ignored artifacts directory:

- `artifacts/reports/segments-suite.xml`: complete 25-case run.
- `artifacts/reports/segments-readonly.xml`: three guarded read-only rechecks.
- `artifacts/reports/segments/bug_report.html`: the two current confirmed
  defects with annotated screenshots. Resolved automation locator/timing
  failures were archived from this module's active report entries after the
  full suite passed; unrelated modules' entries were preserved.

The two xfails remain open product defects. Active generation, unresolved
policies and the manual gaps above are not claimed as executed coverage.
