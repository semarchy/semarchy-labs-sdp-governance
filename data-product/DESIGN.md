# GovernanceRules design
Status: Validated

## Purpose
Enterprise referential of the **standard data governance rules** that every MDM project of the
company must apply. The governance office authors and approves the rules; data product designers
(people, and AI design agents in Claude Code with the Semarchy plugin) read the rules that apply
to what they are designing through the **data product MCP server**, and cite the rule codes in
their design.

Typical use: before changing a business data product (for example a Customer or Product
model), the design agent queries this data product for the rules applicable to the domain, the
classification and the attribute types it touches, then derives the rules and attributes to add,
citing the rule codes. Not a native policy catalog: a data product built on SDP, consumed through MCP.

Out of scope: compliance tracking (which data product applies which rule), exceptions and
waivers, matching, Customer 360, operational data quality, observability, agent audit, Purview.

## Structuring decisions
- Label language: English
- Name: GovernanceRules   - Platform: SaaS   - CLI: sem-design 2.2.0
- Guidelines: plugin default
- Repository: this data product in `plugins/sdp-governance/data-product/`, model in `src/GovernanceRules`.
- Brand direction from the user: blue moodboard, professional and efficient.
- Content: generic rules anchored on existing regulations and standards (GDPR, ISO 3166, ISO 8000…),
  in English, no specific company, plus a pharma extension scoped to pharma domains (H15, H16).

## Sources
| Feed | Publisher code | What |
|---|---|---|
| Governance app (authoring, workflows) | GOV | Rules, policies, scopes, citations created and changed by the governance office (H01) |
| Initial corpus load (REST loads API) | SEED | The starting corpus: reference lists and ~50 rules (H01) |

## Personas
| Persona | Role name (exact) | Use cases | CRUD | Views | Tasks |
|---|---|---|---|---|---|
| Governance owner (Chief Data Officer office) | `GovernanceOwner` | Approves or rejects new, changed and retired rules; owns policies | R, approve | All rules, policies, My tasks | Approve rule, approve retirement |
| Governance steward (rule author) | `GovernanceSteward` | Drafts rules, scopes and citations; maintains reference lists; submits for approval | C, R, U | All rules, drafts, references | Rework a rejected rule |
| Data product designer | `GovernanceReader` | Browses approved rules in the app | R (approved only) | Approved rules, references | — |
| AI design agent (MCP client) | `GovernanceAgent` | Reads approved, in-force rules and reference lists through MCP, no write (H03) | R (approved, in force) | Named queries, entities through MCP | — |

## Entities

- **GovernanceGapRequest**: a contribution request of a data quality audit (missing rule with no rule written, unclear rule, missing attribute type, other): key RequestKey, Status SUBMITTED → IN_REVIEW → ACCEPTED, REJECTED or DUPLICATE. Loaded by CONTRIBUTION_INTAKE, reviewed in Contribution review (see § Contributions).
All entities are **basic** (authored master and reference data, no matching) (H04). Codes are
natural keys entered by the user, immutable (H05).

