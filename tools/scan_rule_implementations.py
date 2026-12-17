"""scan_rule_implementations.py - find the model objects that implement each governance rule.

Every model object of a data product cites the rules it implements in its description
("... Rules: REF-004, PRIV-001.", rule META-002). This script scans the SEML files of the data
products, keeps the citations of rules that exist in the governance corpus, and writes one
CREATE_LOAD_AND_SUBMIT payload for the RuleImplementation entity of GovernanceRules
(publisher REPO, job INTEGRATE_ALL).

One record per rule and entity (rule|data product|entity): its Definition lists the objects of
that entity that cite the rule (attributes, validations, enrichers, grants...). Objects outside an
entity (roles, workflows, jobs, the data product profile) are grouped under "Data product". The
key is natural, so a new scan loaded again updates the same records instead of duplicating them;
--by-object keeps one record per object. A citation may sit in the description or, for objects
without one (a Workflow), in the leading # comment of the SEML file. Citations removed from the model are
not deleted by a new load: delete their records in the data location.

Usage:
    python <plugin>/tools/scan_rule_implementations.py --root <folder>             # every src/<DataProduct> under it
    python <plugin>/tools/scan_rule_implementations.py --root <folder> --rule REF-004   # also prints one rule's objects
    python <plugin>/tools/scan_rule_implementations.py --data-product Customer360=path/to/src/Customer360 ...
Options:
    --rules <file>   the rule codes known to the referential: a JSON list of {"Code": ...} records, or a
                     list of codes (without --push, required; with --push, read from the tenant).
    --out <file>     the payload (default: output/GovernanceRules-rule-implementations.json)

Report after a build (governance-check skill, step "after the build"):
    python <plugin>/tools/scan_rule_implementations.py --data-product Customer360=src/Customer360 --push [--dry-run]
    Reads the rules in force and the implementations already reported for the data product from the
    GovernanceRules data location (tenant.url and governanceRules.dataLocation of
    sdp-toolkit.config.json, or --tenant / --data-location), with the token of `sem auth token`
    (never printed). Sends the citations as ACTIVE, with the build version (git commit) and the
    reporter, and sets REMOVED on the implementations of that data product the build no longer
    cites. Unchanged records are not sent again. Needs the GovernanceContributor role (or a steward
    or admin role). --dry-run prints what would change and sends nothing.
"""
import argparse
import datetime
import glob
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request
import urllib.error

try:
    import yaml
except ImportError:  # a test run: under `python -I` the user site (where PyYAML often is) is not on the path
    sys.exit('PyYAML is missing for this interpreter: pip install pyyaml, or run without -I (python scan_rule_implementations.py ...)')

OUT = os.path.join('output', 'GovernanceRules-rule-implementations.json')
BY_OBJECT = False
VERBOSE = False


def discover(root):
    """{DataProduct: model folder} for every src/<Name> folder under root that holds SEML files."""
    found = {}
    for src in glob.glob(os.path.join(root, '**', 'src', '*'), recursive=True):
        if os.path.isdir(src) and f'{os.sep}out{os.sep}' not in src and f'{os.sep}.git{os.sep}' not in src \
                and glob.glob(os.path.join(src, '**', '*.seml'), recursive=True):
            found.setdefault(os.path.basename(src), os.path.abspath(src))
    return found


def load_codes(path):
    data = json.load(open(path, encoding='utf-8'))
    return {(r['Code'] if isinstance(r, dict) else str(r)) for r in data}
CITE = re.compile(r'Rules?:\s*((?:[A-Z]{2,4}-\d{3})(?:\s*,\s*[A-Z]{2,4}-\d{3})*)')
CODE = re.compile(r'[A-Z]{2,4}-\d{3}')
SKIP_TYPES = {'ForeignAttribute'}
TYPE_LABELS = {
    'Entity': 'Entity', 'EntityAttribute': 'Attribute', 'Reference': 'Reference',
    'SemQLValidation': 'Validation', 'PluginValidation': 'Validation', 'UniqueKey': 'Unique key',
    'SemQLEnricher': 'Enricher', 'RestClientEnricher': 'Enricher', 'PluginEnricher': 'Enricher',
    'SemQLMatchRule': 'Match rule', 'Matcher': 'Matcher', 'DataProductPrivGrant': 'Role grant',
    'EntityPrivGrant': 'Role grant', 'NamedQuery': 'Named query', 'Workflow': 'Workflow',
    'CollectionView': 'Collection view', 'Form': 'Form', 'BusinessView': 'Business view',
    'Application': 'Application', 'CertificationJob': 'Job', 'RetentionPolicy': 'Retention policy',
    'ListOfValues': 'List of values', 'LOVType': 'List of values', 'SemQLMatcher': 'Matcher',
    'IDSurvivorshipRule': 'Survivorship rule', 'StandardSurvivorshipRule': 'Survivorship rule',
    'DataProductProfile': 'Data product profile', 'ActionSet': 'Action set', 'DupsManager': 'Duplicate manager', 'Stepper': 'Stepper',
}


