# Matrix coverage and execution status

Current scope revised at user request on 2026-12-14: **26 cases across seven test files, with only MATRIX-DRAFT-001 marked strict XFAIL.** Removed four XFAIL cases and their current report entries: selected-filter placeholder, long-title containment, invalid-CSV console diagnostics and fractional CSV Level. These removals do not establish fixes. No live tests were rerun for this cleanup. AI generation and publication remain excluded.

## Historical execution before scope reduction

- `artifacts/reports/matrix-full-verified.xml`: fresh sequential headless full run, **25 passed / 5 XFAIL**, 990.83 seconds (16m30s).
- `matrix-evidence-and-isolation-final.xml`: subsequent focused rerun, 1 passed / 1 XFAIL, including strengthened comparisons of the complete Active Position records, target joins and Matrix cache. These are the same cases, not two additional tests.
- `matrix-title-evidence-final.xml`: final title XFAIL rerun after a clean desktop reload for evidence capture. Screenshot visually reviewed: the red annotation encloses the actual Item cell and the unbroken title visibly crosses adjacent columns.
- The five XFAILs represent **four functional defects** (BUG_22 placeholder, long-title overflow, stale cloned paths, fractional CSV Level coercion) and **one console-guard diagnostic** on otherwise-correct invalid CSV rejection. Each uses a specific exception after other assertions pass; unrelated failures remain fatal.
- Current module report: `artifacts/reports/differentiator-matrix/bug_report.html`. Human reproduction steps and source references: [confirmed-bugs.md](confirmed-bugs.md).
- Independent final read-only comparison: `artifacts/reports/differentiator-matrix/final-state-verification.json` reports **no mismatched tables and no changed Brand Brief paths** against the latest post-edit baseline. Original 8 items and one Active Matrix remain; no Draft, Candidate groups, owned Positions, targets or segment overrides remain. The user's latest Business Profile edits are preserved.

## Mapping

| Plan | Implementation | Execution evidence/status |
|---|---|---|
| DM-01–09,23 | `test_item_editor.py` | All original functional cases passed in sequential editor runs: persistence, required/whitespace validation, L1/L2/L3 relationships, Flagship restriction, completion gates, hidden-field preservation, optional clears, cancellation and stored inert payloads. |
| DM-10 / TC_DM_023 | Removed at user request | Long-title case is no longer automated; previous evidence is historical. |
| DM-11 / TC_DM_006/007/011 | Search and compound filters in `test_grid_filters.py` | Literal/special-character/injection-like search and exact OR-within/AND-between filter results passed. |
| DM-12 / UI BUG_22 | Removed at user request | Selected-filter placeholder case is no longer automated; no fix verification claimed. |
| DM-13 / TC_DM_008/009/017 | Collapse case in `test_grid_filters.py` | Passed global L2/L3 and individual branch collapse checks with state unchanged. |
| DM-14 / TC_DM_026/027 | Sidebar case in `test_grid_filters.py` | Passed rename synchronization and navigation. |
| DM-15 / UI BUG_23/24/26 / TC_DM_028 | Three responsive cases in `test_grid_filters.py` | Passed desktop, 768px and 375px flow/badge containment and manual-title hit testing. Sticky scrolling is checked separately from initial document flow. No claim that all layouts are defect-free. |
| DM-17 | Invalid subtree move in `test_structure.py` | Passed rejection of nesting a collapsed L1 with L3 descendants; exact data and request-count preservation. Full cycle/Flagship/pinned reorder variants remain pending. |
| DM-18 | Keyboard cancel/reparent/promote in `test_structure.py` | Passed real keyboard pickup/Escape, pointer reparenting and promotion; IDs and paths verified after reload. Keyboard arrow/drop and pinned section reorder variants remain pending. |
| DM-19 | Completion dependency case in `test_structure.py` | Passed Description children-first completion, rejected descendant Description clearing/new incomplete child and correct reverse clear order. Does not claim the corresponding Innovation/Position tree gates. |
| DM-20 / TC_269 | `test_deletion.py` | Clean rerun passed delete/Cancel/subtree/Position-target cleanup and restoration. Referenced-original deletion is excluded. |
| DM-21 / TC_DM_001/003/024 | `test_versions.py` | Full copy/target/isolation/Replace Cancel case reached the narrow stale-path XFAIL after other assertions succeeded. No replacement confirmation or publication performed. |
| DM-22 / TC_261–264, TC_029 | `test_csv_import.py` | Retains only quoted/Unicode/inert-payload three-level valid import. Invalid-file/schema/parent/range and fractional Level cases were removed at user request. |
| TC_DM_010 | `test_segment_overrides.py` | Passed A/B/Default isolation, Default update propagation, reload persistence, revert Cancel, independent Content/Position reverts, exact target joins and Active preservation. Two owned Candidate groups in Draft; no activation. |
| DM-16, AI, Viewer, roll-up and legacy paths | `manual-cases.md` | Documented, not executed. |

