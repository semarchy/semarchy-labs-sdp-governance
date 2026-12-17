# Tutorial: deploy GovernanceRules, check a design, report the implementations

This walkthrough deploys the GovernanceRules data product shipped in [data-product/](../data-product/README.md)
with its demo rules, connects Claude Code to it, checks a design change against the rules, and
reports which objects implement them. Allow about 60 minutes, most of it for the one-time setup
of steps 1 to 4.

You need the prerequisites of the [README](../README.md#prerequisites), a sandbox tenant, and a
platform administrator for step 1. `<plugin>` is the folder where Claude Code installed the plugin
(the skill finds it itself); clone this repository to run the setup commands from it.

## 1. Create the platform objects (administrator, once)

From `data-product/resources/platform-administration/` (see its
[README](../data-product/resources/platform-administration/README.md)):

```bash
sem dm admin roles set GovernanceOwner   -i roles/GovernanceOwner.json
sem dm admin roles set GovernanceSteward -i roles/GovernanceSteward.json
sem dm admin roles set GovernanceReader  -i roles/GovernanceReader.json
sem dm admin roles set GovernanceAgent   -i roles/GovernanceAgent.json
sem dm admin roles set GovernanceContributor -i roles/GovernanceContributor.json
```

`GovernanceContributor` reports which model objects implement a rule and proposes missing rules.
Then assign the roles to users (a role's `emails` list only sets notification addresses; it does
not give anyone the role). Assign yourself `GovernanceSteward` and `GovernanceContributor`, and
someone (you, in a sandbox) `GovernanceOwner`:

```bash
sem dm admin users assign <user> GovernanceSteward
```

Create the MCP OAuth client described in `mcp-oauth-client.json` (Platform administration › MCP
authorization) and an API key holding `semarchyConnect` and `GovernanceSteward` for the demo data
load. Keep the key value in a secret store, never in Git.

## 2. Deploy the data product

From `data-product/`, build, then deploy to a sandbox data location (here `GOVERNANCE_RULES`) on a
free datasource. `sem-design` has its own sign-in, separate from `sem` and short-lived: if deploy
says *Failed to refresh token from config*, run
`sem-design auth login --url https://<tenant>.semarchy.net` again. If the data location already
exists, reuse its datasource (`dataSource` in `sem dm data-locations get GOVERNANCE_RULES --json`).

```bash
sem-design data-product build  --data-product-folder src/GovernanceRules --instance-url https://<tenant>.semarchy.net
sem-design data-product deploy --data-product-folder src/GovernanceRules \
  --instance-url https://<tenant>.semarchy.net --data-source <datasource> --data-location GOVERNANCE_RULES
```

With the sdp-data-product plugin you can instead ask Claude Code, from `data-product/`: *"Deploy
GovernanceRules to the sandbox data location GOVERNANCE_RULES"*; it asks for your consent first.
Wait until `sem dm data-locations get GOVERNANCE_RULES --json` shows `DL_READY`.

Optional, for the application's look: upload the image library and import the dashboard
application (see the [user guide](../data-product/documentation/user_guide.md)).

## 3. Load the demo rules

Load `data-product/resources/demo-data/API Import-curl/GovernanceRules-demo-data.json` with one
REST call, as described in
[HowTo_CallInitDataLoadCurl.md](../data-product/resources/demo-data/API%20Import-curl/HowTo_CallInitDataLoadCurl.md)
(publisher `SEED`, job `INTEGRATE_ALL`). Load it once: a second load duplicates the rule scopes and citations.
The certified result is 72 rules (75 records, of which three fail validation). Then open the *Governance Rules*
application: the **In force** list shows the approved rules; three rules are deliberately invalid
and show the validations at work.

## 4. Connect Claude Code to the rules

Register the MCP server of the data location (here `<data location>` is `GOVERNANCE_RULES`) under
the name `governance-rules`:

```bash
claude mcp add --transport http -s user \
  governance-rules "https://<tenant>.semarchy.net/mcp/<data location>/mcp"
```

In Claude Code, run `/mcp`, choose `governance-rules`, *Authenticate*.

If authentication fails with *Dynamic Client Registration rejected (HTTP 403)* and a *Trusted
Hosts* policy, the tenant refuses dynamic client registration: register the server with a fixed
OAuth client instead, then authenticate again.

```bash
claude mcp remove governance-rules -s user
claude mcp add --transport http -s user --client-id claude-code-local --callback-port 38127 \
  governance-rules "https://<tenant>.semarchy.net/mcp/<data location>/mcp"
```

If the client `claude-code-local` does not exist, an administrator creates it in Platform
administration › MCP authorization: a public client (no secret) with the redirect URIs
`http://localhost:38127/callback` and `http://127.0.0.1:38127/callback`.

Authenticate with a user that holds
`GovernanceReader` or `GovernanceAgent`: the agent then sees the rules in force only. Details:
[design_with_ai_agents.md](../data-product/documentation/design_with_ai_agents.md).

Save the context once (or let the skill ask):

```bash
node <plugin>/tools/toolkit-config.mjs set governanceRules.mcpServer governance-rules
node <plugin>/tools/toolkit-config.mjs set tenant.url https://<tenant>.semarchy.net
node <plugin>/tools/toolkit-config.mjs set governanceRules.dataLocation GOVERNANCE_RULES
node <plugin>/tools/toolkit-config.mjs doctor governance-check
```

## 5. Run a governance check

Open Claude Code in the project of a data product you design with sdp-data-product (any data
product under `src/<Name>`), and ask for a change that touches personal data:

> Add a date of birth and a personal e-mail to the Customer entity.

The skill runs before the first SEML edit:

1. **Scope**: the data domain, the classification of each new attribute (personal data), and the
   attribute types (`AttributeTypeCatalog`).
2. **Checklist**: the rules in force that apply (`RuleChecklist`), each with its level (MUST,
   SHOULD) and guidance (`RuleDetail`), saved in `output/governance-checklist.md`.
3. **Design actions**: design rules are implemented now (classification in the descriptions,
   grants, retention, naming); rules that judge the values (`DQ-*`, `REF-*`) are deferred until the
   data quality report, unless you ask for them now. You decide what only you can decide: the
   purpose of a personal attribute, its exposure to AI roles, a SHOULD not applied.
4. **Implementation**: every object that implements a rule cites it in its description
   (`Rules: <codes>.`), and DESIGN.md gets a section *Governance rules applied*.

## 6. Report the implementations

After the build succeeds, the skill shows a dry run of the implementation report, then sends it
once you agree:

```bash
python <plugin>/tools/scan_rule_implementations.py --data-product Customer=src/Customer --push --dry-run
python <plugin>/tools/scan_rule_implementations.py --data-product Customer=src/Customer --push
```

The dry run lists the new, changed and removed implementations per rule, with the build version
(the git commit). Only citations of rules in force are reported; an implementation the build no
longer cites becomes REMOVED. In the GovernanceRules application, open a rule: its
implementations list the objects of your data product. Report from the version you deploy, not
from an experiment.

## 7. Propose a missing rule (optional)

When the check finds a gap (no rule covers a case), the skill can propose the rule as a record
IN_REVIEW. The steward completes its scope in *Rule review* and the owner approves it. A proposed
rule is never cited before it is approved.

## What next

- Copy [templates/governance-rules-build.md](../skills/governance-check/templates/governance-rules-build.md)
  into your design project's Claude Code rules, so every build applies the rules.
- Adapt the demo rules to your company: edit them in the application, or the demo data source in
  `data-product/resources/demo-data/source/` and its build script.
- Something failed: [troubleshooting](troubleshooting.md).
