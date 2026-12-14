# Differentiator Matrix QA plan

Scope revision, 2026-12-14: four XFAIL cases were removed at user request. This original plan is historical; consult `coverage.md` for current implemented scope. Removal is not fix verification.

Status: implementation authorized by the user after the product-logic review, 2026-12-11. Implementation and verification are in progress; see [coverage.md](coverage.md) for executed cases and current blockers. This plan follows [product-understanding.md](product-understanding.md).

## Verified scope

Read-only live inspection on BISCUIT-Auto (`bddZxE1Ds3ca1mxAO4Wx`) found 8 Active L1 items, no Draft, no personas or segments. Add Item is manual. Its tabs are Structure, Content, Position. Existing-row editing uses the same tabs and Save/Cancel/Delete. More matrix actions exposes Select Multiple, Import CSV and Download Sample File. Import opens a file chooser directly, not a dialog. Sample CSV schema was downloaded. Deletion/reference behavior and version publication still require inspection before their tests are implemented. Clone to Draft writes immediately, as verified in current client source; do not click it merely to inspect a dialog.

Structure: Type choices Flagship, Product, Service, Value, Department, Category, Resource, Commitment; Level choices 1, 2, 3; Name, Parent Item, optional Context. Content: Statement Type (Description, Differentiator, Unique Mechanism), Description Statement, Innovation Type, optional Innovation Justification. Position: Problem, Teaching Concept, Dream Outcome.

Rules explicitly require Description before Innovation before Position, and children completed before the corresponding parent column. Flagship stays L1. Drops must not create cycles. L1 with L3 descendants cannot be nested; an item with children cannot become L3. Flagship is pinned. Keyboard drag supports Space/arrows/Space and Escape cancellation.

Observed reads: differentiator_matrices, differentiator_items with positioning_statements/positioning_statement_targets and differentiator_item_segment_values, brand_groups, brand_group_members, brand_personas, matrix_draft_generation_runs, agent_runs. These relationships define the backup scope; writes must be inspected during approved implementation before restoration is trusted.

## Common prerequisites and cleanup

All cases target the authorized brand BISCUIT-Auto and Manager account only. Mutating cases run sequentially after a verified snapshot, use uniquely prefixed owned fixtures, and restore original matrices, item content/order/relationships and affected Position/override records in finally. Remove owned children and joins before parents, verify original content and absence of owned rows. Read-only cases block REST writes. Block all AI/function calls throughout. Never click AI Create, Regenerate or confirm activation/generation.

Below, **A** means automation candidate after approval, **C** means conditional pending contract/prerequisite inspection. All expected behavior derives from a cited sheet case, displayed Matrix rules, or the stated integrity rationale. Proposed data names use QA-DM-<run-id>. No arbitrary text maximum, duplicate-name rejection or numerical bounds are assumed.

## Phase 1: manual item editor (implement and pass first)