| Entity | Kind | Key | Main attributes | Publishers |
|---|---|---|---|---|
| GovernanceRule | Basic | Code (e.g. `PRIV-003`) | Title, Statement (normative text), Rationale, RequirementLevel (MUST/SHOULD/MAY), Category, ImplementationPattern, ImplementationGuidance, Example, LifecycleStatus, EffectiveDate, RetirementDate, ApprovedOn, ApprovedBy, → Policy, → Owner body | GOV, SEED |
| GovernancePolicy | Basic | Code (e.g. `POL-PRIV`) | Name, Description, Purpose, → Owner body, LifecycleStatus | GOV, SEED |
| RuleScope | Basic | ID (sequence) | → Rule, → DataDomain (optional), → DataClassification (optional), → BusinessAttributeType (optional) | GOV, SEED |
| RuleCitation | Basic | ID (sequence) | → Rule, → Regulation, Article / clause (e.g. `Art. 5(1)(e)`), Note | GOV, SEED |
| RuleImplementation | Basic | ID (natural: rule\|data product\|object type\|object) | → Rule, Data product, Object type, Object, Business name, Definition, Source file, Scanned on | REPO (scan of the data product repository, `tools/scan_rule_implementations.py`) |
| Regulation | Basic | Code (e.g. `GDPR`, `ISO-3166-1`) | Name, Type (regulation, standard, framework), Issuer, Jurisdiction, URL, Description | GOV, SEED |
| DataDomain | Basic | Code (e.g. `CUSTOMER`) | Name, Description | GOV, SEED |
| DataClassification | Basic | Code (e.g. `PERSONAL`) | Name, Description, SensitivityRank (1 public … 5 special category) | GOV, SEED |
| BusinessAttributeType | Basic | Code (e.g. `EMAIL`) | Name, Description, → Default classification, → Reference standard (Regulation), FormatPattern (regex), Example | GOV, SEED |
| GovernanceBody | Basic | Code (e.g. `DPO`) | Name, Type (council, office, role), Contact email, Description | GOV, SEED |

**Applicability (decided):** domain + classification + attribute type. One `RuleScope` row is a
combination of the three, each optional: an empty dimension means "any". A rule has one or more
scope rows, and applies when any of its rows matches (H06).

## References
| From | To | Role names | Owned (cascade) or lookup |
|---|---|---|---|
| GovernanceRule | GovernancePolicy | Policy / Rules | Lookup (restrict delete) |
| GovernanceRule | GovernanceBody | OwnerBody / OwnedRules | Lookup |
| GovernancePolicy | GovernanceBody | OwnerBody / OwnedPolicies | Lookup |
| RuleScope | GovernanceRule | Rule / Scopes | Owned (cascade) |
| RuleScope | DataDomain | DataDomain / RuleScopes | Lookup |
| RuleScope | DataClassification | DataClassification / RuleScopes | Lookup |
| RuleScope | BusinessAttributeType | AttributeType / RuleScopes | Lookup |
| RuleCitation | GovernanceRule | Rule / Citations | Owned (cascade) |
| RuleCitation | Regulation | Regulation / Citations | Lookup |
| RuleImplementation | GovernanceRule | Rule / Implementations | Owned (cascade) |
| BusinessAttributeType | DataClassification | DefaultClassification / AttributeTypes | Lookup |
| BusinessAttributeType | Regulation | ReferenceStandard / AttributeTypes | Lookup |

## Label glossary
| Concept | Label | Plural | Short form (tabs, columns) |
|---|---|---|---|
| GovernanceRule | Governance rule | Governance rules | Rule |
| GovernancePolicy | Policy | Policies | Policy |
| RuleScope | Rule scope | Rule scopes | Scope |
| RuleCitation | Citation | Citations | Citation |
| RuleImplementation | Implementation | Implementations | Implementation |
| Regulation | Regulation or standard | Regulations and standards | Regulation |
| DataDomain | Data domain | Data domains | Domain |
| DataClassification | Data classification | Data classifications | Classification |
| BusinessAttributeType | Attribute type | Attribute types | Attribute type |
| GovernanceBody | Governance body | Governance bodies | Owner |
| RequirementLevel | Requirement level | — | Level |
| LifecycleStatus | Status | — | Status |
| ImplementationPattern | Implementation pattern | — | Pattern |
Register: formal, imperative rule statements in RFC 2119 style (MUST, SHOULD, MAY).

## Reference data and lists of values (H07)
- **RequirementLevel** (LOV): MUST, SHOULD, MAY.
- **LifecycleStatus** (LOV): DRAFT, IN_REVIEW, APPROVED, RETIREMENT_REQUESTED, RETIRED.
- **RuleCategory** (LOV): DATA_QUALITY, PRIVACY, SECURITY_ACCESS, RETENTION, REFERENCE_DATA,
  IDENTITY_MATCHING, METADATA_DOCUMENTATION, AI_USAGE, STEWARDSHIP, MODELING_CONVENTIONS. The code
  prefix of a rule follows its category (DQ-, PRIV-, SEC-, RET-, REF-, MDM-, META-, AI-, STW-, MOD-).
