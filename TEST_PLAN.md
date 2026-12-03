# DiffBrand QA Automation - Test Plan

## Approach: Module by Module, Feature by Feature

Start with **Brand Brief** → **Contact Info** → **Business Profile** → then move to next module.

---

## Phase 1: Brand Brief Module

### 1.1 Contact Information (Contact Info)

| Test Case | Description | Priority | Status |
|-----------|-------------|----------|--------|
| TC_BB_CI_001 | Valid business name saves successfully | P0 | ☐ |
| TC_BB_CI_002 | Empty business name shows required error | P0 | ☐ |
| TC_BB_CI_003 | Short name updates sidebar branding | P1 | ☐ |
| TC_BB_CI_004 | Valid URL (https://) saves as clickable link | P0 | ☐ |
| TC_BB_CI_005 | Invalid URL (no TLD) shows format error | P0 | ☐ |
| TC_BB_CI_006 | Address field accepts alphanumeric + special chars | P1 | ☐ |
| TC_BB_CI_007 | Locations field parses multi-city input | P1 | ☐ |
| TC_BB_CI_008 | Hours field retains custom text format | P1 | ☐ |
| TC_BB_CI_009 | Social: valid Instagram URL activates icon | P1 | ☐ |
| TC_BB_CI_010 | Social: platform mismatch warns (FB URL in TikTok) | P2 | ☐ |
| TC_BB_CI_011 | Social: blank URL allowed (no broken icon) | P2 | ☐ |
| TC_BB_CI_012 | Social: long Google Maps Place ID URL accepted | P2 | ☐ |
| TC_BB_CI_013 | Points of Contact: valid name + email creates card | P1 | ☐ |
| TC_BB_CI_014 | Points of Contact: invalid email rejected | P0 | ☐ |
| TC_BB_CI_015 | Points of Contact: 10-digit phone accepted | P1 | ☐ |
| TC_BB_CI_016 | Points of Contact: excessive phone digits rejected | P1 | ☐ |
| TC_BB_CI_017 | Points of Contact: primary checkbox toggles correctly | P1 | ☐ |

### 1.2 Business Profile

| Test Case | Description | Priority | Status |
|-----------|-------------|----------|--------|
| TC_BB_BP_001 | Annual Revenue accepts "1 Million" text | P1 | ☐ |
| TC_BB_BP_002 | Employee Count accepts positive integer (54) | P0 | ☐ |
| TC_BB_BP_003 | **Employee Count REJECTS negative (-10)** | P0 | ☐ |
| TC_BB_BP_004 | Year Founded accepts valid year (2018) | P0 | ☐ |
| TC_BB_BP_005 | **Year Founded REJECTS future year (2035)** | P0 | ☐ |
| TC_BB_BP_006 | **Year Founded REJECTS negative (-13)** | P0 | ☐ |
| TC_BB_BP_007 | Avg Contract Value accepts text ("12 months") | P1 | ☐ |
| TC_BB_BP_008 | Avg Customer LTV parses "$" symbol | P1 | ☐ |
| TC_BB_BP_009 | Operational Notes saves markdown + line breaks | P1 | ☐ |
| TC_BB_BP_010 | **Current Client Count REJECTS negative (-7)** | P0 | ☐ |

### 1.3 Industry / Competitors

| Test Case | Description | Priority | Status |
|-----------|-------------|----------|--------|
| TC_BB_IN_001 | Add industry tag creates custom tag | P1 | ☐ |
| TC_BB_IN_002 | Add competitor with URL creates clickable card | P1 | ☐ |
| TC_BB_IN_003 | Long competitor notes accepted without layout break | P2 | ☐ |
| TC_BB_IN_004 | **Enforce max 2 competitors (block 3rd)** | P1 | ☐ |
| TC_BB_IN_005 | Competitor name required before save | P1 | ☐ |

### 1.4 Customers (TAM/SAM/SOM)

| Test Case | Description | Priority | Status |
|-----------|-------------|----------|--------|
| TC_BB_CU_001 | TAM Monetary accepts "425 billion" text | P1 | ☐ |
| TC_BB_CU_002 | TAM Population auto-formats with commas | P1 | ☐ |
| TC_BB_CU_003 | **Population REJECTS negative (-500)** | P0 | ☐ |
| TC_BB_CU_004 | TAM Growth Rate accepts decimal (3.5) | P1 | ☐ |
| TC_BB_CU_005 | Population Unit applies label correctly | P2 | ☐ |
| TC_BB_CU_006 | Confidence Score accepts decimal (0.8) | P2 | ☐ |
| TC_BB_CU_007 | SOM Growth Rate accepts high decimal (37.5) | P2 | ☐ |

### 1.5 Products & Services

| Test Case | Description | Priority | Status |
|-----------|-------------|----------|--------|
| TC_BB_PS_001 | Add Product with correct badge | P1 | ☐ |
| TC_BB_PS_002 | Add Service with correct badge | P1 | ☐ |
| TC_BB_PS_003 | Empty product name blocks save | P1 | ☐ |
| TC_BB_PS_004 | Delete product removes from UI immediately | P1 | ☐ |

### 1.6 Identity & Design Vocab

| Test Case | Description | Priority | Status |
|-----------|-------------|----------|--------|
| TC_BB_ID_001 | Value Discipline dropdown selects correctly | P1 | ☐ |
| TC_BB_ID_002 | Markdown toolbar formats Purpose (bullets) | P1 | ☐ |
| TC_BB_ID_003 | Value Discipline optional - save works without | P2 | ☐ |
| TC_BB_ID_004 | HTML in Vision sanitized (XSS prevention) | P0 | ☐ |
| TC_BB_ID_005 | Hyperlink in Mission saves + clickable in view | P1 | ☐ |
| TC_BB_ID_006 | Core Values: add row with title + description | P1 | ☐ |
| TC_BB_ID_007 | Core Values: empty title blocks save | P1 | ☐ |
| TC_BB_ID_008 | Core Values: max limit enforced (10 rapid adds) | P2 | ☐ |
| TC_BB_ID_009 | Cancel discards all typed data | P1 | ☐ |
| TC_BB_DV_001 | Designs You Love: URL + comment adds to list | P2 | ☐ |
| TC_BB_DV_002 | Designs You Love: URL only (no comment) works | P2 | ☐ |
| TC_BB_DV_003 | Designs You Love: plain text URL rejected | P1 | ☐ |
| TC_BB_DV_004 | Designs You Love: empty URL blocked | P1 | ☐ |
| TC_BB_DV_005 | Designs You Don't Love tab works separately | P2 | ☐ |
| TC_BB_DV_006 | Color field rejects "Blue" (requires HEX/RGB) | P1 | ☐ |

### 1.7 Assets (Visual Brand Standards)

| Test Case | Description | Priority | Status |
|-----------|-------------|----------|--------|
| TC_BB_AS_001 | Upload 5MB PNG - saves + thumbnail | P1 | ☐ |
| TC_BB_AS_002 | **15MB PDF REJECTED (max 10MB)** | P0 | ☐ |
| TC_BB_AS_003 | **.exe/.mp4 REJECTED (invalid type)** | P0 | ☐ |
| TC_BB_AS_004 | Title without file shows required error | P1 | ☐ |
| TC_BB_AS_005 | Delete (X) removes row from modal | P1 | ☐ |
| TC_BB_AS_006 | Slogan saves text accurately | P1 | ☐ |
| TC_BB_AS_007 | Elevator Pitch markdown renders in UI | P1 | ☐ |
| TC_BB_AS_008 | **Elevator Pitch >25 words warns/truncates** | P1 | ☐ |
| TC_BB_AS_009 | Signal + Competitive Advantage save without loss | P1 | ☐ |

### 1.8 Objections & Blockers

| Test Case | Description | Priority | Status |
|-----------|-------------|----------|--------|
| TC_BB_OB_001 | All 3 required fields (Type, Objection, Address) save | P1 | ☐ |
| TC_BB_OB_002 | Empty Type blocks save (red asterisk) | P1 | ☐ |
| TC_BB_OB_003 | Empty Objection blocks save | P1 | ☐ |
| TC_BB_OB_004 | Empty "How You Address" blocks save | P1 | ☐ |
| TC_BB_OB_005 | Segment dropdown tags objection correctly | P2 | ☐ |
| TC_BB_OB_006 | Matrix Item dropdown tags correctly | P2 | ☐ |
| TC_BB_OB_007 | Campaign dropdown maps correctly | P2 | ☐ |
| TC_BB_OB_008 | Special chars in Objection accepted | P2 | ☐ |
| TC_BB_OB_009 | 5000 chars in "How You Address" accepted/truncated safely | P2 | ☐ |
| TC_BB_OB_010 | Archived campaign hidden from dropdown | P2 | ☐ |
| TC_BB_OB_011 | Cancel without save discards safely | P1 | ☐ |


## Phase 2: Brand Core Module (after Brand Brief complete)

### 2.1 Description
- TC_BC_001-004: Edit, clear, long text, AI regenerate

### 2.2 Identity
- TC_BC_005-006: Value Discipline sync with Brand Brief

### 2.3 Core Values
- TC_BC_007-012: CRUD, duplicates, HTML sanitization

### 2.4 Mission/Vision
- TC_BC_013-016: Markdown rendering (bullets, numbered, clear)

### 2.5 Archetypes
- TC_BC_017-025: Mix math (100%), boundaries, traits CRUD, primary switch

### 2.6 Tone of Voice
- TC_BC_026-031: Max 7 cards, delete, empty title, emojis, long text

### 2.7 Litmus Test
- TC_BC_032-038: Tab switching, CRUD, examples, validation, XSS

### 2.8 Talk to Brand
- TC_BC_039-043: Launch, query accuracy, empty prompt, global modals

---

## Test File Structure (to create)

```
src/modules/brand_brief/tests/
├── test_contact_info.py          # 1.1 Contact Information
├── test_business_profile.py      # 1.2 Business Profile  
├── test_industry_competitors.py  # 1.3 Industry
├── test_customers.py             # 1.4 Customers (TAM/SAM/SOM)
├── test_products_services.py     # 1.5 Products & Services
├── test_identity.py              # 1.6 Identity
├── test_design_vocab.py          # 1.6 Design Vocab
├── test_assets.py                # 1.7 Assets
├── test_objections_blockers.py   # 1.8 Objections
├── test_global_modals.py         # 1.9 Global Modals
└── conftest.py                   # Brand Brief specific fixtures
```

---

## Execution Order

1. **Start**: `test_contact_info.py` - TC_BB_CI_001 through TC_BB_CI_017
2. **Then**: `test_business_profile.py` - TC_BB_BP_001 through TC_BB_BP_010
3. **Then**: `test_assets.py` - TC_BB_AS_001 through TC_BB_AS_009 (file uploads)
4. **Then**: Remaining modules in order

---

## Running Tests

```bash
cd /home/sb-ubuntu/Documents/diffra-pipeline/diffbrand-qa-automation

# Run single test headed (visible browser)
E2E_HEADED=true E2E_ALLOW_MUTATIONS=true .venv/bin/python -m pytest \
  src/modules/brand_brief/tests/test_contact_info.py::test_tc_bb_ci_001 \
  -v --tb=short

# Run all contact info tests
E2E_HEADED=true E2E_ALLOW_MUTATIONS=true .venv/bin/python -m pytest \
  src/modules/brand_brief/tests/test_contact_info.py \
  -v --tb=short

# Run all Brand Brief tests
E2E_ALLOW_MUTATIONS=true .venv/bin/python -m pytest \
  src/modules/brand_brief/tests/ \
  -v --tb=short
```

---

## Notes

- **P0** = Critical (security, data loss, blocker)
- **P1** = High (core functionality)
- **P2** = Medium (edge cases, nice-to-have)

- All negative/boundary tests from your spreadsheets are included
- XSS/Security tests marked P0
- Known bugs from spreadsheets marked with **bold** as expected failures initially