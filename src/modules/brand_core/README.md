# Brand Core automation

## Description

Live UI inspected on 2026-12-10 in BISCUIT-Auto
(`bddZxE1Ds3ca1mxAO4Wx`). The manual editor is the `Brand Description`
dialog with a `Brand description` textbox and `Markdown Format` checkbox.
The edit button is identified by its observed square-pen icon; AI buttons
are never used.

Saving sends `PATCH /rest/v1/brands?id=eq.<brand-id>` with `description`
and `brand_brief_data`. The fixture captures both fields from the page's
authenticated GET before each mutation, restores them in `finally`, then
reads the page again and compares the exact values. Cleanup uses the same
authenticated endpoint so it also works when a modal assertion fails.

### Reference coverage

| Reference | Automated coverage |
| --- | --- |
| TC_BC_001, TC_BC_045 | Manual save, immediate card update and reload persistence |
| TC_BC_002 (sheet status NA) | Observed optional behavior: clearing or whitespace produces the empty state |
| TC_BC_003 | 2,001 words and a 12,000-character unbroken token; desktop and 375px overflow |
| TC_BC_043, TC_BC_044 | Cancel and Escape discard changes, checked after navigation |
| Additional | Single character, Unicode, numeric text, multiline paragraphs, bold rendering, Markdown preference, keyboard focus, modal roles, XSS and SQL-like literal text |
| TC_BC_004, TC_CRIT_005, DEV BUG_30 | AI regeneration/prompt-injection scenarios excluded by the no-AI instruction |

The current UI has no required marker or stated maximum for Description.
The optional-field test documents observed behavior; it does not resolve
the older worksheet's empty-value requirement. Numeric bounds, duplicate
records and pagination are not applicable to this single text field.
SQL-like text checks verify UI persistence only, not backend SQL injection
resistance. Accessibility coverage checks roles and keyboard behavior,
not a complete accessibility audit.

Confirmed issue `BC-DESC-001`: Markdown Format reopens checked after it was
unchecked and saved. Reproduced twice on 2026-12-10 with successful save
responses, reloads and exact cleanup verification. This resembles UI
BUG_42 but was verified specifically on Description. Its test is strict
xfail and accepts only the dedicated preference-reset exception; setup,
network, save and cleanup failures remain unexpected failures.

### Run

From the repository root:

```sh
rtk proxy .venv/bin/pytest src/modules/brand_core/tests/test_description.py -n 4 -m "not mutating" -q
rtk proxy env E2E_ALLOW_MUTATIONS=true .venv/bin/pytest src/modules/brand_core/tests/test_description.py -m mutating -q
```

Mutating tests reject xdist execution and missing mutation opt-in instead
of skipping. The workspace slug is checked before opening the test page.
Browser console and uncaught page errors are checked in addition to the
shared network guard.

### Latest verification (2026-12-10)

- Non-mutating: 5 passed with four workers.
- Mutating: 10 passed and 1 strict xfail, run sequentially.
- No unexpected failures or skips; all mutation teardowns verified restoration.
- Dedicated report: `artifacts/brand-core-description/reports/bug_report.html`.
  Set `E2E_ARTIFACTS_DIR=artifacts/brand-core-description` to use this directory.

## Identity

The live Brand Core Identity screen was inspected on 2026-12-10. Dedicated
test files cover Value Discipline, Core Values, Mission, Vision, Purpose, and
Brand Promise. All use the manual edit icons, never AI Create or Regenerate.
Coverage includes editor controls, Cancel/Escape, 375px dialogs, required
fields, value options, save/reload, Unicode and one-character boundaries,
HTML/script inertness, SQL-like literal text, Core Values create/delete,
duplicate titles, and all four Brand Promise context fields.
Mission, Vision, Purpose, and Brand Promise also verify saved bold text.

Every mutating test snapshots `brand_identity`,
`brand_identity_value_discipline`, `brand_identity_promise`, and the
`brands.brand_brief_data` mirror before writing. Teardown waits for
in-flight requests, removes only rows created by the test, restores changed
row content and the Brief mirror, then compares them. Supabase regenerates
`updated_at` on edits to an existing row, so that server timestamp is
excluded from the final content comparison.

The previous `BC-IDENTITY-001` duplicate-title restriction was invalid:
TC_BC_011 allows duplicates if data remains intact. Its xfail has been
replaced by a three-row duplicate data-integrity regression. See
[COVERAGE.md](COVERAGE.md) for the current source audit and pending checks.
The Markdown Format checkbox also reopens checked after being saved
unchecked on Mission (`BC-IDENTITY-002`), Vision (`003`), Purpose (`004`),
and Brand Promise (`005`). Each editor was reproduced twice and has a
strict xfail that matches only its dedicated reset exception.

### Latest Identity verification (2026-12-10)

These are historical results from before the updated-workbook audit, not
the result of a complete run of the revised suite. The updated bug source
is `Diffbrand Bugs (1).xlsx`. Current bug mappings, Jira references,
requirement conflicts and manual cases are in [COVERAGE.md](COVERAGE.md).

| Sub-module | Result |
| --- | --- |
| Value Discipline | 8 passed |
| Core Values | 8 passed, 1 strict xfail |
| Mission | 9 passed, 1 strict xfail |
| Vision | 9 passed, 1 strict xfail |
| Purpose | 9 passed, 1 strict xfail |
| Brand Promise | 9 passed, 1 strict xfail |

Run mutating Identity tests sequentially:

```sh
rtk proxy env E2E_ALLOW_MUTATIONS=true .venv/bin/pytest -q src/modules/brand_core/tests/test_identity_*.py
```

After the runs, a fresh authenticated check found no `brand_identity`
records, the original five historical Value Discipline rows, an empty
Promise statement, and the original Brief mirror fields (including its
single blank Core Values placeholder row). One earlier failed
Value Discipline save completed after teardown and left a QA row; it was
removed by exact ID, and teardown now waits for network idle before
restoring. A Promise edit advanced the server-managed `updated_at`
timestamp; the original timestamp cannot be recovered through the app API.

## Next sub-module

Inspect Archetypes live before implementing its tests. Remaining sheet
rules include archetype percentages totaling 100%, a seven-item tone limit,
and Litmus Test validation. AI generation remains outside scope.