- **ImplementationPattern** (LOV): how a designer implements the rule in a data product —
  VALIDATION, ENRICHER, PRIVILEGE_ROW_FILTER, MATCHING_SURVIVORSHIP, WORKFLOW, RETENTION_POLICY,
  DESCRIPTION_AI_INSTRUCTION, NAMING_CONVENTION, REFERENCE_ENTITY.
- **RegulationType** (LOV): REGULATION, STANDARD, FRAMEWORK, INTERNAL.
- **GovernanceBodyType** (LOV): COUNCIL, OFFICE, ROLE.
- Reference entities (managed data, they carry descriptions and relationships): DataDomain,
  DataClassification, BusinessAttributeType, Regulation, GovernanceBody.

## Data quality (H08, lightened)
Validations:
- Mandatory attributes (rule: Code, Title, Statement, RequirementLevel, Category, LifecycleStatus;
  names and codes on every reference entity).
- RetirementDate is after EffectiveDate.
- An approved rule has at least one scope row (otherwise ApplicableRules never returns it).
Enrichers:
- `InForce` (computed): status APPROVED and EffectiveDate ≤ today and (no RetirementDate or > today).
  Kept because the agent row filter and the named queries rely on it, not as a quality check.
No matching, no survivorship (basic entities). No parent value computed from children.

## Processes (H09)
- One **Rule review** workflow covers creation, change and retirement. The steward starts it on a
  rule and sets the requested outcome (approve the new or changed rule, or retire it with a
  reason and a retirement date); the status goes to IN_REVIEW (or RETIREMENT_REQUESTED). The
  GovernanceOwner approves (status APPROVED or RETIRED, ApprovedOn and ApprovedBy set) or rejects
  back to the steward with a comment. Email notification to the owner.
- Versions: the rule is historized; the history tab shows each approved version (no version
  attribute).
- Reference lists (domains, classifications, attribute types, regulations, bodies): edited by the
  steward directly, without workflow.

## Navigation (H10)
Application **Governance Rules**:
- Rules: All rules, In force, In review, Drafts, Retired — by category and by level.
- Policies (with their rules).
- Applicability: Data domains, Data classifications, Attribute types (each lists the rules that
  apply).
- Regulations and standards (each lists the rules that cite it).
- Governance bodies.
- My tasks; global search on rule code, title and statement.
Rule form: tabs Definition, Implementation, Scope, Citations, History.

## Consumption by AI agents (H11)
Named queries exposed by the MCP server, each with an `AI agent instructions:` description:
- `ApplicableRules(domain, classification, attributeType)` — in-force rules that apply, with
  statement, level, pattern, guidance, citations. The main entry point for the design agent.
- `RuleDetail(code)` — one rule with its scopes and citations.
- `RulesByCategory(category)` — in-force rules of a category.
- `RuleChecklist(domain, classifications, attributeTypes)` — compact checklist for a whole change in one
  call: comma-separated classification and attribute type lists, code, title, level, pattern, guidance and
  scope rows only (added after the first MCP test: ApplicableRules answers were ~55 KB per attribute type).
- `AttributeTypeCatalog()` — attribute types with default classification, format and reference
  standard, so the agent can classify a new attribute before asking for its rules.
The GovernanceAgent role only sees in-force rules (row filter), so a draft or retired rule can
never reach a design. GovernanceRule entity description with an `AI agent instructions:` paragraph:
query attribute types first, then applicable rules; cite each applied rule code in the
description of the object that implements it. The data product description is a short business
summary (it is the Data products catalog card text, hidden above about 1,000 characters).

