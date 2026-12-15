# Campaigns and Offer Core: product understanding and proposed tests

Prepared and updated 2026-12-14. Status: scope approved by the user with edits paused; implementation and sequential verification underway. See coverage.md for executed results.

## Latest inspection: prerequisite resolved and scope corrected

The user supplied **Custom Automation Platform (Flagship - L1) Offer Core for Default**, ID `ccd1c10f-defd-44db-9b47-f671436a6ce6`. It is now visible under Offer Cores and selectable in Add Campaign. Campaign queries require `is_suggestion=false` and `deleted_at IS NULL`, scoped to the authorized brand. Earlier empty-list observations below describe the initial inspection, not the current prerequisite state. Await the offer response before treating a disabled selector as a dependency failure.

The row Actions menu contains View Content, Regenerate, Edit and Delete. **Edit opens the existing Create Offer Core questionnaire at Question 8 of 8.** After loading, it exposes Past Submissions, Back, Regenerate, Complete and a rendered Offer Core panel. DOM inspection found only the AI chat textbox editable; Big Idea and the other offer sections are rendered content, not manual fields. No manual save or content editor was observed. Do not assume the Edit label authorizes an AI interaction, and do not invoke Complete or Back to explore the creation workflow.

Revised executable scope: Campaign manual workflows plus Offer Core read-only search/filter/content relationship checks. OC-01/02/03/05/06 below are deferred because no manual Offer Core editor is available. OC-04 remains eligible with the single existing record; filter diversity is limited, so do not claim a strong multi-record intersection test. CMP-01 is no longer executable against the present populated brand; do not delete the existing offer to manufacture an empty dependency. Campaign creation/edit/delete tests use owned Drafts linked to this existing offer and never modify it.

## Scope and initial live findings

Only BISCUIT-Auto (`bddZxE1Ds3ca1mxAO4Wx`), using the existing Manager automation account. Offer Core creation is AI-driven and excluded; edit existing offers only. Campaigns support manual Add Campaign.

Offer Core holds the offer's story, audience, inclusions and purchase rationale. Its list exposes Name, Offer Focus, Secondary CTA, Process, Segment and Commitment; search and Matrix Item/Process/Segment filters are present. Offer Cores and Offer Core Stubs are distinct tabs. The edit form and its storage contract cannot yet be inspected: the observed `brand_offer_core` GET responses returned zero rows and the page displays “No Offer Core found.” No offer fields or limits are inferred from the list columns.

A Campaign is a governance wrapper around a required Offer Core. The inspected manual form contains required Name and Offer Core, Goals and Kill Criteria rich text, Status, Geography, Evergreen, dates, Business Phase, Brand/Sales allocation and separate Brand/Sales testing mixes. `brand_campaigns` also returned zero rows. After entering a name, Offer Core remains disabled (“No offer cores available”) and Create Campaign remains disabled. This is a missing prerequisite, not a reported defect.

Observed rules:

- Status options are Draft, Published and Archived. Older sheet references to Active must be reconciled; do not invent an Active option. Publication side effects remain unverified and publication is excluded from execution.
- Country is selected before State, City or ZIP codes can be entered. Geographic values belong to individual region blocks.
- Non-evergreen End Date is visibly marked required. Evergreen disables Start and End Date. Persisted clearing and reverse transitions still need verification.
- Startup, Growth and Mature display presets of 10/90, 30/70 and 60/40 Brand/Sales respectively. Selecting Growth changes the observed slider value to 30. Slider range is 0–100.
- Brand and Sales testing mixes each display Now/Next/New, default 70/20/10, and each must total 100%. Each has its own Reset.
- Read endpoints observed: `brand_offer_core`, `brand_campaigns`, `differentiator_matrices`, `differentiator_items`, `brand_personas`, brand membership and questionnaire metadata. No write schema has been inferred from these reads.

## Source reconciliation

