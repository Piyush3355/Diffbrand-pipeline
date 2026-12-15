# Confirmed Campaign regression

## CAMPAIGNS-SEARCH-001: stale page-2 search response replaces the correct result

Independently reproduced on BISCUIT-Auto on 2026-12-15 using owned Draft Campaigns. Local issue ID, unfiled; no Jira issue was created. No AI was invoked.

Ordinary search from page 1 works. This defect concerns narrowing the search while on page 2, where the result requires the pagination offset to reset to zero.

1. Have eleven Draft Campaigns matching one search prefix.
2. Search for that prefix, then select page 2 (one matching row).
3. Replace the search with the full exact name of one matching Campaign.
4. Observe two `brand_campaigns` requests for the new search: offset `0` returns the Campaign; offset `10` returns an empty array.
5. Depending on completion order, the correct Campaign appears and is subsequently replaced by “No campaigns found.” The same exact search from page 1 finds it.

Expected: changing the search resets the page and keeps the newest valid result. An obsolete page request must not replace the current result.

Observed: an empty offset-10 response overwrites the correct offset-0 result. The ordinary headed test reproduced the settled empty state even after waiting 15 seconds for the exact row. Independent controlled verification first displayed the correct row, then released the real pending offset-10 response unchanged and observed the empty state. Only response timing was controlled; no response data or status was fabricated.

Evidence:

- `artifacts/reports/campaigns/pagination-stale-response-proof-2026-12-15.png`
- `artifacts/reports/campaigns/pagination-stale-response-proof-2026-12-15.json`
- `artifacts/reports/campaigns/pagination-search-order-2026-12-15.json`

Automation: `test_pagination_over_ten_owned_drafts_preserves_search_results` first verifies both pages, all eleven IDs, page-1 exact search and search restoration. It then holds the real old-page response until the correct row appears and releases it. Only the confirmed overwrite raises `CampaignSearchStaleResponse`, covered by `strict=True` XFAIL. Ordinary validation, HTTP, unrelated rendering and restoration failures remain failures. A fixed outcome prompts marker review through strict XPASS.

Maintenance also corrected two test issues: response waits now match the exact search term/brand/offset/limit rather than just a shared prefix, and the DOM is not read a second time after its assertion.

Each mutating run snapshots the brand and restores in `finally`. Temporary Drafts were removed and baseline comparisons passed. The existing Offer Core was preserved.
