# Preconditions: find the rules server

Part of the governance-check skill ([SKILL.md](../../SKILL.md)). `<plugin>` is the sdp-governance plugin folder.

## 0. Preconditions: find the rules server, ask for what is missing

`<plugin>` is the folder two levels above this file (the sdp-governance plugin). First:
`node <plugin>/tools/toolkit-config.mjs doctor governance-check` (node, Python with PyYAML, git, `sem`
sign-in, context) and fix what it reports with the user.


1. **Which server.** Read `governanceRules.mcpServer` in `sdp-toolkit.config.json` at the project
   root (git-ignored; template `sdp-toolkit.config.example.json`). Absent: look for connected tools
   that expose the named queries below (`mcp__<server>__executeGDNamedQuery` with `RuleChecklist`);
   one candidate: confirm it with the user; none or several: **ask the user** which MCP server serves
   their governance rules. Save the answer in the context file (`governanceRules.mcpServer`; with
   `node <plugin>/tools/toolkit-config.mjs set governanceRules.mcpServer <name>`).
2. **Not registered yet.** Ask the user for the tenant URL (`https://<tenant>.semarchy.net`) and the
   data location of their GovernanceRules data product, save them (`tenant.url`,
   `governanceRules.dataLocation`), and give them the command to run themselves, then restart or
   `/mcp`:
   `claude mcp add --transport http <name> https://<tenant>/mcp/<DataLocation>/mcp`
   (setup and OAuth client: `documentation/design_with_ai_agents.md` of the GovernanceRules data
   product). Never register it yourself, never ask for a token.
3. **Connected but unauthenticated.** Stop and tell the user to run `/mcp` → `<name>` →
   *Authenticate*. Do not guess the rules.
4. **The server answers but its named queries fail** (HTTP 500 on `executeGDNamedQuery`, while
   `getDataProductModel` works; seen after the data location was dropped and deployed again): read
   the same named queries through REST, with the token of `sem auth token` (never printed):
   `GET <tenant>/dm/api/rest/named-query/<DataLocation>/<NamedQuery>/GD?<param>=<value>` (the `/GD`
   view is required; the answer is `{"records": [...]}`). Say that the MCP server is failing, so the
   user can fix it, and go on: the rules are the same.
5. **No governance referential at all.** Say so and stop: the design goes on without this check,
   and the gap is written in DESIGN.md. Never substitute rules from memory.

Interface contract used here (named queries of the GovernanceRules data product):
`AttributeTypeCatalog`, `RuleChecklist(domain, classifications, attributeTypes)`, `RuleDetail(code)`.
Below, `<server>` is the name found in step 1.

Project rule template: [templates/governance-rules-build.md](../../templates/governance-rules-build.md), to copy
into a design project's Claude Code rules so that every build applies the governance rules. Script:
`<plugin>/tools/scan_rule_implementations.py` (§7).
