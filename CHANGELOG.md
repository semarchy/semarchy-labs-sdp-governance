# Changelog

All notable changes to this plugin. Versions follow the plugin version in
`.claude-plugin/plugin.json`.

## [0.4.0] - 2026-12-17

First public release as a Semarchy Labs project.

- Skill `governance-check`: checks a data product design against the company's governance rules,
  read through the MCP server of the GovernanceRules data product (named queries
  `AttributeTypeCatalog`, `RuleChecklist`, `RuleDetail`), turns them into design actions, and makes
  every implementing object cite its rule.
- `scan_rule_implementations.py`: after each successful build, reports which objects implement
  which rule (dry run first), with the build version.
- The GovernanceRules data product, in `data-product/`: rules, scopes, citations, implementations,
  review workflows, a coverage dashboard, demo data (72 rules) and the platform objects it expects.
- Demo data: rule MOD-006 (source value kept before enrichment) with its scope and citation;
  72 certified rules, 66 in force.
- Role file for `GovernanceContributor`; the MCP OAuth client is created in the UI.
- `scan_rule_implementations.py` checks the active `sem` profile against `tenant.url` and prints
  one-line HTTP errors.
