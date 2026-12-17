# Turn rules into design decisions

Part of the governance-check skill ([SKILL.md](../../SKILL.md)). `<plugin>` is the sdp-governance plugin folder.

## 4. Turn rules into design decisions

Build the checklist table, one row per rule, MUST first:

| Rule | Level | Triggered by (scope row) | Pattern | Design action | Status |

Map each `ImplementationPattern` to the design work (and the sdp skill that does it):

| Pattern | Design action | Skill |
|---|---|---|
| VALIDATION | SemQL validation, mandatory flag, stepper check | sdp-validations |
| ENRICHER | normalisation or computation enricher | sdp-enrichers |
| PRIVILEGE_ROW_FILTER | role, attribute privilege, row filter | sdp-security |
| MATCHING_SURVIVORSHIP | entity kind, match rules, survivorship | sdp-matching |
| WORKFLOW | approval workflow, task routing | sdp-workflows |
| RETENTION_POLICY | retention policy, purge, historization | sdp-certification-jobs |
| DESCRIPTION_AI_INSTRUCTION | description, "AI agent instructions:" | sdp-ai-readiness |
| NAMING_CONVENTION | entity, attribute and reference names | sdp-entities, sdp-references |
| REFERENCE_ENTITY | reference entity instead of a list of values | sdp-entities, sdp-references |

Follow the rule's `ImplementationGuidance`; it is written for this platform.

**Design rules now, rules on the values after the audit.** Split the checklist in two:
- **Design rules**, implemented now: model and naming, security and privacy (classification, grants),
  retention, the kind of matching, metadata (MOD, SEC, PRIV, RET, MDM, META, AI, STW...).
- **Rules that judge or translate the values** are **deferred** while the data product has no data
  quality report (`dq-report`): the `DQ-*` rules and any rule whose pattern is VALIDATION on the
  values (format, check digit, range, completeness, plausibility), list-of-values checks, and the
  conformity to the reference data (`REF-*` rules applied to a field: the lookup of the code sets,
  its local code table and its rejections). The first iteration keeps the coded fields **as the
  source sends them** (text attributes); the audit then measures their gap with ReferenceData
  (reference checks) and the lookup is designed for what it found. Write the deferred rules in
  DESIGN.md, section *Governance rules applied*, with the status `Deferred: decided from the data
  quality report`; create no validation, no lookup and no code table for them yet. Only what a load
  cannot do without is kept now: the mandatory source identifier, and a key that is unique.
- Matching: the entity kind (fuzzy or ID-matched) is a design rule; its match rules start with one
  cautious rule on a strong identifier, and are tuned from the duplicate findings of the report.
- After the audit, the owner keeps the validation tickets of the report; each one is implemented
  then (sdp-validations), cites its rule, and is reported with §7. That order is the point: the
  report shows what the data really breaks, and the rules are added for those findings, not guessed.
The user may ask for a DQ rule up front (a regulatory check that must block from the first load):
then implement it, with that reason in the decision log.

**Decisions that belong to the user** — ask, with your recommended default, before implementing
(cite the rule of the checklist that raises each one, when there is one):
- the purpose of each personal attribute, when a rule requires one;
- any exposure of personal data to an AI agent role;
- a SHOULD rule you propose not to apply (state why);
- a conflict between a rule and the user's request.
In a design brief (sdp-discover), these become hypotheses of the gate.
