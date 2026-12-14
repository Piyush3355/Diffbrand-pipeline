# Differentiator Matrix: product understanding

Reviewed 2026-12-11, before automation. This is the product model used to refine the QA plan. It distinguishes displayed business rules, live read-only observations and client implementation evidence. It does not claim that every server-side rule, version transition or downstream effect has been executed.

## Purpose and user decisions

The Matrix maps the value a brand offers into a hierarchy, explains how that value differs from competitors, classifies its innovation, and expresses the customer-facing Position. Its hierarchy and content are used elsewhere through Matrix item links, so changing structure or deleting an item can affect more than this screen.

Four concepts must be kept separate:

| Concept | Meaning | Implication for QA |
|---|---|---|
| Item Type | Flagship, Product, Service, Value, Department, Category, Resource or Commitment | These classify the item; they are not the hierarchy levels. Only Flagship has a verified special level restriction. |
| Level | L1 broad item; L2 beneath L1; L3 beneath L2 | Verify parents, descendant paths, labels and ordering together, not only visible indentation. |
| Statement Type | Description = common/table stakes; Differentiator = roughly one in four competitors offers it; Unique Mechanism = only this brand offers it, per UI guidance | These describe the competitive claim; changing the radio must not erase the statement. Tests cannot objectively validate the truth of a marketing claim. |
| Innovation | None, Incremental, Sustaining, Architectural, Disruptive, Radical | A separate classification from Statement Type; None is permitted before Innovation is supplied. No invented numeric range. |

Position consists of **Problem** (audience's problem in their words), **Teaching Concept** (how the solution reframes it as a lesson), and **Dream Outcome** (the audience's desired result). Optional Context supports the item; optional Innovation Justification explains its classification.

## Two dimensions of completion

1. Within each row: **Description → Innovation → Position**.
2. Within a branch: **L3 → L2 → L1**, completing descendants before their parent in the corresponding column.

These rules preserve an internally consistent value hierarchy. They affect manual editing and importing, not just AI generation buttons.

### Safe live observations

- Name is required. A three-space name produces `Enter a name for this item` and no save. Name has no observed HTML maximum; absence of a maximum is not itself a requirement.
- Selecting Flagship in an unsaved L2 form resets Level to 1, removes its parent selection and disables the level selector.
- L2 parent choices are L1 rows. Client code also limits L3 parents to L2 rows.
- Innovation is initially disabled without Description. A nonempty Description enables it. Choosing Innovation makes Description required.
- Position is initially disabled without Description and Innovation; both supplied unlock its fields.
- Entered Position is preserved when its Description prerequisite is cleared. The form warns to restore the prerequisites or clear Position. Automatically wiping entered data would be an incorrect expected result.
- Adding an L2 beneath existing, populated LexFlex with only a Name is rejected and routes to Content: the parent has Description, so its new child needs Description too.
- All these changes were unsaved. Requests capable of changing application data and all function/AI calls were blocked during inspection.

### Additional current client rules, to verify with owned fixtures later

- If any Position field is supplied, all three must be filled; otherwise clear all three. This requirement is explicit in the client's validation message.
- New children under ancestors with Description, Innovation or Position must provide the corresponding content too. A populated parent cannot become inconsistent just because a new empty child was added.
- Clearing a descendant's column can be rejected while an ancestor still has that column. Reverse completion order matters: clear the populated ancestor first.
- Existing completed content may remain editable while newly filling a blocked column is prevented. Do not equate every blocked generation control with a completely locked row.

These client rules explain the relevant negative cases. Approved owned-fixture tests subsequently verified completion/clearing dependencies, real move rejection and persisted relationships. These Manager UI flows do not establish server-side role enforcement or every structural variant; see the coverage mapping.

## Default, segment overrides and legacy personas

The hierarchy belongs to the Matrix version. Manual Add creates an item shared by every segment; choosing a segment is not equivalent to creating a separate private hierarchy.

Content and Position can differ by target:

| Scope | Resolution and editing model | Key risk |
|---|---|---|
| Default | Shared content used when a segment has no own override | Updating Default may change what all inheriting segments display. |
| Segment content | Explicit per-item values override Default. Current resolver distinguishes `null`/absent from an explicit empty string. | Clearing an override and removing an override are different actions. Do not assert that every empty value automatically inherits Default. |
| Segment Position | A Position targeted to the group overrides the `all` Position. | Preserve target relations; do not overwrite the all-segments Position when editing one segment. |
| Revert to Default | Removes the segment override so inheritance resumes. Content and Position have separate paths. | Reversion can write immediately; it is not simply an unsaved form reset. |
| Legacy persona Position | Existing persona-targeted Position records are separately represented; migration/copy flows exist. | Do not manufacture a normal persona creation workflow or invoke migration/activation as a test-data shortcut. |

Live existing-row copy confirms `Default's values, used by every segment unless it has its own override`. Approved fixture inspection subsequently verified that **Draft** exposes Candidate segments; Active uses active segments. Two owned Candidates therefore provide safe target fixtures without activation or paid AI. The automated cross-target workflow passed: A custom content/Position survives Default edits, B inherits Default, Cancel preserves customization, and separate Content/Position reverts restore inheritance without changing Active. Innovation's displayed guidance says it is diagnosed independently per segment; these tests do not claim automatic Innovation roll-up coverage. Explicit-empty override semantics remain separate from removing an override.