Sources: `/home/sb-ubuntu/Documents/diffra-pipeline/Diffbrand test cases.xlsx` (Campaigns rows 2–36; legacy test cases rows 272–281; Edge casesBlocker rows 4 and 10) and `/home/sb-ubuntu/Documents/diffra-pipeline/Diffbrand Bugs (1).xlsx` (latest supplied file, modified 2026-12-10).

| Source | Treatment |
|---|---|
| UI BUGS row 9, BUG_08, DIFFBRAND-883 | Postal format regression, including the exact reported payload. Prior manual fix is not a new automated verification. |
| UI BUGS row 33, BUG_33, DIFFBRAND-891 | Non-evergreen End Date required in both Add and Edit. Supersedes older conditional optional-date cases TC_CMP_017 / TC_273. |
| DEV- BUGS row 19, BUG_21 | Linked Assets Social Posts button containment only if the inspected campaign detail actually exposes that button. No asset generation. |
| DEV- BUGS row 33, BUG_35 | Offer Core creation Complete network failures: outside existing-offer edit scope; restricted manual case. |
| UI BUGS row 44, BUG_43, Jira reference supplied as 878 | One representative long code-block containment check in Campaign Goals; verify exact key before claiming a Jira link. |
| TC_CMP_024 / 025 / 035 | Do not automate arbitrary 100 random ZIP strings, 50 regions or 10,000 words as mandatory product rules. Use valid regional samples and bounded realistic content. |
| TC_CMP_029 | Custom slider must preserve chosen values; automatic phase deselection is unresolved because phase cards show ranges. Do not assert deselection until rule is clarified. |
| TC_CMP_034 | No silent save on dismissal is required; confirmation-versus-discard UX needs direct inspection before asserting a prompt. |
| TC_280 | Duplicate action has not been observed; do not fabricate coverage. |

## Shared execution contract

All cases below use the authorized brand and inspected controls. Mutation cases run sequentially, snapshot current state immediately before writes and restore in `finally`, deleting only their own Campaign fixtures. Existing offers are restored exactly; no existing offer deletion. Preserve unrelated changes and stop on concurrent edits. Before execution inspect write payloads and downstream effects; reject AI/generation and publication calls. Wait for stable data responses rather than skeleton rows. Record unexpected browser/network errors.

Preconditions: **F** = form available, no saved data needed; **O** = at least one existing accessible Offer Core and inspected edit/save contract; **C** = owned Draft Campaign created through the manual UI; **D** = diverse existing offer relationships for meaningful filters. For mutating cases cleanup follows the shared contract; for F/read-only cases close unsaved dialogs/reset filters and verify no writes. Every case remains planned, not passed.

## Focused Campaign cases

