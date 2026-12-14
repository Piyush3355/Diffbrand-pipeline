# Brand Core source audit

Reviewed 2026-12-10 against the current user-supplied sources:

- `../Diffbrand test cases.xlsx`, sheet `Brand core` and relevant global cases.
- `../Diffbrand Bugs (1).xlsx` (workspace parent), superseding the previous bug file.

Paths above describe workspace sources; the workbooks are outside the repository.
Jira references below come from the workbook; live Jira status is not verified.
This is a coverage audit, not a claim that all scenarios have passed.

## Bug coverage and disposition

| Source | Module | Current sheet status / Jira | Automation / follow-up |
| --- | --- | --- | --- |
| DEV- BUGS BUG_29, row 27 | Promise raw Markdown bold | Closed; no Jira key supplied | Toolbar bold already covered; raw `**text**` regression added and passed |
| DEV- BUGS BUG_30, row 28 | AI generation while offline | New; no Jira key supplied | Restricted manual case M-BC-01; do not execute generation |
| DEV- BUGS BUG_47, row 46 | Archetype secondary deletion | Open; no Jira key supplied | Pending Archetypes live inspection and dedicated automation |
| DEV- BUGS BUG_48, row 47 | Archetype hydration after generation | Fixing; no Jira key supplied | Restricted manual case M-BC-02 |
| DEV- BUGS BUG_66, row 65 | Identity required markers, blank/whitespace and unchanged saves | Open; DIFFBRAND-870 | Added 12 passing negative cases: empty/spaces/newline+tab in Mission, Vision, Purpose and Promise, with no REST writes. Existing editor tests cover unchanged Save; Core Values covers whitespace title. Required indicators and clearing previously saved content still require focused coverage |
| UI BUGS BUG_07, row 8 | Archetype percentage totals | New; no Jira key supplied | Pending Archetypes live inspection; test totals below/at/above 100 and 0/negative/decimal/out-of-range inputs |
| UI BUGS BUG_35, row 35 | Dropdown layout | Closed; no Jira key supplied | Desktop/mobile regression passed after inspecting and correcting the Select container locator. The earlier locator failure was an automation defect |
| UI BUGS BUG_42, row 43 | Markdown preference | Closed; no Jira key supplied | Reverified against updated workbook: Description and all four Identity statement editors still reproduce the reset. Keep dedicated strict xfails; sheet status disagrees with live behaviour |
| UI BUGS BUG_43, row 44 | Global code-block containment | Fixing; workbook says Jira 878 | Four Identity editor regressions passed at desktop and 375px. Apply to rich-text fields as each later module is inspected |

Do not confuse repeated DEV and UI bug IDs. The workbook's `NO` entries
without a meaningful column heading are not interpreted as invalidation
or a Jira status.

## Corrected expectations

TC_BC_011 explicitly permits three identical Core Values if data remains
intact. The previous BC-IDENTITY-001 duplicate-rejection xfail was invalid.
It has been replaced with a three-row data-integrity regression.
It must not be reported as an app bug without a newer explicit uniqueness rule.
The replacement regression passed with three identical names and descriptions
preserved after save and reload.

TC_BC_016 and legacy TC_247 allow an empty Vision/Purpose state, whereas
new DEV BUG_66 requires empty/whitespace submissions to be blocked.
Use the user's updated validated requirement (DIFFBRAND-870) for Identity.
Description TC_BC_002 is marked NA and BUG_66 names Identity, so do not
apply that requirement to Description without source evidence.

## Remaining functional gaps

Focused audit verification: 21 distinct changed/added cases passed across
the targeted runs, including all 12 blank-input combinations. Initial
newline/tab failures were an invalid literal-string test payload and were
corrected and rerun; they are not app defects. The full revised suite has
not been rerun together.

The preference recheck produced five expected xfails and one unexpected
Promise cleanup error: the Brief mirror retained this run's exact QA text.
That text was restored without changing other Brief fields. Teardown now
unmounts the app before API restoration to prevent delayed synchronization.
The Promise regression rerun completed with its expected xfail and successful
teardown. Cleanup errors remain unexpected failures, never xfail.
A fresh authenticated API/UI check after that rerun confirmed the original
content: no main Identity rows, five historical null-discipline rows, an
empty Promise, empty statement mirrors and the original blank Values row.

| Reference | Required follow-up |
| --- | --- |
| TC_BC_005–006 | Verify selected discipline propagates and Brief/Core synchronizes in both directions; current option persistence alone is insufficient |
| TC_BC_007 | Edit an already saved Core Value title and description, check immediate card and reload |
| TC_BC_009 | Reconcile delete-all behaviour with new required-field issue; do not assert both contradictory outcomes |
| TC_BC_010 / DIFFBRAND-870 | Blank and whitespace titles, required indication, no backend write |
| TC_BC_012 | Added title HTML/XSS test; passed with no injected executable DOM, in addition to existing description payload test |
| TC_BC_013 | Mission bullet list structure and persistence |
| TC_BC_014 | Existing plain-text persistence; assert no forced list structure |
| TC_BC_015 | Vision ordered list structure and persistence |
| TC_BC_017–039 | Archetypes, Tone of Voice and Litmus Test are pending sub-modules |
| TC_BC_040–042 | Talk to Brand requires AI review; do not submit prompts without authorization |
| Global edge/security | Add field-specific long/empty/whitespace and malformed content cases; verify inert HTML and dangerous links where supported. SQL-looking literal text alone is not a backend SQLi assessment |

## Manual cases

### M-BC-01 — DEV BUG_30: queued offline AI requests

- Prerequisites: isolated disposable brand, authorized AI budget, network logging.
- Steps: open an approved generator, set offline, press Regenerate repeatedly,
  restore online, inspect requests and generated submissions.
- Expected: offline actions are blocked or dropped; no burst of queued paid calls.
- Execution: NOT RUN. Current user policy prohibits generation.
- Automation limitation: executing the real reproduction spends AI credits.

### M-BC-02 — DEV BUG_48: newly generated Archetype hydration

- Prerequisites: isolated brand, authorized AI budget, completed input brief.
- Steps: generate Archetypes; immediately inspect overview and edit fields
  before refreshing; compare with persisted results; then refresh and compare.
- Expected: names, percentages, descriptions and traits appear immediately
  and remain identical after reload.
- Execution: NOT RUN. Current user policy prohibits generation.
- Automation limitation: generation is required to reproduce the original trigger.

### M-BC-03 — UI BUG_35 / BUG_43: visual collisions

- Prerequisites: a brand whose content can be restored; desktop and 375px viewport.
- Steps: inspect dropdowns and long formatted code in each supported field;
  inspect clipping, boundaries, local scrolling and edit-button hit targets.
- Expected: dropdown bounds follow the input; long code wraps or scrolls
  internally; action controls remain readable and clickable.
- Execution: NOT RUN as a manual visual review. Automated geometry checks
  supplement this case but do not establish visual quality by themselves.