| ID | Category / priority | Source or risk rationale | Exact data and steps | Expected result | Eligibility |
|---|---|---|---|---|---|
| DM-01 | Positive/persistence P1 | Matrix!A5:F5 TC_DM_004 | Add Product L1 named QA-DM-<id>, Context `Café 日本語`; save, reload, reopen | Exactly one owned item; name/type/level/context preserved; originals unchanged | A, owned row cleanup |
| DM-02 | Negative P1 | Required Name in live form; whitespace rejection observed with writes blocked | Attempt Name empty and three spaces independently, then replace with `A`; save only valid row | Empty/whitespace rejected without row creation; single-character name is not rejected by an invented minimum | A |
| DM-03 | Hierarchy/integrity P1 | TC_DM_004; displayed levels | Create owned L1 → L2 → L3 using Parent Item; reload | Exact parent IDs and paths/levels consistent, ancestors/children visible without duplication | A, remove child-first |
| DM-04 | Negative hierarchy P1 | Displayed Matrix rules | In unsaved Add form switch L1→L2→L3; examine parent options; choose Flagship then lower levels | Valid parent levels only; stale incompatible parent cannot save; Flagship remains L1 | A; assert only explicit rules |
| DM-05 | Dependencies P1 | Displayed left-to-right rule | New item without description: inspect disabled Innovation/Position; add `Manual description`, select a supported Innovation, fill Problem `Slow reporting`, Teaching Concept `One shared source`, Dream Outcome `Clear decisions`; save/reload | Dependent controls unlock in order, all manual content persists and no AI request occurs | A |
| DM-06 | Update/state integrity P1 | Hidden tab data can be overwritten by partial edits | Populate all three tabs incl. optional justification; save; reopen change only Name to `QA-DM-<id>-renamed`; save/reload | Name updated; all untouched fields and Position associations preserved | A |
| DM-07 | Optional clear P1 | Stale PATCH omissions found in Segments make this a credible regression risk | Populate Context and optional Innovation Justification; clear each separately; save/reload | Cleared optional value stays empty in UI and persisted record; other fields preserved | A; no assumption that gated required content can clear |
| DM-08 | Cancel/discard P1 | Unsaved edits must not write | Fill unsaved item, switch tabs, Cancel; repeat existing-owned edit then Escape; reopen/reload | No new item or changed original; no save request; reopen shows saved content | A |
| DM-09 | Security P1 | User-controlled stored text | Owned Name/Context/Description with `<img src=x onerror=alert(1)>` and `' OR 1=1 --`; save/reload | No script/dialog/executable markup; payload safely handled; exact unrelated IDs/content unchanged; no claim of SQLi immunity | A, plain text controls only |
| DM-10 | Edge/overflow P2 | TC_DM_023 Matrix!A24:F24 | Owned title `X` repeated 151 times, plus multiline Unicode Context; save/reload at desktop and 375px | No silent truncation if accepted; validation if a documented bound exists; text does not cover adjacent actions, controls remain reachable | A; 150 is a wrapping example, not a max |
| DM-23 | Dependency/negative P1 | Explicit live warning and current validation: Position is all three fields or none | On an owned item with Description/Innovation, enter Problem only and try Save; complete all three, save/reopen; remove Description while Position remains and try Save; Cancel and reload | Partial Position rejected; complete Position persists; broken prerequisites rejected while entered text remains recoverable; rejected/cancelled attempts leave saved state unchanged | A; same snapshot/cleanup as other editor cases |

## Phase 2: grid and filters

| ID | Category / priority | Source or risk rationale | Data and steps | Expected result | Eligibility |
|---|---|---|---|---|---|
| DM-11 | Functional/security P1 | TC_DM_006/007/011 Matrix!A7:F8,A12:F12 | Search an exact owned title, nonexistent `QA-no-match-<id>`, `% ^ & * [ (`, clear; combine supported Item/Description/Innovation selections against known fixture attributes | Accurate result intersection; clean no-match state; reset restores all items; no regex/backend errors | A |
| DM-12 | Bug regression P2 | UI BUGS!A22:J22 BUG_22 Closed | Select one then multiple tags, remove last tag, repeat on each multi-filter | `All` absent when tags selected and restored when none; no overlap | A; no preassigned xfail |
| DM-13 | Hierarchy P1 | TC_DM_008/009/017 Matrix!A9:F10,A18:F18 | Owned three-level tree plus second L1; collapse L3, expand, collapse L2, expand, collapse one root | Correct descendants hidden/restored; sibling root unaffected; IDs/content unchanged | A |
| DM-14 | Sidebar P2 | TC_DM_026/027 Matrix!A27:F28 | Create/rename owned root, reload, use its sidebar entry | L1 labels sync; navigation reaches correct root; deletion later removes only owned entry | A |
| DM-15 | Responsive regression P1 | UI BUGS!A23:J24 BUG_23/24 New; BUG_26 Closed row26; TC_DM_028 | Desktop, 768px, 375px: open populated multi-filters, scroll vertically/horizontally, reach row actions | Filters do not obscure grid/actions; badges stay with their cells; narrow grid scrolls; keyboard access remains possible | A for geometry/reachability; manual visual follow-up |
| DM-16 | Visual regression P2 | UI BUGS!A27:J27 BUG_27 Closed; shared BUG_35 row35 | Examine L1/L2/L3 indentation and dropdown bounds at desktop/mobile | Consistent hierarchy alignment; no broken dropdown borders/trailing blank area | Manual visual; no invented pixel tolerance |

## Phase 3: structural rules and version/import operations

