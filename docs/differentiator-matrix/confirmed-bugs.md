# Retained Matrix defect

As requested on 2026-12-14, only MATRIX-DRAFT-001 remains in the current bug report and XFAIL automation. The other four XFAIL cases and report entries were removed at user request; this does not establish that their defects are fixed. Historical evidence remains preserved. No Jira issue creation is claimed.

## MATRIX-DRAFT-001: cloned paths retain Active item IDs

- Source: exploratory version/relationship integrity risk in DM-21; not listed in the supplied bug sheet.
- Steps: create a temporary L1 through manual Add; note its item ID/path; Clone to Draft; read the copied item's ID, parent and path from the Matrix REST response. For a two-level branch, compare parent/path remapping together.
- Expected: a clone with a new ID uses the corresponding Draft IDs in its path. Its path must not point into Active.
- Actual: the independently reproduced owned L1 had a new Draft ID but its path still contained its Active ID. The deployed clone code remaps IDs/parents but copies `path` unchanged. Existing legacy rows with empty paths are not used as evidence for this defect.
- Automation: Draft test uses a complete owned parent/child branch, checks copy relationships and isolation, then raises a specific strict-XFAIL exception only for paths equal to the old Active paths. Verified XFAIL in `matrix-remaining-rerun.xml`, after the remaining copy, isolation and Replace Cancel assertions succeeded.
- Cleanup: independent reproduction deleted copied records/version and its owned Active fixture; baseline comparison succeeded.

### Recorded developer evidence

Fresh reproduction on 2026-12-11: `artifacts/evidence/MATRIX-DRAFT-001/`.
The 88-second live recording is `MATRIX-DRAFT-001-proof-share.webm` (about 2.8 MB).
Attach `02-active-vs-draft.png` and `network-proof.json` alongside it; paste
`JIRA-description.md` for full UUIDs, exact expected/actual paths and steps.
`comparison.html` provides a readable standalone comparison. The labeled blue
panel displays projected actual browser network bodies; it is an annotation,
not Chrome DevTools, and no API responses are mocked or credentials recorded.

Reproduction pitfalls clarified by this run:

- Existing Active rows and the user's one-item Draft had empty legacy paths.
  Use newly added parent/child items with populated paths to expose the defect.
- Explicitly select Draft after cloning; after a refresh, verify the selected
  version and response `matrix_id` again.
- Clone POST can return no JSON body; inspect its **request payload** and the
  subsequent persisted GET response instead of assuming POST returns rows.
- The user's existing Draft was preserved through a reversible metadata archive,
  never replaced. Recording cleanup removed only the new fixtures and restored
  the original Draft status/cache. Complete snapshot comparison passed.

No Jira issue was created. The evidence package is available for manual attachment.