## Dashboards
| Dashboard | Persona (role) | Question | Shows as |
|---|---|---|---|
| Governance coverage (H12) | GovernanceOwner, GovernanceSteward | How many rules by category and requirement level? How many in each status? Which domain × category pairs have no rule? | Dashboard tile in the application home: KPI row (in force, in review, drafts), bar chart by category × level, status donut, domain × category matrix |

## Brand
Direction: blue moodboard, professional and efficient. Chosen: **Quiet Harbor** — title bar
#243B53, primary #2F6690, accent #2A9D8F (fills and icons only), background #F2F5F8, surface
#FFFFFF, text #1B2733, muted #4B5D6E; IBM Plex Sans, IBM Plex Mono for rule codes; logo: circle
with a stylised scale and a sea-green centre dot. Kit in `resources/image-libraries/`.

- Source: generated kit (AI-drawn, fictitious brand), `resources/image-libraries/GovernanceRules/`; image library `GovernanceRules`.
- Palette: title bar #243B53 (white contrast), primary #2F6690 (`md:blue-grey`), secondary #2A9D8F (`md:teal`).
- Slots: avatar, logo, cover, favicon; tiles `tile-rules` (Rules folder), `tile-policies`, `tile-applicability` (folder), `tile-regulations`, `tile-bodies`, `tile-coverage` (Governance coverage dashboard).

## Demo components
| Component | In or Out | Reason |
|---|---|---|
| Application (navigation, business views) | In | Governance office authors and browses rules (H14) |
| Forms and steppers | In | Rule form and a "New rule" stepper: definition, implementation, scopes, citations (H14) |
| Workflows | In | Approval workflow Draft → Approved → Retired (decided) |
| Dashboards | In | One simple coverage dashboard for the governance owner (H12) |
| Branding | In | Blue, professional direction from the user (H13) |
| AI readiness and named queries | In | Core of the use case: MCP consumption by design agents |
| Demo data | In | ~50 rules anchored on real regulations, loaded once (H15) |
| Certification job for loads | In | Needed for the corpus load and authoring (demo-ready floor) |

## Corpus outline (H15, H16)
Generic core: ~50 rules over the 10 categories, ~20 regulations and standards, 8 domains,
6 classifications, ~20 attribute types.
Pharma extension: ~12-15 rules anchored on 21 CFR Part 11, EU GMP Annex 11, IDMP (ISO 11615,
ISO 11616), HIPAA and the US Physician Payments Sunshine Act, scoped only to pharma domains
(MEDICINAL_PRODUCT, HCP, CLINICAL_SITE) and attribute types (NDC, NPI…), so they reach a design
only when it covers those domains. No industry dimension in the model.
The corpus is shown to the user before it is loaded.
Generic anchors: Anchors: GDPR, CCPA/CPRA, EU AI Act, ISO 3166-1, ISO 4217, ISO 639, ISO
8601, ITU-T E.164, ISO 13616 (IBAN), ISO 17442 (LEI), GS1 GTIN, ISO 8000, ISO/IEC 11179, ISO/IEC
27001, BCBS 239, Canada Consumer Packaging and Labelling Act and Quebec Charter of the French
Language (Bill 96), DAMA-DMBOK (framework). Rules written so a design agent can derive design decisions from them, e.g.
country codes validated against the managed ISO 3166 reference; product descriptions required in
the official languages of each market sold (Canada: English and French); every new attribute
documented for people and AI agents; personal data attributes hidden from roles without a need
to know.

