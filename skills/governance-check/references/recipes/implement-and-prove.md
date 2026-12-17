# Implement, cite and prove

Part of the governance-check skill ([SKILL.md](../../SKILL.md)). `<plugin>` is the sdp-governance plugin folder.

## 5. Implement and cite

Implement through the sdp skills of the table. In the description of every object that implements a
rule, append `Rules: <codes>.`, for example `Rules: DQ-003, PRIV-002.` (the codes come from the
checklist; the citation convention may itself be a rule of the referential). Then build and lint
(sdp-design).

## 6. Prove it

Before saying the change is done:
- every MUST design rule of the checklist is either cited in at least one object under `src/`, or
  recorded as a user decision with its reason (search `Rules:` in the SEML files); a MUST data
  quality rule may instead be `Deferred: decided from the data quality report` until the audit;
- every code cited in the SEML is still in force: `RuleDetail(code)` returns it (a retired or draft
  rule is not visible to the agent role);
- DESIGN.md has a **Governance rules applied** section: the checklist table with its final status,
  and one decision-log line per SHOULD not applied or MUST deferred.