The client also computes differences between Default Innovation and per-segment classifications. Roll-up UI and the exact eligible target population need separate inspection before expected results are assigned.

## Structural moves

Displayed Matrix rules define the following behavior:

- Drop onto L1: become its L2. Onto L2: become its L3. Onto L3: become an L3 sibling. The Promote banner creates an L1 section.
- Dropping on an L1 top/bottom edge reorders the whole section; dropping in its middle nests it.
- Flagships are pinned at L1 and cannot be reordered.
- No self-parenting or descendant cycles. A parent with children cannot become L3. L1 with L3 descendants cannot be nested. The only L1, or the only L2 moving down to L3, cannot be moved.
- A move under a populated parent requires matching completion in the moved item and its descendants.
- Keyboard drag: Space to pick up, arrows to move, Space to drop, Escape to cancel.

Verify structural moves using complete before/after subtree IDs, parents, paths, order and content. A visually successful drop alone is insufficient.

## Versions and side effects

| Operation | Current evidence | QA handling |
|---|---|---|
| Active | Current published/live version; other modules' item service selects active Matrix | Editing Active can affect downstream consumers immediately. |
| Clone to Draft | Writes immediately if no Draft exists; copies item/Position/target/override records with new IDs and remaps parents | Approved manual clone/isolation executed with verified restoration. Confirmed defect: copied paths retain Active IDs although parent IDs remap. Legacy empty paths are preserved, not treated as defects. |
| Replace Draft | Confirmation explicitly discards existing Draft changes and replaces them with Active; Active is preserved | Cancel and exact preservation verified. Replacement confirmation/publication remains unexecuted. |
| Archived | Old version selector; client disables editing; restore-as-Draft path exists | Client lock is not proof of server authorization. Do not restore an old version during discovery. |
| Promotion/publication | Not exercised or fully traced | Remains unresolved; no automatic assumption that Draft creation publishes or that promotion is free of downstream changes. |

Clone code writes multiple linked resources. Copy failure/partial persistence is a credible integrity risk, but no failure-injection scenario is approved or executed. Draft creation is not AI generation; explicit generation controls remain restricted independently.

## Import, export and linked data

Import CSV opens a `.csv` file chooser directly, not a modal. Download Sample File is a client-created CSV and was downloaded without importing it.

Sample columns: Type, Level, L1, L2, L3, Statement Type, Description Statement, Innovation, Context, Problem, Teaching Concept, Dream Outcome. Client parser requires the first nine headers; Position columns are additional. It recognizes the old header aliases Differentiator Type / Differentiator Statement. It validates row shape, accepted enum values, hierarchy names/parent relationships and completion order before writes. Current file handling rejects extensions other than `.csv` and files greater than 5,242,880 bytes; that is observed implementation, not an independently approved product limit. Verify parser compatibility of the downloaded example instead of assuming sample data is valid.

Import can write items plus targeted content and Positions into the selected version. The import path uses multiple requests; an apparent success toast alone does not establish complete persistence or preservation of pre-existing items. Selected-row export exists in the client. CSV quoting, hierarchy round-trip and spreadsheet formula handling should be scoped after safe owned export/import inspection, not presumed from file extension.

Deletion code checks linked usage in Offer Core, campaigns, components and content; Position targets and descendant rows are also involved. Bulk deletion UI explicitly warns about deleting children of selected parents. The exact per-item reference policy remains unexecuted; no assumptions about blocking versus unlinking or server cascades should enter tests yet.

## Data ownership and restoration

Current observed entities: brand → Matrix versions → differentiator items → segment-value overrides and Position statements → Position targets (`all`, group, persona). Items also carry parent ID, path, sort order and L1/L2/L3 labels. Matrix `matrix_data` is maintained alongside normalized rows; restoring just one representation risks inconsistency. Downstream links to Matrix item IDs need preservation.

Mutating automation must snapshot these related resources before fixture creation, operate on uniquely owned data, restore in finally, stop delayed UI writes, delete owned dependent rows first, and compare original state after reload. Only BISCUIT-Auto/Manager is authorized. Server role/tenant enforcement and other roles remain coverage gaps.

## Evidence and open decisions

Evidence: live authorized Matrix and unsaved Add/Edit dialogs on 2026-12-11; displayed Matrix rules; downloaded sample header; current public client bundles `DifferentiatorMatrix-BcTR1QJ_.js`, `useMatrixStorage-D3hKl41k.js`, `useMatrixItems-C9U27Qq9.js`, `useQuestionnaires-CdkLmZfL.js`; current source-workbook mappings in [the plan](test-plan.md). Client source explains behavior but does not replace approved business requirements or prove backend validation.

Before each later submodule, resolve its remaining gaps: target eligibility/roll-up rules, publication transitions, exact linked-delete behavior, import persistence/transaction policy, or role permissions. Do not treat this document as a claim that restricted AI and unavailable multi-target workflows were tested.

The relevant risk priorities are dependency integrity, Default/override isolation, subtree/version preservation and safe import/deletion. Cosmetic regressions remain covered where sourced, but do not define module completeness.