## Hypotheses
| Id | Suggestion | Status | Decided by |
|---|---|---|---|
| H01 | Two publishers: GOV (app authoring) and SEED (initial corpus load) | accepted | user 2026-11-16 |
| H02 | Four personas and roles: GovernanceOwner, GovernanceSteward, GovernanceReader, GovernanceAgent | accepted | user 2026-11-16 |
| H03 | Dedicated GovernanceAgent role for the MCP client, row-filtered to in-force rules | accepted | user 2026-11-16 |
| H04 | All entities basic (no matching) | accepted | user 2026-11-16 |
| H05 | Natural immutable codes as keys (rule, policy, regulation, domain, classification, attribute type, body); sequence IDs for scopes and citations | accepted | user 2026-11-16 |
| H06 | Applicability as one RuleScope association, three optional references, rows OR-ed, empty dimension = any | accepted | user 2026-11-16 |
| H07 | Lists of values for level, status, category, pattern, regulation type, body type; reference entities for domain, classification, attribute type, regulation, body | accepted | user 2026-11-16 |
| H08 | Data quality lightened to mandatory fields and date consistency, plus the computed InForce flag | accepted | user 2026-11-16 |
| H09 | One Rule review workflow (create, change, retire) approved by GovernanceOwner; history instead of a version attribute; reference lists without workflow | accepted | user 2026-11-16 |
| H10 | One application, navigation and rule form as listed in Navigation | accepted | user 2026-11-16 |
| H11 | Four named queries for MCP, agent row filter, data product AI agent instructions | accepted | user 2026-11-16 |
| H12 | One simple coverage dashboard (category × level, status, domain × category) | accepted | user 2026-11-16 |
| H13 | Three blue branding directions proposed at the branding step, user chooses before any drawing | accepted | user 2026-11-16 |
| H14 | Application, forms and a "New rule" stepper In | accepted | user 2026-11-16 |
| H15 | Generic corpus (~50 rules) anchored on the listed regulations, rules seeded to support design-agent use cases, plus a pharma extension | accepted | user 2026-11-16 |
| H16 | Pharma rules scoped by dedicated pharma domains and attribute types, no industry dimension | accepted | user 2026-11-16 |