| ID / priority / category | Source or risk | Preconditions and exact steps/data | Expected result | Eligibility / cleanup |
|---|---|---|---|---|
| CMP-01 P1 dependency | TC_CMP_015/021 | F: open Add with no offers, enter `QA-CMP-<run>`, inspect Offer Core and submit state. | Clear missing dependency, no submission or write. Do not treat this as successful Campaign creation coverage. | Automate when this state exists; close form. |
| CMP-02 P1 positive/persistence | TC_CMP_011, TC_271/274 | O: create a uniquely named Draft linked to the existing offer, enable Evergreen, save, reload and reopen. | Exactly one Campaign, correct offer ID, same values in list/editor/persisted response. | Automate after prerequisite; remove owned row. |
| CMP-03 P1 required/negative | TC_CMP_021 | O: independently omit Name and Offer Core; use empty Name and three spaces; complete remaining required inputs. | Each invalid state blocks write with meaningful validation. A valid one-character name is an exploratory boundary, not a presumed documented rule. | Automate; no invalid writes; restore/delete any unexpected row. |
| CMP-04 P1 date regression | DIFFBRAND-891 | O/C: Add and Edit with Evergreen off; set Start to execution date +7 days, clear End. | Save blocked and no persisted null End for non-evergreen. | Automate; restore/delete owned Campaign. |
| CMP-05 P1 date boundaries | TC_CMP_016/027, TC_272 | O/C: Start D+7; End D+6, D+7, D+8. Inspect same-day rule before finalizing its assertion. | Earlier End rejected; later End persists. Equal-date expected outcome is pending product rule. | Automate known boundaries; same-day pending. |
| CMP-06 P1 state transition | TC_CMP_026/033 | C: save valid dated Draft, enable Evergreen, reload; disable Evergreen again and supply valid dates. | Evergreen dates cleared/disabled and no stale dates retained; reverse transition validates End and persists new dates. | Automate after payload inspection; restore/delete. |
| CMP-07 P1 geography dependency | TC_CMP_023; stale location risk | F/O: no Country; then United States/state/city, add a second region; change first Country to United Kingdom. | Initial children disabled; incompatible locations cleared; second region unchanged. Persistence requires O. | Automate observed supported options; restore/delete. |
| CMP-08 P1 postal regression/security | DIFFBRAND-883 | F/O: US `37203`, UK `SW1A 1AA`; reported invalid `000000000000000000002#@$$#^^`; whitespace and repeated valid token. Inspect deployed country rules before exact length BVA. | Supported valid samples persist; reported invalid payload rejected. Duplicate handling must avoid data corruption; do not invent uniqueness policy. | Automate; restore/delete. |
| CMP-09 P1 numeric/state | TC_CMP_028/029 | F/O: click three presets; use slider 0,1,99,100 and custom 50. Save/reload representative custom value. | Presets correct; Brand+Sales=100; values remain within 0–100 and persisted custom choice is unchanged. Phase mapping pending clarified policy. | Automate; restore/delete. |
| CMP-10 P1 numeric isolation | TC_CMP_030/031 | F/O: move each testing-mix handle to both extremes and one interior position; Reset Brand then Sales separately. | Each mix totals 100, each part 0–100; resetting one leaves the other unchanged; saved values survive reload. | Automate after handle inspection; restore/delete. |
| CMP-11 P1 edit/clear | TC_279; stale optional values | C: rename using `QA-CMP-<run> Café`; populate Goals and Kill Criteria; save/reload; clear both; save/reload. | Same ID, correct linked offer and allocations preserved, optional content genuinely clears. | Automate; restore/delete. |
| CMP-12 P1 cancellation | TC_CMP_034 | F/C: edit multiple sections; Cancel and Escape; reopen. Inspect overlay behavior separately. | No write; saved data remains unchanged; unsaved Add creates no row. | Automate observed dismissal contract; restore/delete. |
| CMP-13 P1 security/content | TC_CMP_022; stored rendering risk | C: use inert probe `<img src=x onerror=alert(1)>` and `' OR 1=1 --` in Name/Goals/Kill Criteria, plus Markdown list and Unicode. Save/reload/render/reopen. | Rejection or safe literal/sanitized rendering; no script execution, broken row or unrelated data change. Does not prove SQLi immunity. | Automate with dialog and DOM checks; restore/delete. |
| CMP-14 P2 containment/accessibility | BUG_43; TC_CMP_019 | C: Goals code block with 160 consecutive X characters; inspect at desktop and 375px; keyboard reach Save/Cancel and field labels. | Code block contained or internally scrollable, actions remain usable; record real accessibility defects only. | Automate representative scenario; restore/delete. |
| CMP-15 P1 filtering | TC_CMP_012–014/020 | C: create distinguishable owned names; search exact/partial/nonmatch then combine available status and Matrix Item. Compute expected IDs from actual relationships. | Correct intersection; clearing restores rows; no unrelated matches. Do not publish merely to add filter diversity. | Automate once relationships available; remove owned rows. |
| CMP-16 P1 delete isolation | TC_275 | C: open Delete, Cancel; then delete the owned Draft and reload. | Cancel preserves row; confirmed deletion removes only owned Campaign and its known owned dependencies. | Automate after delete confirmation inspection; cleanup verification. |
| CMP-17 P2 repeated submission | TC_CRIT_009 adapted to safe scope | O: observe pending save, repeat activation only while supported; count persisted rows after reload. | No duplicate Campaign or lost values. Do not race deletion of pre-existing content. | Automate if safely reproducible; delete all owned rows. |
| CMP-18 P2 pagination | Observed list page size 10 | O: create 11 minimal owned Drafts only after ordinary creation is stable; visit both pages, search then clear. | Every owned ID accessible once, accurate counts, filter resets valid page. | Deferred batch, sequential cleanup; no prerequisite seeding via invented API. |

