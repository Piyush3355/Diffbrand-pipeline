# Matrix manual coverage and prerequisites

All cases below are **documented, not executed**. Use BISCUIT-Auto only. AI calls require separate explicit authorization; authorized Manager access does not authorize generation. Snapshot and restore all affected data for an authorized run. Do not use original brand rows for destructive experiments.

## M-DM-01: Position Builder request loop regression

- Source: latest bug workbook, DEV- BUGS row14, BUG_16 (Closed in workbook; no verified Jira key).
- Prerequisites: isolated owned complete Matrix item and eligible target, permission for the original Regenerate workflow if opening it can invoke AI, browser network recording.
- Steps: open the Position Builder for the owned item; allow normal initial reads to settle; select one eligible Segment; record repeated identical request rates and UI responsiveness; if separately authorized, exercise Regenerate once and observe completion.
- Expected: traffic stabilizes after legitimate state changes; no sustained render/polling loop, frozen UI or cross-target result. Normal refetches are not constrained to one total request.
- Cleanup: restore item content, Position/target relations and any generated records; verify no background run remains.
- Why manual/restricted: original reproduction includes paid generation and target prerequisites are absent. UI-only inspection cannot prove the original regression fixed.

## M-DM-02: hierarchy alignment and dropdown bounds

- Source: UI BUGS row27 BUG_27 (Closed), shared row35 BUG_35 (Closed); Matrix TC_DM_018.
- Prerequisites: owned three-level hierarchy; desktop, 768px and 375px views.
- Steps: inspect L1/L2/L3 labels and badges; expand a long parent dropdown; scroll each direction; check consistent indentation, bounded dropdown edges, meaningful padding and readable selected labels.
- Expected: hierarchy remains legible; dropdown does not detach, lose borders or acquire excessive trailing blank space. Reachability/overlap checks can complement this visual review.
- Cleanup: close menus; restore viewport; remove owned fixture tree.
- Why manual: no approved design tolerance for cosmetic alignment/borders; do not invent a pixel-based correctness oracle.

## M-DM-03: AI lifecycle and generated-row collision

- Source: Matrix TC_DM_002,005,012–016,019–021,025,030; Edge casesBlocker TC_CRIT_006.
- Prerequisites: explicit generation authorization and budget, owned target/context, controlled network and complete backup.
- Steps: start one authorized generation; inspect progress and Draft visibility; reload after completion; in a separate authorized run interrupt connectivity near completion then reconnect; inspect recovery; attempt the approved edit policy on the exact row being generated.
- Expected: correct target/version, persistent generated data, visible recoverable failure states, no mixed streams or silent overwrites. Row locking/merge behavior must first be confirmed as a requirement.
- Cleanup: stop/settle outstanding jobs; restore versions, rows and relations; remove owned run output.
- Why manual/restricted: paid asynchronous flows are expressly excluded from unattended execution.

## M-DM-04: read-only role and server authorization

- Source: Matrix TC_DM_029.
- Prerequisites: separately authorized same-brand Viewer account and agreed role policy; owned item.
- Steps: sign in as Viewer; inspect Add, edit, import, delete and generation controls; attempt approved crafted writes to the owned item using that account; sign in as Manager and check content.
- Expected: UI and server both enforce the agreed permissions; denied writes leave state unchanged.
- Cleanup: restore the owned fixture and close the Viewer session.
- Why pending: only Manager credentials are available. Manager tests do not establish Viewer or cross-brand authorization.

## M-DM-05: explicit-empty overrides and Innovation roll-up

- Source: Matrix TC_DM_010 and displayed inheritance guidance; current resolver/roll-up implementation is supporting evidence only.
- Prerequisites: two owned Candidate targets in a temporary Draft, explicit empty-value and roll-up requirements, owned complete item.
- Steps: record Default; set content/Position override for target A; distinguish an explicitly saved empty value from a missing override under the agreed prerequisite rules; inspect any Innovation difference/roll-up action only after confirming its intended effect and whether it invokes AI.
- Expected: empty versus inherited behavior follows the agreed field-specific policy. Roll-up expectation follows an agreed requirement, not just the implementation.
- Cleanup: remove only owned overrides/targets and restore original defaults.
- Why pending: explicit-empty behavior and roll-up expectations require a field-specific oracle; roll-up/activation can invoke paid AI. Ordinary A/B/Default isolation, persistence, cancellation, and independent Content/Position reverts are now automated and passed using Candidate fixtures in Draft; no activation was needed. This manual entry does not claim those remaining semantics were executed.
