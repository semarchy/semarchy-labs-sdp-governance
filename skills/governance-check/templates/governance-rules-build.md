---
paths:
  - "**/src/**"
---

# Governance rules during a data product build

Template of a Claude Code project rule. Copy it to `.claude/rules/` in the repository of the data product you
build, and adapt the placeholders in angle brackets. Claude Code then loads it in every build session, so the
coding agent applies the governance rules while it writes the model, not only when someone runs the
governance-check skill.

## Where the rules come from

- The rules live in the **GovernanceRules** data product, data location `<GOVERNANCE_RULES>`. They are read
  through its MCP server, registered in Claude Code as **`governance-rules`**. Never write a rule from memory.
- Only rules in force apply: `GovernanceRule` with `LifecycleStatus = 'APPROVED'` (the attribute is not
  `Status`). Read them with `getGDEntityList` on entity `GovernanceRule`, filtered on that status, selecting
  `Code`, `Title` and `Statement` only.
- **Never call `getDataProductModel`** on this data product: it returns several hundred KB.
- When no rule covers a case, say so: it is a governance gap, not a permission.

## When you build or change the model

1. Classify each attribute you add or change with the named query `AttributeTypeCatalog`.
2. Call the named query `RuleChecklist` **once** for the whole change, with the data domain, the
   classifications and the attribute types. Read only the rules it returns.
3. Implement the MUST rules in the model (references to the managed reference entities, validations, privilege
   grants, retention, descriptions). Record the SHOULD rules you do not apply, with the reason, in `DESIGN.md`.
   Rules on the values (`DQ-*` validations: formats, check digits, ranges, completeness; lists of
   values; the conformity of coded fields to the reference data, lookup included) wait for the first
   data quality report: keep the coded fields as the sources send them, record the rules as
   `Deferred: decided from the data quality report`, then implement the tickets the owner keeps.
4. Cite the rule codes (for example `PRIV-001`) in the descriptions of the objects that implement them.
5. If your project generates its in-app documentation from the descriptions, regenerate it **before** the
   build and the deploy, never after: a change after the deploy costs a second deploy.
   `<command that regenerates the docs, if any>`
6. Build until clean, then list in `DESIGN.md` › Governance rules applied: each MUST rule of the checklist and
   the object that implements it.

## Scope of what you may do

- The GovernanceRules data product is **read only** for a build session: never load or change rules from a
  build. Changes to the rules go through the governance office and the rule review workflow.
- When a ticket asks for more than fits in one pass (for example a change to the rules themselves), do the
  part that is in the data product you build, and list the rest as follow-ups in `DESIGN.md`.

## Optional: reference data

If the company manages its code sets in a reference data product (data location `<REFERENCE_DATA>`), map source
codes to it through read-only copies loaded from that data location, never through a local list of values.
Values with no mapping are proposed to the reference data owner, not added to the reference data product.
