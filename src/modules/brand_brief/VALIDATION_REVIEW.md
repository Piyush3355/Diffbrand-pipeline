# Brand Brief validation review — 2026-12-10

Target: BISCUIT-Auto (`bddZxE1Ds3ca1mxAO4Wx`), using the automation Manager
account. The user confirmed this is the only authorized test brand. The
other supplied brand URL returned Access Denied and was superseded.

## Corrections supported by current sources and live inspection

Sources: `Diffbrand test cases.xlsx` and `Diffbrand Bugs (1).xlsx` in the
parent workspace. Jira references below come from the workbook; live Jira
status was not queried.

| Scenario | Source | Current contract / automation correction |
|---|---|---|
| Negative client count | UI BUGS BUG_01, DIFFBRAND-879 | Inline validation and disabled Save; assert both rather than click disabled Save. |
| Year boundaries | UI BUGS BUG_03, DIFFBRAND-879; TC_BB_021/022, TC_134 | 1800 through current year. Test 1799 as rejection, 1800 as valid persistence, and calculate future year dynamically. |
| Negative employee count | UI BUGS BUG_04, DIFFBRAND-879; TC_BB_020 | Inline validation and disabled Save. |
| Zero employees | TC_132 | Source permits acceptance or a minimum error; current form accepts zero. Verify saved zero after reload. |
| Decimal employees | Integer field contract observed live | Inline whole-number validation. Do not expect a database 400 or clear network-guard failures. |
| Financial words | TC_BB_018/023, TC_131 | Current form rejects words/ranges. Put `1 Million` and `12 months` in rejection cases, not persistence data. |
| Financial negatives | TC_015/135 | Assert inline validation and disabled Save. |
| Currency and decimals | TC_137; current form placeholders | Use supported dollar prefix/thousands separators and decimal LTV. Test Unicode in Operational Notes. |
| Optional fields | TC_136 | Clearing is permitted; verify reload. Empty fields are omitted from the summary, so the smoke test cannot require their labels. |
| Injection strings | Security extension | Reject nonnumeric payloads in monetary fields; save inert XSS/SQL-like text in Operational Notes, check content and absence of executable nodes. This is not proof of backend SQL injection immunity. |

TC_BB_024 expects trailing-dollar input `10000$` to parse/format. The current
form rejects it. This remains a source/implementation discrepancy requiring
product confirmation; the supported-format persistence test does not cover
that exact scenario. No xfail is justified from a conflicting expectation alone.

## Existing coverage gaps

Assets file type/size regressions (UI BUG_05/06, DIFFBRAND-882;
TC_BB_046, 051–056), rich-text elevator formatting (TC_BB_058), and word-limit
behavior (TC_BB_059) require dedicated inspection and coverage. Existing text
and list CRUD tests do not establish complete Assets coverage.

Manual follow-up for TC_BB_024: sign in as the automation Manager, open
BISCUIT-Auto > Brand Brief > Business Profile, record original LTV, enter
`10000$`, and inspect validation. The sheet expects parsed/standard currency;
the observed form blocks Save. Cancel to discard. Resolve the intended
format with the product owner before choosing the regression expectation.

## Commands

Run from the repository, not its parent (the virtual environment is inside
the repository):

```bash
cd /home/sb-ubuntu/Documents/diffra-pipeline/diffbrand-qa-automation
rtk proxy env E2E_HEADED=true E2E_ALLOW_MUTATIONS=true DIFFBRAND_WORKSPACE=bddZxE1Ds3ca1mxAO4Wx .venv/bin/pytest -q src/modules/brand_brief/tests/test_business_profile.py
```

Mutating tests must run sequentially. Explicit workspace configuration now
overrides the login landing brand and invalidates a mismatched cached route.

## Verification results

- Business Profile: 23 distinct scenarios passed and one confirmed
  UI BUGS BUG_42 xfailed, across the complete run and targeted reruns.
  The first run's negative-year message mismatch was corrected and rerun
  successfully. The strengthened populate-then-clear workflow also passed.
- The Markdown marker now accepts only the specific preference-persistence
  exception; unrelated assertion/network failures remain failures.
- A separate authenticated inspection confirmed the original empty Business
  Profile values and notes were restored.
- Assets: the originally reported persistence failure did not reproduce in
  the initial rerun. Live inspection found a positional locator targeting the
  signal input instead of a nonexistent extra pitch. Removed that locator,
  selected the current labeled fields, waited for save traffic to settle,
  and used retrying reload assertions. No Assets product defect is claimed.
- All six Assets tests passed after these changes. The persistence case now
  exercises 10-, 30-, and 60-second pitches. Every Assets mutation reloads
  after cleanup and compares its fields/lists against the original snapshot.
- Configuration checks confirmed explicit workspace selection and the
  optional default-login route behavior. `git diff --check` passed.

These results cover these two test files, not the full Brand Brief or Brand
Core suites. The source gaps listed above remain pending.