| ID | Category / priority | Source or risk rationale | Data and steps | Expected result | Eligibility |
|---|---|---|---|---|---|
| DM-17 | Integrity P1 | Displayed drop rules | Owned trees: attempt self/descendant drop, Flagship nesting, L1-with-L3 nesting, parent-with-children to L3; cancel drag | Invalid moves rejected with reason; original IDs, parents, content and order remain | A after drag inspection; use fixtures, not original data |
| DM-18 | Positive/keyboard P1 | Displayed drop and keyboard rules | Move compatible owned leaf L2 under another L1, reorder owned L1 via edge drop, promote leaf; reload; repeat keyboard Space/arrows/Space and Escape | Valid structure/order persists, subtree moves intact; Escape writes nothing; pinned Flagship unchanged | A after compatibility gates inspected |
| DM-19 | Dependency P1 | Children-first rule; live rejection of adding a name-only child under populated LexFlex; client ancestor-clear validation | Create owned blank tree; attempt parent completion with incomplete child; complete descendants then parent; attempt clearing child while ancestor remains complete; attempt adding another blank child | Corresponding column gated; new child must match ancestor completion; clear ancestor first before clearing child; rejected saves preserve all rows/content | A, owned fixtures only; code-derived reverse-clear behavior must be verified before bug classification |
| DM-20 | Delete/integrity P1 | test cases!A270:F270 TC_269 | Inspect owned leaf and subtree delete dialogs; Cancel first; delete only isolated owned fixtures and reload | Cancel preserves rows; confirmed delete matches disclosed child/reference behavior; no original/linked data removed | C pending confirmation contract; never assume cascade |
| DM-21 | Draft isolation P1 | TC_DM_001/003/024 Matrix!A2:F2,A4:F4,A25:F25; current clone code | After full version/relations snapshot is verified, Clone to Draft (immediate write), inspect remapped IDs/parents/Position targets/overrides, edit Draft only, switch versions repeatedly, inspect Replace Draft confirmation and Cancel | Draft edits isolated from Active; correctly remapped relationships rather than equal IDs across versions; replacement Cancel preserves draft | C until complete restoration is verified; no generation or publication |
| DM-22 | Import validation/security P1 | test cases!A262:F265 TC_261–264; DiffBrand test scenarios row30 TC_029 | Inspect downloaded sample headers; import exact-schema one-row CSV, zero-byte file, missing-header CSV, PDF renamed CSV, CSV containing inert payload text | Valid row imported once; invalid files rejected without partial rows; inert data; originals intact | C pending importer inspection; formula payload only if export path exists |

## Restricted / pending manual coverage

- **AI generation**: Matrix TC_DM_002/005/012–016/019–021/025/030 and TC_CRIT_006. Generation, live progress/disconnect/retry and generated-data collisions require separate explicit authorization. No simulation is presented as executed AI coverage.
- **Position Builder polling BUG_16**, DEV- BUGS row14, Closed: original reproduction invokes Regenerate/select Segment. Restricted until a non-generating opening path and existing safe targets are verified. Manual future steps: open authorized fixture builder, monitor settled request traffic, change a real Segment once, observe request stability and responsive UI; expected no sustained request loop. Do not assert exactly one request globally because normal mount/refetch occurs.
- **Segment override isolation TC_DM_010**: conditional prerequisite resolved through live inspection: Draft exposes Candidate targets. Approved execution uses two owned Candidates, never activation. Customize A, reload and switch B/Default; edit Default and verify B inherits while A stays customized; Cancel a Content revert, then independently revert Content and Position; verify exact joins and Active isolation. Implemented in `test_segment_overrides.py` and passed. Explicit-empty/roll-up semantics remain documented manual gaps.
- **Viewer permission TC_DM_029**: no authorized read-only account; pending credentials/role. Manager UI coverage cannot prove server authorization or cross-brand RLS.
- **Attachments TC_DM_022**: pending available attachment control and safe fixture evidence.
- **CSV/sample/clear-all old cases**: import exists; Load Sample Data, autosave on blur and Clear All are not verified. Do not automate obsolete controls or destructive whole-brand clearing.
- **Duplicate names / numeric BVA**: no approved uniqueness or numeric field bound found. Do not invent rejection cases. Test boundary values only where an actual field/requirement supplies limits.

## Source mapping and review gate

Sources read without modification: parent `Diffbrand test cases.xlsx` (Matrix rows2–31, legacy test cases rows262–271 and cited scenario), latest `Diffbrand Bugs (1).xlsx` (DEV- BUGS row14; UI BUGS rows22–24,26–27,35). Bug status is workbook status, not live Jira status. No Jira key supplied for these Matrix-specific bugs; none invented. Responsive BUG_23 and BUG_24 describe the same risk and share one functional regression rather than duplicate tests.

The product-understanding gate and implementation authorization are complete. Editor cases were verified before grid cases; grid cases before structural operations. Use blank owned parents for basic hierarchy fixtures and deliberately populated owned parents for dependency cases. Inspect unresolved contracts before later phases. No xfail until independent current reproduction confirms a defect. Manual/pending coverage is not represented as executed or 100% complete. Other writes to BISCUIT-Auto must be paused during mutating verification to prevent snapshot conflicts.