## Decision log
- 2026-11-16: Applicability = data domain + data classification + attribute type (user).
- 2026-11-16: No compliance tracking and no exceptions or waivers in the MVP (user).
- 2026-11-16: Generic content anchored on existing regulations, English; sector only if too thin (user).
- 2026-11-16: Name GovernanceRules, labels in English, SaaS, plugin default guidelines, brand direction blue / professional / efficient (user).
- 2026-11-16: Publishers GOV and SEED (H01), four roles (H02), GovernanceAgent row-filtered to in-force rules (H03), accepted by the user.
- 2026-11-16: All entities basic (H04), natural immutable codes as keys (H05), LOVs vs reference entities split (H07), accepted by the user.
- 2026-11-16: Applicability as one combined RuleScope association, empty dimension = any, rows OR-ed (H06), because it can express "Email only in Customer, Phone everywhere".
- 2026-11-16: Data quality lightened to mandatory fields and date consistency (H08); InForce kept as a computed flag for the agent filter.
- 2026-11-16: One Rule review workflow for creation, change and retirement instead of two (H09), chosen by the user.
- 2026-11-16: Navigation accepted as proposed (H10); the four named queries and the data product agent instructions accepted (H11).
- 2026-11-16: One simple coverage dashboard In instead of no dashboard (H12), chosen by the user.
- 2026-11-16: Three blue branding directions to be proposed before drawing (H13); application, forms and a New rule stepper In (H14), accepted by the user.
- 2026-11-16: Generic corpus plus a pharma extension (H15), chosen by the user to keep the door open for a pharma storyline.
- 2026-11-16: Pharma rules scoped through pharma domains and attribute types rather than an industry attribute (H16), accepted by the user.
- 2026-11-16: Brand direction Quiet Harbor chosen among three (H13), by the user.
- 2026-11-16: Roles GovernanceOwner, GovernanceSteward, GovernanceReader, GovernanceAgent defined; a dedicated AI agent user holds GovernanceAgent only, so the MCP connector sees in-force rules only (user).
- 2026-11-16: ApplicableRules: an omitted parameter now only matches scope rows where that dimension is empty, because a domain-only call returned pharma rules scoped by pharma attribute types (user). Redeployed through the tenant deployment URL so the data product is listed in the catalog (user).
- 2026-11-17: Named query RuleChecklist added (one call per change, compact output) and promoted first in the agent instructions, after the Person entity test showed 3 calls of ~55 KB each and offloaded rows (user).
- 2026-11-17: Workspace restructured as an sdp-accelerators use-case model (README, documentation/, resources/{demo-data, dashboards, image-libraries, platform-administration, ai-agents}, src/); certification job renamed INGEST_ALL -> INTEGRATE_ALL to match the library's load how-tos; one-line header comment on every SEML file (library guideline) (user).
- 2026-11-17: UI test defects fixed (user): RuleReview data scope now lists the child entities RuleScope and RuleCitation (`childEntities`), so the rule's certified scopes and citations are loaded into the workflow tasks and submitted with the rule; ApproveGovernanceRule Definition and Implementation steps forced to browsing mode (ApproveRule also run by an ON_STEP_ENTER step trigger); data product description shortened to a business summary because the catalog card hides descriptions longer than about 1,000 characters (observed on the tenant: cards of 1,200+ character descriptions are empty), cross-query agent instructions moved to the GovernanceRule entity description; user guide states that approved changes are loaded in the steward's name, the approver being traced in Approved by and the workflow history; UI screenshots added to the user guide.
- 2026-11-17: Retest after fixes (in-place redeploy): RuleReview workflow now loads the rule's scopes and citations (dataScope childEntities); steward sees and can edit them, owner sees them read-only; approval form read-only; re-approval keeps scope and citation IDs (no duplicates) and the original effective date; catalog card shows the short profile summary; agent still sees 65 rules and 126 scopes.
- 2026-11-17: UI pass (user): flat drawer grouped Rules / Reference / Stewardship with line icons (`icon`) and palette colours (css), badges on work queues, global search left to the title bar, primary colour md:light-blue 900, teal authoring title bar, category avatars drawn in the brand kit on rule display cards. Coverage dashboard redefined: gaps = domain and category pairs without a domain-specific rule (generic rules covered every pair, so the old gap table was always empty); KPI of domains with generic rules only; bar chart of domain-specific rules per domain (a pivot table with columns rendered empty).
- 2026-11-17: Contribution to the internal accelerators repository (user): read-only grants without row filter for the demo and demosemarchy roles of the accelerators sandbox tenant (global read in the application, unlike the other accelerators that give these roles dataAdminRole); the out/ data product JSON is not shipped.
- 2026-11-19: semarchyAdmin grant added at the accelerator review (PR #164): data administrator, integration role and full entity rights (READ_WRITE, create, delete), because the release process loads the seed data through the REST API and dataAdminRole alone does not apply to REST loads.
- 2026-11-19: Upgrade to the Design CLI 2.2.0 (DXP extension 2.2, accelerator review PR #164): the 2.2.0 build enforces fixed sizes, so LongInteger IDs of RuleScope and RuleCitation go to precision 38, DataClassification.SensitivityRank (Integer) to precision 10, GovernanceRule.InForce (Boolean) gets length 1.
- 2026-11-27: In-app documentation pass (user, DOC-CONVENTION.md): `documentation` (Markdown) generated by `tools/gen_docs.py` from the descriptions and the model facts on the 9 entities, 49 attributes, 11 references and their 11 foreign attributes, with "Related entities" `doc://` links instead of rule links; `description` unchanged (MCP, catalog). Application documentation home `documentationConfig` (purpose, content, rule lifecycle, named queries and MCP, owner and steward, rules applied) with the `GovernanceRules` model diagram, opened from Quick access > About GovernanceRules (`OpenDocumentationAction`). `allowDataQualityDocumentation` / `allowEnrichmentDocumentation` on every reading role (Governance*, the business roles of the demo, demo, demosemarchy). Rule links of the data apps point to `GovernanceRuleInForceBusinessView/<CODE>?tab=Definition&fromAction=RulesInForce` (URL given by the user). Deployed on GOVERNANCE_RULES, no reload.
- 2026-12-02: RuleImplementation (publisher REPO): the model objects of Product360, Customer360 and ReferenceData that cite each rule in their description (META-002), loaded from a scan of the repository (`tools/scan_rule_implementations.py`, natural key so a rescan updates the same records); shown in the "Implemented in" tab of the rule views (Rule column hidden there) and read by agents through the MCP server; read only for every role except semarchyAdmin. First load: 745 citations of 48 rules.
- 2026-12-14: Made independent of the demo it was built for: role prefix of the demo dropped (GovernanceOwner, GovernanceSteward, GovernanceReader, GovernanceAgent), read-only grants for the business roles of the demo data products removed (each business data product grants its own roles read access when it needs rule links), rule-implementation snapshot of the demo repository removed (regenerate it with `tools/scan_rule_implementations.py`) (user).
- 2026-12-15: Contributions create the object (user): a gap with a written rule is loaded as the rule itself (IN_REVIEW) and starts Rule review from the CONTRIBUTION_INTAKE batch; request status set by the review; Start review action; decision emails to the stewards; GovernanceGapRequest added to the diagram.
- 2026-12-16: a test run fixes. LifecycleStatus REJECTED: cancelling a proposed rule (a duplicate, for example) needs the steward to set it (validation ProposalRejected) and the workflow records it, so the cancelled proposal is not offered again. Rule review and Contribution review are SINGLE_RECORD with a Describe step that names the record in My tasks (code and title, kind and subject), as in ReferenceData.
- 2026-12-15: Approval checked: the ApproveRule enricher runs only when the owner opens the rule, so an approval from the list left it IN_REVIEW. The Approve transition of Rule review now checks DecisionApplied (LifecycleStatus APPROVED or RETIRED) and blocks otherwise.

## Contributions (2026-12-14)

Data quality audits (dq-report skill, run by the owner of a consuming data product) report governance gaps with the `GovernanceContributor` role: a finding that no rule in force covers (MISSING_RULE), an unclear rule (RULE_UNCLEAR) or an attribute no business attribute type classifies (MISSING_ATTRIBUTE_TYPE). They are loaded as GovernanceGapRequest `SUBMITTED` through the job CONTRIBUTION_INTAKE, whose completed batch starts the *Contribution review* workflow: the steward qualifies, sends to the owner or closes; the owner records the decision (ACCEPTED, REJECTED, DUPLICATE, with a review note). An accepted gap becomes a rule drafted and approved through *Rule review*. Only new keys are sent; existing requests are never overwritten. The batch start after a REST load is proven on the tenant; the steward can also start the review from the Contributions folder (action *Start review*). The request turns IN_REVIEW when the steward opens it, and the decision is checked before the workflow certifies it (validation DecisionRecorded).

**Proposed rules (2026-12-15).** When the audit writes the rule itself (code, title, statement, requirement level, category), it is loaded as a GovernanceRule with LifecycleStatus IN_REVIEW through CONTRIBUTION_INTAKE (the GovernanceContributor role may create rules). The completed batch starts *Rule review* at the step *Review the proposed records*: the steward adds its scope and citations, the owner approves or rejects it. A gap with no rule written stays a GovernanceGapRequest. Decision emails of the batch-started workflow go to the stewards (the initiator is the technical user dq-contributor).

## Implementations reported after each build (2026-12-14)

RuleImplementation is no longer only a one-off repository scan: after each successful build, the governance-check skill runs `<plugin>/tools/scan_rule_implementations.py --push` (sdp-governance plugin) for the data product built. New and changed citations of rules in force are sent as ACTIVE with the build version (git commit) and the reporter; citations the build no longer has are set to REMOVED (kept for history). Attributes Status (LOV ImplementationStatus), BuildVersion and ReportedBy added; the GovernanceContributor role may create and update implementations; publisher REPO, job INTEGRATE_ALL.