## Historical verification artifacts

- `artifacts/reports/matrix-editor.xml` and `matrix-editor-remaining.xml`: sequential editor development runs; the initial combobox assertion was corrected, then all 13 distinct cases passed before adding the confirmed containment assertion.
- `matrix-grid.xml`, `matrix-grid-remaining.xml`, `matrix-responsive.xml`, `matrix-mobile.xml`: development evidence, including corrected sidebar/scroll assumptions. Passing reruns supersede those framework failures; they are not app bugs.
- `matrix-structure.xml`, `matrix-moves.xml`, `matrix-invalid-move.xml`: children-first and structural cases; POST-upsert waits match the actual save contract.
- `matrix-delete-versions.xml`: historical functional deletion passed, user-edit teardown conflict prevented proceeding to Draft.
- `matrix-remaining-rerun.xml`: clean deletion and valid CSV passed, Draft reached known XFAIL; a CSV notification-animation locator issue was then corrected.
- `matrix-csv-negative.xml`: all invalid uploads rejected without writes; strict console-diagnostic XFAIL.
- `matrix-overrides.xml`: complete cross-target inheritance and independent revert workflow passed.
- `matrix-structure-final.xml`: all three structural cases passed after matching the deployed KeyboardSensor's delayed keydown attachment.
- `matrix-readonly-final.xml`: latest consolidated read-only verification; consult its actual result rather than summing development runs.
- Full snapshots without credentials are stored under `artifacts/state/QA-DM-*.json` for recovery.

Initial parallel read-only attempts hit UI action timeouts under four workers. No xfail was applied to those timeouts. Sequential reruns use observable UI waits; final readiness requires no unexpected failures, not just successful collection or an older subset.

Historical read-only result: **5 passed, 1 strict XFAIL, 22 then-existing mutating cases deselected** in 60.89 seconds. The later full-suite result above supersedes this subset for readiness. Superseded locator/timing failure entries are archived reversibly under `artifacts/reports/history/`, using passing reruns for those exact cases as evidence. Early failed full attempts are retained as historical XML; the final full run and focused reruns have no unexpected failures.

## Safety and remaining work

Tests restrict browser writes to inspected Matrix resources, block all Edge functions, use only BISCUIT-Auto, snapshot before mutation, clean owned dependencies first and verify original content afterward. Mutating tests must run sequentially with `E2E_ALLOW_MUTATIONS=true`. Cleanup does not overwrite unexplained changes to unrelated Brief fields.

The user confirmed concurrent Brief edits twice. The latest Business Profile edits were preserved and a new baseline captured after they paused. Do not run this suite alongside other writes to BISCUIT-Auto. Final independent verification compares against that fresh baseline, never the older pre-edit snapshot.

Remaining gaps: explicit-empty versus absent overrides, Innovation roll-up, Innovation/Position ancestor completion gates, the other cycle/Flagship/pinned reorder variants, keyboard arrow/drop, Viewer/RLS, AI polling/generation, publication, live campaign impacts, destructive whole-brand clearing, full load/concurrency and cosmetic visual tolerances. Ordinary Default/segment isolation is now covered. Active activation remains prohibited because it starts paid AI. These are documented gaps, not pytest skips or claims of executed manual coverage.