def humanize(t):
    if t in TYPE_LABELS:
        return TYPE_LABELS[t]
    words = re.sub(r'(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])', ' ', t).split()
    words = [w if w.isupper() and len(w) > 1 else w.lower() for w in words]  # IDSurvivorshipRule -> ID survivorship rule
    return ' '.join(words)[:1].upper() + ' '.join(words)[1:]


def walk(node, found, owner=None):
    """Yield (type, name, label, description) for every named object whose description cites rules."""
    if isinstance(node, dict):
        t, n = node.get('_type'), node.get('_name')
        desc = node.get('description')
        if t and n and t not in SKIP_TYPES and isinstance(desc, str) and CITE.search(desc):
            found.append((t, n, node.get('label') or n, desc, owner, node.get('entity')))
        child_owner = n if t in ('Entity', 'Reference', 'Matcher', 'DataProductPrivGrant') or owner is None else owner
        for v in node.values():
            walk(v, found, child_owner)
    elif isinstance(node, list):
        for v in node:
            walk(v, found, owner)


def object_name(dp_folder, path, t, n, owner, top_name):
    rel = os.path.relpath(path, dp_folder).replace('\\', '/')
    m = re.match(r'entities/([^/]+)/', rel)
    entity = m.group(1) if m else None
    if t in ('Entity', 'Reference', 'DataProductPrivGrant') or n == top_name and not entity:
        return n
    if entity and n != entity:
        return f'{entity}.{n}'
    if owner and owner != n:
        return f'{owner}.{n}'
    return n


def scan(today, data_products, rules, root):
    records, unknown = {}, set()
    for dp, base in data_products.items():
        for path in sorted(glob.glob(os.path.join(base, '**', '*.seml'), recursive=True)):
            if f'{os.sep}out{os.sep}' in path:
                continue
            text = open(path, encoding='utf-8').read()
            doc = yaml.safe_load(text)
            found = []
            walk(doc, found)
            top_name = doc.get('_name') if isinstance(doc, dict) else None
            # an object without a description (a Workflow) cites its rules in the leading # comment
            head = ' '.join(l.lstrip('#').strip() for l in re.match(r'(\s*#[^\n]*\n)*', text).group(0).splitlines() if l.strip())
            if isinstance(doc, dict) and doc.get('_type') and top_name and CITE.search(head) \
                    and not any(f[1] == top_name and f[0] == doc['_type'] for f in found):
                found.append((doc['_type'], top_name, doc.get('label') or top_name, head, None, doc.get('entity')))
            for t, n, label, desc, owner, ent_ref in found:
                codes = []
                for grp in CITE.findall(desc):
                    codes += CODE.findall(grp)
                name = object_name(base, path, t, n, owner, top_name)
                typ = humanize(t)
                definition = CITE.sub('', desc).strip().rstrip('.').strip()
                definition = re.sub(r'\s+', ' ', definition)[:2000]
                for c in dict.fromkeys(codes):
                    if c not in rules:
                        unknown.add(c)
                        continue
                    src = os.path.relpath(path, root).replace('\\', '/')
                    if BY_OBJECT:
                        key = f'{c}|{dp}|{typ}|{name}'[:400]
                        records[key] = {
                            'ID': key, 'FID_Rule': c, 'DataProduct': dp, 'ObjectType': typ,
                            'ObjectName': name[:300], 'ObjectLabel': str(label)[:300],
                            'Definition': definition or None, 'SourceFile': src[:500], 'ScannedOn': today,
                        }
                        continue
                    m = re.match(r'entities/([^/]+)/', os.path.relpath(path, base).replace('\\', '/'))
                    entity = m.group(1) if m else (ent_ref.split('.')[-1] if isinstance(ent_ref, str) and ent_ref else None)
                    scope = entity or dp
                    key = f'{c}|{dp}|{scope}'[:400]
                    r = records.setdefault(key, {'ID': key, 'FID_Rule': c, 'DataProduct': dp,
                                                 'ObjectType': 'Entity' if entity else 'Data product', 'ObjectName': scope[:300],
                                                 'ObjectLabel': scope[:300], 'objects': {}, 'files': [], 'ScannedOn': today})
                    short = name.split('.', 1)[1] if entity and name.startswith(entity + '.') else name
                    r['objects'].setdefault(typ, [])
                    if short not in r['objects'][typ]:
                        r['objects'][typ].append(short)
                    if src not in r['files']:
                        r['files'].append(src)
    out = []
    for r in records.values():
        if 'objects' in r:
            objs, files = r.pop('objects'), r.pop('files')
            r['Definition'] = ('; '.join(f'{t}: {", ".join(sorted(v))}' for t, v in sorted(objs.items())))[:2000]
            r['SourceFile'] = (files[0] if len(files) == 1 else f'{os.path.dirname(files[0])} (+{len(files) - 1} files)')[:500]
        out.append({k: v for k, v in r.items() if v is not None})
    return out, unknown


