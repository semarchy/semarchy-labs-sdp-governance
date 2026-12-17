# Semarchy Labs: SDP governance

> **Semarchy Labs: experimental.** This plugin is not a Semarchy product and is not covered by
> Semarchy Support. Use it in sandbox environments only, and review everything it generates or
> sends before any deployment.

A Claude Code plugin (`sdp-governance`, version 0.4.0) that makes the design of a **Semarchy Data
Platform data product** follow your company's **governance rules**, and a data product to hold
those rules:

- **Skill `governance-check`**: before a design change (an entity, a personal attribute, a role, a
  workflow, a retention setting...), it reads the rules that apply through the MCP server of the
  GovernanceRules data product, turns them into design actions, implements them with you, and
  makes every implementing object cite its rule (`Rules: PRIV-001.`). It never writes a rule from
  memory: the referential is the single source of truth.
- **Implementation report**: after each successful build,
  `tools/scan_rule_implementations.py` tells the referential which objects implement which rule,
  so the governance office sees what depends on each rule.
- **The GovernanceRules data product** ([data-product/](data-product/README.md)): rules, policies,
  scopes, citations of regulations, implementations, review workflows (*Rule review*), a coverage
  dashboard, and demo data (72 certified rules, plus 3 deliberately invalid ones) to start with.

## Semarchy Labs status

- **Experimental.** Skills, rules and tools may change or be removed at any time, without notice.
- **No support, no fix commitment.** Not covered by Semarchy Support, SLAs or maintenance
  agreements.
- **May break with new releases** of the Semarchy Data Platform.
- **Sandboxes only.** Use it with test or synthetic data, not against production environments.
- **You stay responsible.** AI agents can produce incorrect output. The demo rules are examples,
  not legal advice: review and adapt them with your governance office.
- **Your agent, your provider.** The plugin runs inside your own Claude Code; what it sends to its
  model provider depends on your settings.
- **Issues are not support requests.** See [CONTRIBUTING.md](CONTRIBUTING.md).

## Prerequisites

- [Claude Code](https://docs.claude.com/en/docs/claude-code).
- The **sdp-data-product** plugin
  ([semarchy-labs-dataproduct-design-ai-assistant](https://github.com/semarchy/semarchy-labs-dataproduct-design-ai-assistant)),
  which designs and builds the data products this plugin checks.
- Node.js 20 or later, Python 3 with PyYAML (`pip install pyyaml`), git.
- The Semarchy Platform CLI, `sem`, signed in to your tenant (`sem auth login`; check with
  `sem profiles` that the active profile points to that tenant), and the Semarchy Design CLI,
  `sem-design`, signed in separately (`sem-design auth login --url https://<tenant>.semarchy.net`),
  to deploy the GovernanceRules data product:
  https://docs.semarchy.com/saas/guides/admin/install-platform-cli
- A Semarchy Data Platform tenant with a sandbox data location, and a platform administrator to
  create the roles and the MCP OAuth client.

## Install

```bash
claude plugin marketplace add semarchy/semarchy-labs-sdp-governance
claude plugin install sdp-governance@semarchy-labs-sdp-governance
claude plugin list
```

Restart Claude Code. The skill `governance-check` is then available.

## First result in 10 minutes

With the GovernanceRules data product deployed and its MCP server connected (steps 1 to 4 of the
[tutorial](docs/tutorial.md)), open Claude Code in a data product project and ask:

> Add a date of birth to the Customer entity.

Before any SEML edit, the skill classifies the new attribute (personal data), asks the
referential for the rules in force that apply (`RuleChecklist`), and proposes the design actions
(classification in the description, grants, retention...) with the rule each one implements.

## With the other SDP plugins (optional)

The plugin works alone. With
[sdp-dq-report](https://github.com/semarchy/semarchy-labs-sdp-dq-report), the data quality report
cites the rules in force and can propose missing rules for *Rule review*. With
[sdp-reference-data](https://github.com/semarchy/semarchy-labs-sdp-reference-data), the reference
data rules (`REF-*`) are implemented as lookups on the governed code sets. None is a dependency.

## Documentation

- [Tutorial](docs/tutorial.md): deploy GovernanceRules, run a governance check, report the
  implementations.
- [Configuration](docs/configuration.md): the project context file and the Semarchy roles.
- [Troubleshooting](docs/troubleshooting.md).
- The skill: [skills/governance-check/SKILL.md](skills/governance-check/SKILL.md); a project rule
  to make every build apply the rules:
  [templates/governance-rules-build.md](skills/governance-check/templates/governance-rules-build.md).
- The data product: [data-product/README.md](data-product/README.md), its
  [user guide](data-product/documentation/user_guide.md) and
  [AI agents guide](data-product/documentation/design_with_ai_agents.md).

## License

Apache-2.0, see [LICENSE](LICENSE) and [NOTICE](NOTICE). The Semarchy CLIs are separate products
under their own license agreements; they are not included.
