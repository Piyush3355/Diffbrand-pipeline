# Confirmed Segments defects — 2026-12-10

Target: BISCUIT-Auto, Manager automation account. These local tracking IDs are
not Jira keys; neither issue was found in the current bug workbook and no Jira
issue has been created from this session.

## SEGMENTS-CLEAR-001: clearing Summary silently preserves old text

1. Manually add an owned Candidate segment with Summary `Summary to clear`.
2. Reopen Edit Segment and wait for its data requests to settle.
3. Clear Summary; verify the textbox is empty.
4. Proceed to the final step and Save Changes.
5. Reload and reopen the same segment.

Expected: empty Summary is saved, or the form explains a restriction before
claiming success. Summary is optional on creation and has no required indicator.

Observed: Save succeeds; original Summary reappears. The outgoing PATCH omits
`description` entirely, and the subsequent `brand_groups` read retains the old
description. This reproduced in both pytest and a separate Playwright script,
including a wait for editor hydration before input.

## SEGMENTS-CLEAR-002: clearing optional Priority silently preserves old value

1. Add an owned Candidate segment, set Priority `2`, and save.
2. Reopen it; go to Status & Priority; clear Priority and verify empty input.
3. Save Changes, reload and reopen.

Expected: Priority is cleared to null, or a restriction is explained. A newly
created Candidate segment accepts blank Priority and persists null.

Observed: the PATCH omits `priority`; the database and reopened form retain `2`.
This was independently reproduced alongside the Summary case. The JTBD clear
payload was present and cleared that field successfully, isolating the issue
from general save failures or stale navigation.

Both tests use parameter-specific `xfail(strict=True,
raises=OptionalSegmentValueNotCleared)`. Only the old value returning in both
the UI and persisted record raises that exception. Unexpected failures remain
failures; a fixed implementation becomes strict XPASS. Snapshot/finally cleanup
and content verification still run for xfails.

All inspection records and original brand content were restored after the
independent reproduction. Do not reproduce against existing user records.
