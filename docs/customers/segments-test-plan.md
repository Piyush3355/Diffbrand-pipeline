# Customers → Segments: test plan for review

Date: 2026-12-10. Status: **Approved with the user's scope correction: implement
only relevant, defensible Segments coverage.** The 64-row matrix below is the
original planning inventory, not an instruction to automate every row. Current
implementation and exclusions are tracked in
[segments-coverage.md](segments-coverage.md).

Implementation inspection found that **confirming Active starts AI Matrix
generation**. Only activation cancellation and Candidate/Inactive changes are
included. Active transitions, downstream Active rollup checks and in-use Active
campaign scenarios remain restricted manual work. Do not confirm activation or
save an Active transition under this approval.

Target: [BISCUIT-Auto Segments](https://brand-core-alchemy-38047.lovable.app/bddZxE1Ds3ca1mxAO4Wx/segments).
Account: `piyush+automation@sattvabit.com`, Manager. Test only this brand.

## Scope and evidence

Scope covers manual segment planning/editing, the list, membership and offer
relationships, three characterization lenses, their Context analysis,
status/priority, deletion and passive Suggestions display. AI generation is
restricted. Personas and Offer Core are fixture dependencies, not an expansion
into their full module suites.

Read-only live inspection on this date established:

- BISCUIT-Auto has no saved segments, member personas, offer-core stubs or
  suggestions. Read responses returned empty collections. Existing Matrix data
  is present and must be preserved.
- `Add` opens **Plan a Segment**. Step 1 contains Segment Name, Summary,
  Offer Core Stub and Member Personas. The name has a required indicator and
  empty-name Next is disabled. No HTML maximum length is declared for name or
  summary; this does not establish unlimited server storage.
- Step 2 contains Jobs to Be Done, Traditional Variables and Innovation details.
  The latter offers Value/Context controls. Rich editors provide Markdown
  Format, headings, lists, links, quotes, code blocks, undo and redo.
- The step-level **Context** button opens additional analysis in the same
  wizard: Validity; Offer fit; Organizational capacity; Segment characteristics;
  Competitive and strategic context; Pursuit score (UI describes 1–5); Pursuit
  rationale; and repeatable Assumptions. Analysis fields have Value/Context
  controls. Assumption rows have Add assumption and Remove controls.
- Step 3 says new records always start as **Candidate** and can be activated
  later. Priority is labeled **1–10**. Its live input is a textbox, so neither a
  screenshot's spinner nor native browser numeric validation can be assumed.
- List controls include Segments/Suggestions and Offer Core Stub filtering.
  Suggestions currently has a read-only empty state. No generation was invoked.

The supplied screenshots depict the other BISCUIT brand. They show an Edit
Segment flow, inline status/deletion, See more and Active/Inactive concepts.
Those populated-record controls still need inspection on a temporary
BISCUIT-Auto segment **after plan approval**. Their presence in another brand
does not prove this account has identical behavior.

Initial planning inspection opened the wizard, entered an unsaved name, navigated its steps,
opened Context, added an unsaved assumption row, and discarded the draft.
Persisting REST writes and generation requests were blocked during inspection;
the known read-only feature-flag and credit-summary RPCs were allowed. An early
404 caused by blocking the feature-flag read disappeared when normal flag
lookup was restored; it is **not** a product bug.

### Observed request contract

Supabase REST base: `https://ogjlaajbjgszkvhmxbtp.supabase.co/rest/v1/`.

| Read resource | Observed purpose / scope |
|---|---|
| `brand_groups` | Saved segments: brand ID filter, `deleted_at=is.null`, `is_suggestion=eq.false`, newest first. |
| `brand_groups` with `is_suggestion=eq.true` | Suggestions; includes analysis fields, offer stub and nested persona membership; sorted by pursuit score then creation time. |
| `brand_group_members` | Persona memberships joined to brand-scoped live groups. |
| `brand_personas` | Selectable live, nonsuggestion personas for this brand. |
| `offer_core_stub` | Live stubs for this brand. |
| `differentiator_matrices`, `differentiator_items` | Existing Matrix and segment-specific values used by downstream integration; preserve originals. |

Brand UUID observed: `a8609737-d0d3-4f18-8e27-d0f837228ab2`.
Write payloads, membership transactions, soft-delete behavior and downstream
rollup writes have **not** been observed. Capture them during the first approved
manual save before implementing their POM assertions or teardown. Never guess
schema keys from field labels, and never log authorization headers.

## Source mapping and validity decisions

Workbooks read from the parent workspace: `Diffbrand test cases.xlsx` and
`Diffbrand Bugs (1).xlsx`. The bug workbook is the latest supplied version.
Jira references below are workbook evidence only; live Jira was unavailable.

| Source | Case/issue | Treatment |
|---|---|---|
| Test cases, `Settings!A21:F21` | TC_SEG_03: deactivating an in-use segment should warn | SEG-038 / M-001. Requires an isolated campaign link and confirmation of dependency policy. Do not silently replace the expected warning with successful deactivation. |
| Test cases, `Settings!A22:F22` | TC_SEG_04: delete requires confirmation | SEG-040, planned direct regression. |
| Test cases, `Settings!A23:F23` | TC_SEG_05: See more/less rapidly toggled ten times in two seconds | SEG-027, planned direct regression with long text. |
| Test cases, `Settings!A9:F10` | TC_SEG_01/02: generator count limits | M-004, restricted manual; belongs to generation controls, not manual Priority. The sheet's example max of 20 is not a confirmed limit. |
| Bugs, `DEV- BUGS!A16:I16` | BUG_18, Settings Segment Planning infinite suggestions polling, Closed, no Jira key supplied | M-004 exact regression is restricted. SEG-054 adds an analogous passive-request stability check on this page; it is not claimed as execution of the original issue. |
| Bugs, `DEV- BUGS!A20:I20` | BUG_22, Personas segment filter showing Inactive; Closed but description explicitly questions whether this is a bug | M-002 / SEG-035 integration follow-up. Product decision needed before asserting active-only Personas filter behavior. |
| Bugs, `UI BUGS!A35:J35` | BUG_35 shared dropdown bounds, Closed, no Jira key supplied | SEG-063, relevant shared component regression. Do not confuse with DEV BUG_35, an Offer Core completion issue. |
| Bugs, `UI BUGS!A44:J44` | BUG_43 shared rich-text code overflow, Fixing; workbook says “jira - 878” | SEG-026. Preserve workbook reference; full Jira key is not explicitly supplied in that row. |
| Bugs, `UI BUGS!A43:J43` | BUG_42 Markdown preference, scoped to Brand Brief/Core Identity | SEG-025 is exploratory reuse of a shared editor risk, not an existing confirmed Segments bug. |
| Test cases, `Componants!A12:E12` | TC_COMP_011 cross-tenant RLS example | M-003 security analogy only; that source tests objections, not Segments, and current authorization allows only BISCUIT-Auto. |

Other Matrix, Content and Campaigns filter cases remain owned by their modules.
We will verify the narrow relationship effects described here without claiming
those modules' full test cases have run. No case is pre-marked xfail on the
basis of a sheet status or a related module's defect.

## Case notation, data and cleanup

All case IDs below are for **Customers / Segments**. P0 = security/data loss;
P1 = core workflow/validation; P2 = presentation/secondary resilience.

Eligibility: **A** = automation candidate after approval and required live
inspection; **D** = candidate needing data/contracts or another feature fixture;
**R** = proposed case needing an expected-rule decision; **M** = manual/deferred.
All cases are **planned, not executed**. Parameterized rows represent case
families; 64 rows are not a promised pytest test count.

Sources: **UI** = live evidence above; **SCR** = supplied screenshots, pending
same-brand confirmation; **EXP** = proposed product-risk scenario, not an
existing confirmed bug. Specific workbook IDs override these abbreviations.

Prerequisites and cleanup are explicit reusable procedures:

- **B / C0:** authenticated Manager on this brand. Snapshot relevant content
  before any write; for a read/draft-only case close/discard and verify no
  group/membership writes or collection changes. Login/auth traffic is separate.
- **S / C1:** create one isolated manual Candidate segment `QA-SEG-<run>-A` after
  snapshot; operate on its recorded ID. In `finally`, remove test-owned rows,
  restore original group fields/memberships, and compare persisted content.
- **P / C2:** S plus manually prepared personas P1/P2 (names `QA-Persona-<run>-1/2`),
  all within BISCUIT-Auto. No persona generation. Remove test joins/groups before
  fixture personas; verify original personas and group relationships unchanged.
- **O / C3:** S plus offer stubs O1/O2 (`QA-Offer-<run>-1/2`) and optionally an
  unassigned segment. Inspect manual fixture contract first. Remove only owned
  links/fixtures; restore and verify original content.
- **X / C4:** S/P/O as needed plus snapshots of affected Matrix/Default/innovation
  values and any approved dependency fixture. After unmounting the app and
  settling traffic, restore all touched content and verify it. Do not regenerate.
- **F / C5:** S or P plus a single browser-scoped intercepted request/delayed
  response. Always remove routes, reconcile actual committed row IDs, then apply
  C1/C2/C4. Avoid whole-network outages, broad retries and intentional backend load.

Every mutating implementation will use a `finally` fixture and run sequentially
with `E2E_ALLOW_MUTATIONS=true`. Snapshot shared-brand state before fixture
creation, not after. Delete by recorded owned IDs, never by broad name matching.
Restoration must preserve rich text, Value/Context pairs, membership and existing
Matrix data; UI plaintext snapshots alone are insufficient for nested analysis.

### Baseline payloads

- Full record name `QA-SEG-<run>-A`; summary `Operations leaders\nNeed predictable demand`.
- JTBD `Win predictable leads`; Traditional Variables `B2B, 10–50 staff, India`;
  Innovation Value `Sustaining: familiar workflow with better reliability` and
  Context `Explain the reliability proof before purchase`.
- Context values: Validity `Shared need; reachable audience`; Offer fit `Existing
  offer solves the need`; Organizational capacity `Two delivery teams`; Segment
  characteristics `Weekly buying cycle`; Competitive and strategic context
  `Crowded category, measurable service difference`; Pursuit rationale `Serve
  existing demand first`. Each Context counterpart gets `Context: <field name>`.
- Assumptions A1 `Buyer has budget` / Context `Validate with five interviews`;
  A2 `Buyer controls procurement` / Context `Confirm decision authority`;
  A3 `Delivery capacity is available` / Context `Check next-quarter staffing`.
- Full-record pursuit score 3 and priority 2; expected initial status Candidate.
- Harmless XSS sentinel: `<img src=x onerror="window.__segmentXss=1">`;
  script text `<script>window.__segmentXss=1</script>`; SQL-like text
  `QA ' OR '1'='1 --`. Do not send destructive SQL or execute external callbacks.

## Proposed automated case matrix

### Workflow, required fields and boundaries

| ID | Category / priority | Prerequisite → cleanup | Data and exact action sequence | Expected result | Source / eligibility |
|---|---|---|---|---|---|
| SEG-001 | Read / P1 | B → C0 | Open Segments; switch Suggestions; return; reload. | Correct empty state for each tab; no false records, crash, data writes or generation. Once fixtures exist, compare UI IDs with the matching API collection instead of expecting emptiness. | UI / A |
| SEG-002 | Positive / P1 | B → C1 | Add; enter unique name only; Next twice; leave Priority blank; Save Segment; reload and reopen by ID. | One Candidate record; name retained; optional values do not gain stale draft content. Blank priority's exact null representation is captured before asserting it. | UI / A |
| SEG-003 | Positive + persistence / P1 | P+O → C4 | Populate the full baseline record, all Value/Context fields, A1/A2, P1/P2 and O1; Save once; hard reload; reopen every section. | Each value and membership persists in the correct field; no preexisting record changes; Candidate default remains. | UI, EXP mapping risk / D |
| SEG-004 | Edit integrity / P1 | S full record → C1 | Open existing record and compare all fields; change only Summary to `Updated summary`; save/reload. | Editor hydrates saved values and only Summary changes, including no loss of hidden Context data. | SCR, EXP stale-hydration risk / A |
| SEG-005 | Negative required / P1 | B → C0 | Independently use name `""`, three spaces, tab/newline whitespace pasted into the name field; try Next/Enter. | Blank/whitespace name cannot produce a saved record; clear required feedback; no false success. Rejection may be disabled navigation or validation. | UI required indicator / A |
| SEG-006 | Validation bypass / P1 | B → C0 | With blank name click step 2 and step 3 indicators; try keyboard Enter on the final step if reachable. | Stepper cannot bypass final required-name validation or create a blank segment. | UI + EXP / A |
| SEG-007 | Text boundary / P1 | B → C1 | Separate records with one character `A`, two `AB`, and `Café 日本 🎯 — O’Neil`; save/reload. | Meaningful short and Unicode names roundtrip without corruption. No invented minimum of 2/3 characters. | UI no stated minimum + EXP / A |
| SEG-008 | Duplicate/normalization / P2 | S → C1 | Try same name, case variant, and leading/trailing-space variant in a second segment; edit the accepted record by ID. | If accepted, distinct IDs and content remain correct; if rejected, explicit validation and no extra row. Uniqueness, case-folding and trimming are not asserted without policy. | EXP; duplicate acceptance alone is not a bug / A |
| SEG-009 | Long input / P2 | B → C1 | Name lengths 255/256/257 and 1024; Summary lengths 0/1/5000 and a 1000-character unbroken token; save/reopen accepted variants. | Exact preservation for accepted input or clear validation; no silent truncation, freeze or layout collision. These are exploratory samples, not claimed max boundaries. Replace with L−1/L/L+1 if a real limit is established. | UI, EXP / A |
| SEG-010 | Optional clearing / P1 | S full record → C1 | Clear Summary and each optional rich-text Value/Context field one at a time, then all together; save/reload. | Fields confirmed optional clear without stale data reappearing; unrelated values persist. Stop for clarification if a populated-record rule makes a field required. | UI optional presentation + EXP / A |
| SEG-011 | Wizard state / P1 | B → C0 | Fill step 1 and distinct lens values; go 1→2→3→2→1→2; use both Back and step indicators; discard. | Draft values remain assigned to the same fields; navigation performs no premature save. | UI + EXP / A |
| SEG-012 | Discard / P1 | S → C1 | In separate runs edit each major section and close using Close, header X or Escape at steps 1/2/Context/3; reopen. | Saved content and membership remain unchanged; no draft is persisted by closing. Any supported confirmation is respected. | SCR, EXP / A |
| SEG-013 | Draft leakage / P1 | S → C1 | Edit A and discard; Add B; inspect every section; save B minimally; Add C. | Neither A's saved values nor B's completed draft leaks into a new form. | EXP shared-editor state risk; analogous DEV BUG_7 belongs to Press / A |
| SEG-014 | Priority BVA valid / P1 | S → C1 | Save/reload Priority separately as 1, 2, 9 and 10; clear it on a Candidate record. | Values at and adjacent to the stated endpoints persist accurately; clearing follows the optional-priority contract captured in SEG-002. | UI label 1–10 / A |
| SEG-015 | Priority BVA invalid / P1 | S → C1 | Try −1, 0, 11 and 999999999, each independently; attempt final save. | No out-of-range priority is committed; visible validation or documented prevention. Server enforcement is tested separately. | UI label 1–10 / A |
| SEG-016 | Priority representation / P1 | S → C1 | Paste `1.5`, `1e1`, `+1`, `01`, `abc`, `NaN`, `Infinity` and spaces; blur, save and reopen accepted forms. | Nonnumeric content cannot become a corrupt priority. Proposed integer-only rule and normalization of alternate numeric forms need agreement; do not label accepted `1.5` a bug before that decision. | EXP + Q2 / R |
| SEG-017 | Pursuit BVA valid / P1 | S → C1 | In Context select score 1, 2, 4 and 5 separately; save/reload; inspect blank on a new Candidate. | Only available scores are selectable and each roundtrips; blank follows the optional-score contract. A 1–5 pursuit score is not a 1–10 priority. | UI dropdown description / A |
| SEG-018 | Pursuit negative / P1 | S → C1 | Inspect all score choices; try entering/pasting `0`, `6`, `−1`, `2.5`, `abc` if the selector supports input. | Unsupported values cannot be selected/persisted through the UI; no accidental free-text score. Do not force-fill a noneditable combobox. API rejection belongs to SEG-058. | UI + EXP / A |

### Characterization, Context and nested Assumptions

| ID | Category / priority | Prerequisite → cleanup | Data and exact action sequence | Expected result | Source / eligibility |
|---|---|---|---|---|---|
| SEG-019 | Rich-text persistence / P1 | S → C1 | In each of the three lenses enter two paragraphs, bold `Proof`, a two-item bullet list, a quote and an HTTPS link via toolbar; save/reload. | Content and supported formatting survive in the matching editor and any corresponding display; no raw markup in a rendered rich-text surface. | UI / A |
| SEG-020 | Hidden field mapping / P1 | S → C1 | Populate different sentinel values in every analysis field's Value and Context controls, plus Innovation Value/Context; save/reopen both views of each field. | No Value/Context overwrite, cross-field swapping, omitted values or accidental reuse of the previous editor. | UI + EXP same-component binding risk / A |
| SEG-021 | Context navigation / P1 | B → C0 | Fill lenses; open Context; fill Validity/Pursuit; return with Back to Characterization; revisit Context; go Next/Back; discard. | Both views retain their own draft data; contextual Next does not commit; switching views does not reset the lenses. | UI + EXP / A |
| SEG-022 | Nested rows positive / P1 | S → C1 | Add A1/A2/A3 using baseline Value/Context pairs; save/reload; inspect every row. | Exactly three matching assumption pairs persist; no value is shifted to another row. | UI + EXP / A |
| SEG-023 | Partial assumptions / P1 | S → C1 | Separate runs: empty new row; whitespace-only row; Value only; Context only; duplicate A1 rows; attempt save/reopen. | Proposed rule: empty rows are omitted or explicitly validated; meaningful partial input is preserved or explicitly rejected. Requiredness, duplicate policy and Context-only behavior need agreement before hard assertions. | EXP + Q4 / R |
| SEG-024 | Nested deletion integrity / P1 | S with A1/A2/A3 → C1 | Remove middle A2; add a new A4; edit A3 Context; save/reload; then remove all rows and save. | Correct pairs survive, A2 does not return, new row does not inherit A2, and remove-all produces an empty collection without resurrecting rows. | UI + EXP React list-index risk / A |
| SEG-025 | Format mode independence / P2 | S → C1 | Toggle one editor's Markdown Format off, enter literal `**text**`, navigate away/back and save/reopen; repeat for Value/Context and an assumption row. | No content loss or another editor's mode changing. Whether mode itself persists across reopen needs Q5; do not borrow Identity's xfail for Segments. | EXP; related UI BUG_42 only / R |
| SEG-026 | Code-block regression / P1 | S → C1 | Parameterize every rich-text field family (three lenses, analysis Value/Context, assumptions); insert `CODE_` + 200 `X` characters as a code block; save; inspect edit/display at 1440px and 375px. | Code wraps or scrolls within its container; no page/modal overflow or overlap with controls. Verify actual code geometry, not just text presence. | UI BUGS BUG_43, workbook “jira - 878” / A |
| SEG-027 | Long display + rapid toggle / P2 | S → C1 | Save multiline Summary/characterization of 5000 characters; if See more appears, toggle ten times within two seconds, then read complete content. | No freeze, text loss or overlapping persona tags; expanded and collapsed states remain usable. Exact animation timing is not an invented SLA. | TC_SEG_05; SCR / A |
| SEG-028 | Editor history isolation / P2 | B → C0 | Type `JTBD-first`, replace with `JTBD-second`, Undo/Redo; switch to Traditional Variables and Assumption Value/Context and repeat with distinct text. | Undo/Redo targets the active editor and never changes another field. Toolbar focus does not lose the intended selection. | UI + EXP / A |

### Relationships, filters, status and deletion

| ID | Category / priority | Prerequisite → cleanup | Data and exact action sequence | Expected result | Source / eligibility |
|---|---|---|---|---|---|
| SEG-029 | Membership partitions / P1 | P → C2 | Save with zero members, then P1, then P1/P2; assign P1 to a second segment; reload both. | Chosen sets persist exactly; a persona can belong to multiple segments; saving one segment does not steal membership from another. | UI explicitly allows multiple segments / D |
| SEG-030 | Duplicate membership / P1 | P → C2 | Select P1; search/reselect P1 via pointer and keyboard; save/reopen; remove/re-add once. | One logical membership for the pair; no duplicate tag, join or repeated contribution downstream. This does not impose uniqueness on segment names. | EXP relational integrity / D |
| SEG-031 | Remove membership / P1 | P → C2 | From P1/P2 remove P1; save/reload; then remove P2 and save; check persona records. | Final membership sets are P2 then empty; personas themselves are intact and other groups remain unchanged. | UI + EXP / D |
| SEG-032 | Offer relation persistence / P1 | O → C3 | Assign O1, save/reload; change to O2; clear if supported; inspect selected stub and list badges/filter each time. | No stale O1 relation after O2, no cross-brand stub, and optional clear does not retain the prior ID. | UI / D |
| SEG-033 | Dropdown/draft state / P1 | P+O → C3 | Select P1/P2 and O1; navigate through Context and Back; remove P2; cancel; reopen saved record. | Correct draft survives navigation; cancel restores saved selections rather than mixing draft tags with old IDs. | UI + EXP / D |
| SEG-034 | Record identity / P1 | S with two records → C1 | Use equal names if permitted, otherwise `QA-A`/`QA-AA`; edit one Summary, rename it, cancel deletion of the other, then delete only the owned first record. | Actions stay attached to stable IDs despite similar labels, reordering and rename; adjacent record is unchanged. | EXP list key/selector risk / A |
| SEG-035 | Status transitions / P1 | S → C4 | Inspect populated-record options; exercise every supported transition among Candidate, Active and Inactive, one transition per isolated case; save/reload. | Persisted status and displayed control agree; changes preserve all other data. Unsupported transitions are not invented. Personas-filter policy is separately pending. | UI Candidate message + SCR / D |
| SEG-036 | Two status controls / P1 | S → C4 | Change status inline, reopen wizard; change through wizard, return to list; repeat after reload. | Both entry points show the same persisted value and neither overwrites a recently saved priority or lens field. | SCR + EXP stale state / D |
| SEG-037 | Active-only downstream effects / P1 | P with distinct lens values → C4 | Prepare one Candidate, Active and Inactive fixture; inspect Default/innovation rollup without generation; activate/deactivate a fixture and reread. | Only Active data contributes, consistent with the edit helper text in the screenshot; Candidate/Inactive changes do not contaminate baseline. Exact rollup surfaces/contracts need live inspection after fixture setup. | SCR status helper text / D |
| SEG-038 | In-use deactivation / P1 | X campaign-linked fixture → C4 | Link an isolated segment to an approved fixture campaign; change Active→Inactive. | Sheet expects an explicit in-use warning, with cancel preserving status and links. Confirm dependency policy/safe campaign setup first; do not change real campaigns. | TC_SEG_03; Q6 / R; detailed M-001 |
| SEG-039 | Equal priorities / P2 | S with two Active fixtures → C4 | Assign both Priority 2, reload; switch one to Inactive, then back. | Tie is either explicitly validated or both segment records retain their correct values; no silent record replacement. Do not assert a unique-priority rule or a tie-break order without a requirement. | EXP / D |
| SEG-040 | Delete confirmation / P1 | S → C1 | Click Trash once; inspect confirmation; Cancel/X/Escape separately; reload; finally confirm deletion of the owned fixture. | First click cannot delete; dismissing does not delete; explicit confirmation removes the intended segment from normal live lists. Discover exact confirmation labels before POM implementation. | TC_SEG_04 / A |
| SEG-041 | Delete relationship integrity / P0 | P → C2 | Delete a fixture with P1/P2 after confirmation; query live group membership; reopen both personas and another group sharing P1. | No live orphan membership, missing persona or accidental deletion of another group. Soft-delete representation is captured before asserting physical row removal. | EXP relational/cascade risk / D |
| SEG-042 | Delete linked segment / P1 | X dependent fixture → C4 | Create an approved disposable Matrix/campaign reference; delete its segment through confirmation; inspect dependency. | Proposed policy must choose block, warning, detach or archival. In all cases no invisible dangling live references or unrelated content loss. Expected dependency behavior requires Q6. | EXP + TC_SEG_03 analogy / R |
| SEG-043 | More-than-ten/list boundaries / P1 | O with 11, then 21 owned segments → C3 | Include distinct values on items 10/11/20/21; enumerate all visible/loadable records; edit item 11; delete last item in the current page if pages exist. | All IDs remain reachable exactly once through the implemented list mechanism; correct record updated/deleted; no empty invalid page. Do not require pagination where the UI uses a full list or load-more. | EXP boundary regression / D |
| SEG-044 | Filter correctness / P1 | O → C3 | Use O1-only, O2-only and unassigned fixtures; filter All→O1→O2→All; repeat on Segments and Suggestions using synthetic suggestions only if contract permits. | Results equal the appropriate saved/suggestion collection intersected with the stub filter; empty combination has a clean state; switching tabs does not mix record types. Filter persistence across reload needs no invented preference rule. | UI + EXP / D |
| SEG-045 | Suggestions read separation / P1 | B, later controlled suggestion data → C0/C3 | Open Suggestions and return; compare requested `is_suggestion` collections and rendered IDs. | No AI invocation, saved row promoted/demoted, or data write from merely viewing a tab. Current empty-state observation does not cover populated suggestions. | UI / A for empty, D for populated |
| SEG-046 | Existing suggestion action / P1 | Approved synthetic/preexisting suggestion → C4 | First inspect available manual accept/dismiss controls and their requests; then action one owned suggestion and reload both tabs. | Expected move/dismiss lifecycle, status default and duplicate prevention require captured contract; other suggestions remain. No generation to obtain fixtures. | UI Suggestions + EXP / D |

### Complex failure and concurrency cases

These target likely hidden bugs: a multi-step editor can lose nested values;
segment/membership saves can partially commit; delayed responses can create
duplicates; status changes can rewrite shared Matrix values; two tabs can
silently replace each other's data. Failure injection is scoped to one owned
record and request, not a load or availability test.

| ID | Category / priority | Prerequisite → cleanup | Data and exact action sequence | Expected result | Source / eligibility |
|---|---|---|---|---|---|
| SEG-047 | Duplicate submission / P1 | B → C5 | Fill full manual draft; delay its save response; double-click Save and press Enter while pending; release response; reload. | One user submission produces one segment and each intended membership once; no multiple success toasts for separate duplicate records. | EXP double-submit risk / A |
| SEG-048 | Slow save + navigation / P1 | S → C5 | Delay update response before forwarding; click Save; try closing/Back; release; reload after UI reports completion. | UI truthfully represents pending/committed state; no early success, silent lost content or unintended second write. Exact close-during-save policy can vary if clearly communicated. | EXP / A |
| SEG-049 | Save failure before commit / P1 | S → C5 | Intercept one relevant write with 500 or abort before forwarding; attempt save; restore route; retry once. | Error is visible and guard records the injected failure explicitly; baseline remains unchanged after failed write; retry preserves draft and commits one intended update. Do not clear unrelated guard failures. | EXP / A |
| SEG-050 | Partial relationship failure / P0 | P → C5 | After discovering actual save order, allow one group write and fail one membership write; reload/retry after restoring route. | No false “fully saved” state, loss of existing memberships or duplicate retry joins. Actual partial state is reconciled and visibly recoverable. Transaction/rollback policy must be captured; restoration covers every committed row. | EXP multi-request transaction risk / D |
| SEG-051 | Lost acknowledgement / P1 | Owned new-record draft → C5 | Forward one save, hide its response after backend success, restore route and retry as a user would. | Proposed expectation: retry reconciles the same user intent without a duplicate segment. Idempotency/recovery policy needs agreement and request-level feasibility before automating. | EXP + Q7 / R |
| SEG-052 | Two-tab edit conflict / P1 | Same S in two contexts → C1 | Both load A; tab 1 changes Summary to `tab1`; tab 2 changes JTBD to `tab2`; save in that order; reload both. | Proposed policy: merge independent changes or explicitly warn about stale overwrite. Last-write-wins behavior is documented for product review; not automatically reported as a bug without agreed conflict policy. | EXP + Q7 / R |
| SEG-053 | Stale selected member / P1 | P → C2 | Select owned P2 in a draft; soft-delete/remove P2 via its approved fixture cleanup path in another context; save original draft. | No live membership to an unavailable persona or unrelated persona; explicit validation/reconciliation; no unhandled server error. Requires inspected persona fixture contract. | EXP stale foreign key risk / D |
| SEG-054 | Passive request stability / P2 | B → C0 | Observe network for 10 seconds after list/Context view settles; navigate away and back once; inspect repeated reads/cancellation. | No self-amplifying loop, UI freeze or writes/generation from passive viewing. Record counts and causes; do not assert exactly one request when cache, StrictMode or legitimate refresh can repeat it. | EXP; related DEV BUG_18 exact flow is M-004 / A |

### Security, accessibility and navigation

| ID | Category / priority | Prerequisite → cleanup | Data and exact action sequence | Expected result | Source / eligibility |
|---|---|---|---|---|---|
| SEG-055 | Stored XSS: plain fields / P0 | S → C1 | Independently place harmless image/script sentinels in Name and Summary; save accepted input; inspect list, expanded text, dropdown labels and editor after reload. | Input may be rejected, escaped or sanitized; no sentinel execution, executable injected nodes, unexpected dialog or external callback. Accepted content must not corrupt adjacent records. | EXP security / A |
| SEG-056 | Rich HTML/link security / P0 | S → C1 | Paste formatted HTML containing the sentinel/event attribute into each rich field family; try `javascript:window.__segmentXss=1` and a normal HTTPS link through the actual link control; save/reload accepted content. | Unsafe handlers/protocols are removed or made inert, including Value/Context and assumptions; safe formatting works. Test paste as well as typed text; typing markup alone does not prove sanitization. | EXP shared renderer risk / A |
| SEG-057 | SQL-like input / P1 | S → C1 | Enter the harmless SQL-like baseline text in Name, Summary and a rich field, plus persona/filter searches if searchable; save accepted values and reread IDs. | No query widening, unexpected row changes, database error leakage or syntax execution; rejected input gets clear feedback. This establishes handling of these payloads, not complete SQL-injection immunity. | EXP / A |
| SEG-058 | API validation bypass / P0 | S → C1 | Using captured Manager request shape, bypass UI with empty Name, invalid Priority 0/11 and Pursuit score 0/6, plus a nonexistent persona UUID; inspect response and reread the owned record after each. | Proposed server contract rejects invalid persisted values, preserves originals and does not expose internals. Server field/null rules and legal payload shape need confirmation first. Never replay headers to another origin. | UI ranges + EXP + Q1/Q2 / D |
| SEG-059 | Anonymous access / P0 | Known owned fixture; anonymous context → C0 | Open same-brand route without auth; issue only the exact observed group read using public client configuration without a user token. | No protected segment/member data exposed; sign-in/denial/empty protected result as appropriate. Do not infer server RLS from route redirect alone. | EXP authorization / A |
| SEG-060 | Role enforcement / P0 | Same-brand authorized Viewer account → manual C4 | Execute M-005: attempt read and crafted updates/deletion using its own session on an owned fixture. | Permissions follow the approved role matrix in both UI and server; hidden buttons alone are insufficient. No such role credential is currently available. | EXP / M, prerequisite missing |
| SEG-061 | Cross-brand isolation / P0 | Separately approved isolated second brand + identities → manual C4 | Execute M-003: read/link/update a fixture outside actor membership using actor's own session. | No foreign data leakage, relationship creation or update; unauthorized response or empty protected set and foreign fixture unchanged. Current single-brand authorization prevents execution. | TC_COMP_011 analogy + EXP / M |
| SEG-062 | Keyboard/accessibility / P1 | B/S → C0/C1 | Traverse wizard by keyboard; open dropdowns with keyboard; exercise Next/Back, error focus, Escape, and return focus to Add/Edit; inspect dialog title and field/error associations. | Focus stays usable within active modal, controls have meaningful names, required name and validation are exposed to assistive technology, and keyboard does not save/delete unexpectedly. Full screen-reader behavior remains manual follow-up. | UI required field + EXP / A |
| SEG-063 | Mobile/dropdown regression / P2 | P+O → C3 | At 375×812 and desktop open each step, full Context, long Assumptions and each populated dropdown; scroll to actions and select last option. | Fields/actions remain reachable; menus are bounded/aligned and scroll locally; no horizontal page overflow, clipped final option or keyboard-hidden Save. | UI BUGS BUG_35; mobile EXP / D |
| SEG-064 | Refresh/browser navigation / P1 | S → C1 | Edit draft without saving, use browser reload and Back/Forward; separately return after a completed save. | Unsaved draft cannot silently commit; saved record remains persisted; no cross-record draft reuse. Whether draft is discarded or explicitly recovered is a product choice, so test data integrity rather than inventing recovery UI. | EXP lifecycle risk / A |

## Manual and restricted test procedures

These are documented, **not executed**. They remain pending until prerequisites
exist; generation and cross-brand cases require explicit authorization beyond
this plan's ordinary single-brand manual CRUD scope.

### M-001: In-use segment warning (TC_SEG_03; SEG-038)

- Prerequisites: approved disposable campaign and owned Active segment in
  BISCUIT-Auto; recorded relationship and snapshots; agreed dependency behavior.
- Steps: link campaign to segment; open segment list; change status to Inactive;
  inspect warning; cancel and reload; repeat and accept if supported; inspect
  campaign link/context after reload.
- Expected: sheet requires an in-use warning; cancel preserves status/links;
  accepting follows the confirmed policy without breaking campaign context.
- Cleanup: C4; restore campaign/reference before deleting owned segment.
- Why pending/manual: campaign fixture/setup is outside the inspected wizard and
  its dependency warning is not yet confirmed; do not use a real active campaign.

### M-002: Personas filter policy (DEV BUG_22)

- Prerequisites: owned Candidate, Active and Inactive segments; one owned persona;
  product decision on which statuses the Personas filter should show.
- Steps: open Personas; inspect Segment filter; select each available owned
  status; deactivate an owned Active segment elsewhere; reload the filter.
- Expected: follows the agreed status policy, keeps correct filtering and does
  not drop or misassign persona data. The sheet's “active only” statement is
  explicitly marked as a question, so it cannot yet be an unconditional oracle.
- Cleanup: C2/C4; restore statuses and membership; remove owned fixtures.
- Why pending/manual: cross-module rule remains ambiguous. Automate after the
  policy and populated Personas UI are inspected.

### M-003: Cross-brand data isolation (SEG-061)

- Prerequisites: explicit authorization for a second isolated brand and a test
  actor that lacks its membership; known disposable foreign group/persona IDs.
- Steps: with the restricted actor's own session, request foreign fixture by ID;
  attempt a foreign persona/stub relationship to an owned segment; attempt an
  update/delete of the foreign fixture; verify foreign state through its owner.
- Expected: protected data not returned; unauthorized writes denied or affect
  zero protected rows; foreign and owned relationships remain unchanged.
- Cleanup: C4 under authorized owners; never give one actor a privileged token.
- Why deferred: only BISCUIT-Auto is authorized. Do not use the screenshot brand,
  random tenant IDs, another person's token or an inferred permission grant.

### M-004: Generator bounds and polling (TC_SEG_01/02; DEV BUG_18)

- Prerequisites: explicit approval for AI costs and the exact Settings Segment
  Planning generator; confirmed maximum M; owned result IDs and snapshots.
- Steps: inspect Max segments with −5, 0, 1, M−1, M, M+1 and 9999999; verify
  invalid counts do not invoke the model; for one approved valid request observe
  suggestion requests until completion and then for 10 seconds; navigate away.
- Expected: documented bounds enforced; no unbounded generation or polling loop;
  request cancellation/settling follows the approved generator contract. The
  example “20” in the sheet is not treated as the established maximum.
- Cleanup: remove only owned generated suggestions and related owned rows;
  restore snapshot content and confirm no continued requests.
- Why restricted: current instructions prohibit generation. This is separate
  from Priority and from passive Suggestions rendering; never mark it passed
  based on SEG-054.

### M-005: Role enforcement and assistive technology (SEG-060 / SEG-062)

- Prerequisites for role test: approved role matrix, same-brand Viewer account,
  owned segment and Manager for verification; credentials supplied locally.
- Steps: log in as Viewer; inspect Add/Edit/status/Delete; attempt allowed reads
  and direct crafted write requests on the owned fixture with the Viewer's own
  session; use Manager to reread persisted content.
- Expected: server and UI both enforce the role matrix; no unauthorized changes.
- Cleanup: C4 through Manager; no account/role configuration changes needed.
- Why pending/manual: only Manager access is presently configured.
- Assistive-technology follow-up uses the same wizard with a real screen reader:
  read required name, errors, step changes, dropdown selection and modal closure.
  Expected announcements follow accessible labels/focus and never conceal an
  error. It cannot be represented as completed by DOM checks alone; discard
  drafts and use C0.

## Decisions and prerequisites to resolve during review

| Question | Proposed treatment / effect |
|---|---|
| Q1: Requiredness and text limits | Name is required. Optional analysis/summary/priority rules must be confirmed from save behavior/schema. No invented max length; use exploratory long inputs until a real limit is supplied. Zero-width-only names need an explicit policy. |
| Q2: Priority numeric rule | Propose whole numbers 1–10 or blank for Candidate. Confirm decimals, scientific notation, normalization and whether Active requires priority. Pursuit remains its separate 1–5 selector. |
| Q3: Duplicate names and priority ties | Do not assume either must be unique. Verify integrity in either permitted outcome; decide ordering separately if required. |
| Q4: Assumption rows | Confirm empty/partial/duplicate row policy. Proposed: no unexplained empty saved rows or silent loss of meaningful Context-only input. |
| Q5: Editor preference | Confirm whether Markdown mode is a persisted preference or a per-session editing mode. Verify content integrity either way; no inherited xfail. |
| Q6: Dependency effects | Confirm Active/Inactive warning, linked deletion policy, downstream rollup contract and Personas filter status rules. Preserve TC_SEG_03's unmet oracle visibly. |
| Q7: Conflict/retry guarantees | Agree on duplicate-submit recovery, lost acknowledgement and two-tab overwrite behavior before classifying a policy difference as a defect. |

Fixtures needed after approval: two manual personas, two manual offer stubs,
one full analysis segment, 11/21 segment list fixtures, optional synthetic
suggestion and isolated linked dependency. No AI creation for fixture data.
If a manual fixture path cannot be made safely, record the case as pending;
do not insert guessed schema payloads or add pytest skips for coverage gaps.

## Proposed implementation order after approval

1. Capture one minimal manual create/edit/delete contract and verified cleanup;
   implement core workflow/name/priority boundaries first.
2. Characterization and Context, all Value/Context pairs and Assumptions.
3. Persona/offer relationships, filters, populated list, status and deletion.
4. Failure injection, security and downstream integration with agreed contracts.
5. Mobile/accessibility and the applicable shared-component regressions.

Keep one dedicated `test_segments.py` under the Customers module, with modular
page objects inheriting BasePage and fixtures for exact restoration. Maintain
case-ID mappings as implementation progresses. All automation commands use
`-v`/`-vv` for one result per test; mutating cases run sequentially.

Exit criteria: agreed cases have evidence from current UI and persistence,
cleanup comparisons pass, unexpected failures are resolved or confirmed with
narrow strict xfail and references, and manual/policy/authorization gaps remain
explicit. This draft does not claim executed regression coverage or 100% coverage.