## Existing Offer Core cases, pending inspection

These are workflow intentions, not finalized field-level tests. Inspect the actual existing editor first, then add exact labels, values, constraints and expected payloads before implementation.

| ID / priority / category | Source/risk | Preconditions and steps | Expected result | Cleanup / eligibility |
|---|---|---|---|---|
| OC-01 P1 edit/persistence | User-authorized existing-offer editing | O: snapshot one existing offer; change one inspected editable text field to `QA-OC-<run> Café`; save/reload/reopen. | Same offer ID, exact intended edit; unedited content and relationships preserved. | Restore original; blocked until existing offer available. |
| OC-02 P1 validation/clear | Required versus optional validity | O: establish required indicators and documented limits; independently clear required/optional populated fields and use whitespace. | Required values rejected; genuinely optional clear persists; no fabricated min/max assertions. | Restore original; exact fields pending inspection. |
| OC-03 P1 cancellation | Multi-section loss risk | O: change two inspected sections; Cancel/Escape; reopen. | No save or stale draft carried into original offer. | No persisted changes; existing editor prerequisite. |
| OC-04 P1 search/filter | TC_CMP_003–008 | O/D: matching/nonmatching text, 5,000-character search, inert injection-like text; combine Matrix/Process/Segment using observed relationships. | Correct filtered IDs, no execution/crash; clear restores all rows. Empty data cannot establish filtering correctness. | Read-only; relationship diversity required. |
| OC-05 P1 security | Stored content rendering | O: bounded inert HTML/SQL-like probe in an inspected editable field; save/reload/render. | Safe rendering or clear validation; other offer content preserved. | Restore exact original; no immunity claim. |
| OC-06 P1 cross-module integrity | TC_274; relationship preservation | O/C: link owned Draft to existing offer; edit a safe display field on offer; reload both. | Relationship ID remains intact; displayed reference follows documented behavior. No assertion that campaign settings are automatically overwritten. | Remove owned Campaign and restore offer. |

## Restricted/manual and unresolved work

- Offer Core AI creation/Complete flow (DEV BUG_35), generation, questionnaire flows and publication: excluded under standing cost/side-effect restrictions.
- Deleting an existing Offer Core used by Campaigns (TC_CMP_018 / TC_CRIT_003): not authorized in edit-only scope. Requires disposable independently provisioned offer and dependency contract.
- Backend payload bypass (TC_CMP_032/033): defer until real schema, status side effects and exact restoration are established. UI boundaries alone do not prove backend enforcement.
- Viewer/other-brand authorization requires separate authorized account/fixture; current Manager testing cannot establish RLS correctness.
- Linked Assets BUG_21: inspect Campaign detail before deciding whether a meaningful fixture is available; no social asset generation.
- Same-day dates, custom phase mapping, duplicate action, dirty-overlay confirmation and country-specific postal limits remain unresolved. No XFAIL is added merely from workbook status.

## Approval and implementation adaptations

The user approved the revised scope and confirmed paused edits. Campaign manual workflows and Offer Core read-only tests are implemented; consult coverage.md for current evidence. The live Campaign menu exposes Archive rather than Delete, so CMP-16 tests Archive Cancel/confirmation and preservation. CMP-14 checks the actual Campaign detail code block. CMP-17 remains documented pending deterministic race prerequisites. Pending business rules remain pending; no unsupported assertion substitutes for them.
