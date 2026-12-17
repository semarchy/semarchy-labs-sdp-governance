# Scope, classify, get the checklist

Part of the governance-check skill ([SKILL.md](../../SKILL.md)). `<plugin>` is the sdp-governance plugin folder.

## 1. Scope the change

List, before any call:
- the **data domain** of the change (a `DataDomain` code: CUSTOMER, PRODUCT, EMPLOYEE…). Read it from
  DESIGN.md; if absent or ambiguous, ask the user, stating your best guess and why;
- every **attribute** added or changed, and every new **reference** (its business role);
- other objects touched: roles and privileges, workflows, retention, matching.

## 2. Classify the attributes

Call `AttributeTypeCatalog` once (no filter; it is small) and map each attribute to an attribute
type code. Keep its `DefaultClassificationCode` and `FormatPattern`. Raise the classification when
the context makes the data more sensitive, as the classification rule of the referential says. An attribute with no matching type:
say so in the checklist and ask the user; do not invent a type.

## 3. Get the checklist in one call

Call `RuleChecklist` with:
- `domain`: the domain code;
- `classifications`: the distinct classification codes of the attributes, comma-separated, no spaces;
- `attributeTypes`: all attribute type codes, comma-separated, no spaces.

An omitted parameter only matches rules not restricted on that dimension, so always pass the domain.
Call `RuleDetail` only for a rule whose statement or citations you must show or explain.