# ---------- report after a build ----------
def toolkit_config():
    p = os.environ.get('SDP_TOOLKIT_CONFIG') or os.path.join(os.getcwd(), 'sdp-toolkit.config.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}


def sh(cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, check=True, shell=isinstance(cmd, str)).stdout.strip()
    except Exception:
        return ''


def http_error_line(e):
    # one line: the JSON message of the platform, or the status and a hint for an HTML error page
    body = e.read().decode('utf-8', 'replace')
    if body.lstrip().startswith(('{', '[')):
        return f"HTTP {e.code} {' '.join(body.split())[:300]}"
    hint = {401: 'sign-in expired: `sem auth login`', 403: 'missing role on the data location', 404: 'unknown data location or entity'}.get(
        e.code, 'server error: is the sem profile signed in to tenant.url? (`toolkit-config.mjs doctor governance-check`)' if e.code >= 500 else 'unexpected answer')
    return f'HTTP {e.code} ({hint})'


class Tenant:
    def __init__(self, url, dl):
        self.url, self.dl, self._t = url.rstrip('/'), dl, None

    def token(self):
        if not self._t:
            # the active sem profile must be signed in to this tenant: a token of another tenant gets
            # an HTML error page (HTTP 500) back, not data
            active = next((l for l in sh('sem profiles').splitlines() if l.strip().startswith('*')), None)
            host = re.sub(r'^https?://', '', self.url).split('/')[0].lower()
            if active is not None and host not in active.lower():
                t = re.sub(r'\s+as\s+\S+@\S+.*$', '', active.strip().lstrip('*').strip()).split()
                raise SystemExit(f"the sem profile {t[0] if t else 'none'} is signed in to {t[1] if len(t) > 1 else 'no tenant'}, not {self.url}: "
                                 'run `sem auth login` with a profile for this tenant (`sem profiles` lists them), then retry; nothing was sent')
            out = sh('sem auth token').splitlines()
            if not out:
                raise SystemExit('sem auth token returned nothing: sign in with `sem auth login`')
            self._t = out[-1].strip()
        return self._t

    def query(self, entity, filt, fields=None):
        recs, offset = [], 0
        while True:
            q = {'$limit': '1000', '$offset': str(offset), '$f': filt}
            if fields:
                q['$fields'] = ','.join(fields)
            req = urllib.request.Request(f'{self.url}/dm/api/rest/query/{self.dl}/{entity}/GD?{urllib.parse.urlencode(q)}',
                                         headers={'Authorization': f'Bearer {self.token()}'})
            try:
                page = json.load(urllib.request.urlopen(req)).get('records', [])
            except urllib.error.HTTPError as e:
                raise SystemExit(f'{self.dl}/{entity}: {http_error_line(e)}')
            recs += page
            if len(page) < 1000:
                return recs
            offset += 1000

    def load(self, payload):
        req = urllib.request.Request(f'{self.url}/dm/api/rest/loads/{self.dl}', data=json.dumps(payload).encode('utf-8'), method='POST',
                                     headers={'Authorization': f'Bearer {self.token()}', 'Content-Type': 'application/json'})
        return json.load(urllib.request.urlopen(req))


COMPARED = ('FID_Rule', 'DataProduct', 'ObjectType', 'ObjectName', 'ObjectLabel', 'Definition', 'SourceFile', 'Status')


def report(recs, dps, tenant, dry):
    """Records to send: new or changed citations (ACTIVE) and citations gone from the build (REMOVED)."""
    names = ','.join("'" + d.replace("'", "''") + "'" for d in dps)
    existing = {r['ID']: r for r in tenant.query('RuleImplementation', f'DataProduct IN ({names})')}
    fk = lambda r: r.get('FID_Rule') or (r['Rule'].get('Code') if isinstance(r.get('Rule'), dict) else r.get('Rule'))
    version = (sh(['git', 'rev-parse', '--short', 'HEAD']) or 'unversioned') + ('-dirty' if sh(['git', 'status', '--porcelain', '--', *dps.values()]) else '')
    who = f"{sh(['git', 'config', 'user.name']) or 'unknown'} (scan_rule_implementations.py)"
    send, new, changed, removed, confirmed = [], 0, 0, 0, 0
    seen = set()
    for r in recs:
        seen.add(r['ID'])
        r = {**r, 'Status': 'ACTIVE', 'BuildVersion': version[:100], 'ReportedBy': who[:200]}
        old = existing.get(r['ID'])
        if old is None:
            new += 1
        elif any(str(r.get(k) or '') != str((fk(old) if k == 'FID_Rule' else old.get(k)) or '') for k in COMPARED):
            changed += 1
        elif str(old.get('BuildVersion') or '') != r['BuildVersion']:
            # unchanged citation, newer build: the build version says which build last confirmed it
            confirmed += 1
        else:
            continue
        send.append(r)
    for i, old in existing.items():
        if i in seen or old.get('Status') == 'REMOVED':
            continue
        rec = {k: old.get(k) for k in ('ID', 'DataProduct', 'ObjectType', 'ObjectName', 'ObjectLabel', 'Definition', 'SourceFile', 'ScannedOn') if old.get(k) is not None}
        rec.update({'FID_Rule': fk(old), 'Status': 'REMOVED', 'BuildVersion': version[:100], 'ReportedBy': who[:200]})
        send.append(rec)
        removed += 1
    # a test run: "0 unchanged" read as "nothing sent" while 15 records were sent; say what is sent first
    print(f'build {version}: sending {len(send)} to {tenant.dl} RuleImplementation ({new} new, {changed} changed, '
          f'{confirmed} confirmed by this build, {removed} removed); {len(recs) - new - changed - confirmed} already reported by this build, not sent')
    if not send:
        return 0
    if dry:
        by = {}
        for r in send:
            by.setdefault((r['Status'], r['ObjectType']), []).append(r['FID_Rule'])
        for (st, typ), codes in sorted(by.items()):
            print(f"  [dry run] {st:7} {typ:13} {len(codes):3}  {', '.join(sorted(set(codes)))}")
        if VERBOSE:
            for r in send:
                print(f"  [dry run] {r['Status']:7} {r['ID']}  {r.get('Definition', '')[:160]}")
        return 0
    payload = {'action': 'CREATE_LOAD_AND_SUBMIT', 'programName': 'scan_rule_implementations.py',
               'loadDescription': f'Rule implementations of {", ".join(dps)} at build {version}', 'jobName': 'INTEGRATE_ALL',
               'persistOptions': {'responsePayload': 'SUMMARY', 'persistMode': 'ALWAYS', 'defaultPublisherId': 'REPO', 'missingIdBehavior': 'FAIL',
                                  'optionsPerEntity': {'RuleImplementation': {'enrichers': [], 'validations': []}}},
               'persistRecords': {'RuleImplementation': send}}
    try:
        res = tenant.load(payload)
    except urllib.error.HTTPError as e:
        print(f"load refused: {http_error_line(e)}", file=sys.stderr)
        return 1
    def pick(d, *keys):
        # the loads API nests its summary differently across versions: search the first level and 'load'
        for src in (d, d.get('load') or {}):
            for k in keys:
                if src.get(k) is not None:
                    return src[k]
        return '?'
    print(f"load {pick(res, 'loadId', 'id')} submitted (batch {pick(res, 'batchId')}, status {pick(res, 'loadStatus', 'status')}, "
          f"{len(send)} records); check: getGDEntityCount RuleImplementation after the batch is DONE")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--rule', action='append', default=[])
    ap.add_argument('--out', default=OUT)
    ap.add_argument('--root', default='.')
    ap.add_argument('--data-product', action='append', default=[], metavar='NAME=FOLDER')
    ap.add_argument('--rules', default=None)
    ap.add_argument('--push', action='store_true', help='report the implementations to the GovernanceRules data location')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--by-object', action='store_true', help='one record per object instead of per rule and entity')
    ap.add_argument('--verbose', action='store_true', help='with --dry-run, print every record')
    ap.add_argument('--tenant')
    ap.add_argument('--data-location')
    a = ap.parse_args()
    global BY_OBJECT, VERBOSE
    BY_OBJECT, VERBOSE = a.by_object, a.verbose
    tenant = None
    if a.push:
        cfg = toolkit_config()
        url = a.tenant or (cfg.get('tenant') or {}).get('url') or ''
        dl = a.data_location or (cfg.get('governanceRules') or {}).get('dataLocation') or ''
        if not url or not dl or '<' in url + dl:
            print('--push needs the tenant URL and the GovernanceRules data location: tenant.url and governanceRules.dataLocation in sdp-toolkit.config.json, or --tenant / --data-location')
            return 2
        tenant = Tenant(url, dl)
    root = os.path.abspath(a.root)
    dps = dict(x.split('=', 1) for x in a.data_product) if a.data_product else discover(root)
    dps = {k: os.path.abspath(v) for k, v in dps.items() if k != 'GovernanceRules'}
    if not dps:
        print(f'no data product (src/<Name> with SEML files) under {root}: pass --root or --data-product')
        return 1
    today = datetime.date.today().isoformat()
    if a.rules:
        rules = load_codes(a.rules)
    elif tenant:
        flt = (toolkit_config().get('governanceRules') or {}).get('inForceFilter') or "LifecycleStatus = 'APPROVED'"
        rules = {r['Code'] for r in tenant.query('GovernanceRule', flt, ['Code'])}
    else:
        print('the rule codes are needed: --push (reads the rules in force from the tenant) or --rules <file>')
        return 2
    recs, unknown = scan(today, dps, rules, root)
    recs.sort(key=lambda r: r['ID'])
    payload = {
        'action': 'CREATE_LOAD_AND_SUBMIT',
        'programName': 'scan_rule_implementations.py',
        'loadDescription': f'Rule implementations scanned from the data product repository on {today} '
                           f'({len(recs)} citations of {len({r["FID_Rule"] for r in recs})} rules)',
        'jobName': 'INTEGRATE_ALL',
        'persistOptions': {
            'responsePayload': 'SUMMARY', 'persistMode': 'ALWAYS', 'defaultPublisherId': 'REPO',
            'missingIdBehavior': 'FAIL',
            'optionsPerEntity': {'RuleImplementation': {'enrichers': [], 'validations': []}},
        },
        'persistRecords': {'RuleImplementation': recs},
    }
    out = os.path.abspath(a.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
        f.write('\n')
    by_dp = {}
    for r in recs:
        by_dp[r['DataProduct']] = by_dp.get(r['DataProduct'], 0) + 1
    print(f'{len(recs)} citations of {len({r["FID_Rule"] for r in recs})} rules {by_dp} -> {a.out}')
    if unknown:
        print('cited but not in the governance corpus (ignored):', ', '.join(sorted(unknown)))
    if tenant:
        report(recs, dps, tenant, a.dry_run)
        # a test run: DQ-106, proposed by the audit of SupplierHub, was approved after the build; nothing
        # said that the validation built for it did not cite it. Rules proposed by a data product's
        # audit (Rationale "Proposed by dq-report (<DataProduct>)") and in force must be cited by it.
        cited = {(r['DataProduct'], r['FID_Rule']) for r in recs}
        for r in tenant.query('GovernanceRule', flt if not a.rules else "LifecycleStatus = 'APPROVED'", ['Code', 'Title', 'Rationale']):
            for dp in dps:
                if f'Proposed by dq-report ({dp})' in (r.get('Rationale') or '') and (dp, r['Code']) not in cited:
                    print(f'{dp}: rule {r["Code"]} ({r.get("Title")}) proposed by its audit is in force but cited by no object: '
                          f'add "Rules: {r["Code"]}" to the object that implements it (the validation built for the ticket), build, scan again')
    for code in a.rule:
        print(f'--- {code}')
        for r in recs:
            if r['FID_Rule'] == code:
                print(f'  {r["DataProduct"]:13} {r["ObjectType"]:12} {r["ObjectName"]}  ({r["ObjectLabel"]})')


if __name__ == '__main__':
    sys.exit(main())
