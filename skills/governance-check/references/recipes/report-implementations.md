# Report the implementations after the build

Part of the governance-check skill ([SKILL.md](../../SKILL.md)). `<plugin>` is the sdp-governance plugin folder.

## 7. Report the implementations after the build

Once the build succeeds (`Build successful`) and the citations are checked, report to the
referential which objects of the data product implement which rule, so that the governance office
sees "what depends on this rule?" (entity RuleImplementation of GovernanceRules). There is **one
record per rule and entity** (objects outside an entity, such as roles, workflows and the data
product profile, are grouped under the data product): its Definition lists the objects that cite the
rule (`Attribute: SrcCountry; Enricher: LookupCountryMapping; Validation: CountryMappingMissing`).
`--by-object` keeps one record per object, for an audit that needs it. A Workflow, which has no
description, cites its rules in the leading `#` comment of its SEML file.

```
python <plugin>/tools/scan_rule_implementations.py --data-product <DataProduct>=src/<DataProduct> --push --dry-run
```

- The dry run prints a summary of the new, changed and removed implementations per object type
  and rule (`--verbose` for every record), with the build version (git commit, `-dirty` when the
  data product has uncommitted changes). Records of an earlier per-object scan come out REMOVED once. Show it, then run it again
  without `--dry-run` once the user agrees; ask once per session, not at every build.
- It reads `tenant.url` and `governanceRules.dataLocation` of `sdp-toolkit.config.json` (ask for
  them, and offer to save them, when missing) and uses the token of `sem auth token`.
- Only citations of rules in force are reported; an implementation the build no longer cites is
  set to REMOVED (kept for history), and unchanged records are not sent again.
- The user needs the `GovernanceContributor` role (or a steward or admin role) on the
  GovernanceRules data location. A refused load (HTTP 403) is a missing role: say so, do not retry.
- Report from a build of the version that is (or will be) deployed, not from an experiment: a
  REMOVED status set by a throwaway branch misleads the governance office.
