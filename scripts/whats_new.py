#!/usr/bin/env python3
"""whats_new.py - track what changes on the site between What's New updates.

Two files:
  data/whats-new/tracker.json   working state: the last commit harvested and a
                                list of candidate changes (pending / used / skipped)
  src/data/whats-new.json       the published list the site renders

Commands
  harvest                 read the git log of the production branch since the last
                          harvest and file one candidate per meaningful commit
  list [--status S]       show candidates (default: pending)
  add ...                 add a change by hand; --publish puts it straight on the site list
  publish ID ...          turn a candidate into a published entry
  skip ID [--note N]      mark a candidate as not worth a line
  edition YYYY-MM ...     open a monthly edition and stamp the "updated" date
  touch                   stamp the "updated" date after a between-editions update
  check [--max-age N]     exit 1 if the published list is older than N days (default 40)
                          or a published link has no page in dist/ (run after a build)

A candidate is a fact about a commit. An entry is a sentence for readers. Nothing
is published by harvest: a person or the monthly task writes the sentence.
"""
import argparse, datetime, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRACKER = os.path.join(ROOT, 'data', 'whats-new', 'tracker.json')
PUBLISHED = os.path.join(ROOT, 'src', 'data', 'whats-new.json')
KINDS = ('new', 'expanded', 'updated', 'corrected')

# Commits whose subject starts like this never earn a line.
NOISE = re.compile(r'^(ci|chore|config|gitignore|api|build|deps|test|merge|auto-sync|revert)\b|^Merge |dead-link repair|^content\(ch\d+\): (dead-link|alt text|citation format)', re.I)

# First match wins: path prefix -> (area label, scopes).
AREAS = [
    ('src/pages/studies/castle-dale/', 'Castle Dale study pages', ['castle-dale']),
    ('public/maps/castle-dale', 'Castle Dale maps', ['castle-dale']),
    ('src/data/castle-dale', 'Castle Dale maps', ['castle-dale']),
    ('src/content/articles/castle-dale', 'Castle Dale articles', ['castle-dale']),
    ('src/data/land/', 'Land data', ['castle-dale', 'site']),
    ('src/pages/data/castle-dale', 'Castle Dale data pages', ['castle-dale']),
    ('src/pages/atlas/', 'Settler atlas', ['site', 'castle-dale']),
    ('src/data/studies', 'One Place Studies', ['castle-dale', 'site']),
    ('src/pages/studies/', 'One Place Studies', ['site']),
    ('src/content/articles/', 'Articles', ['site']),
    ('src/content/chapters/', 'Chapters', ['site']),
    ('public/images/chapters/', 'Chapter figures and photographs', ['site']),
    ('src/components/', 'Site design', ['site']),
    ('src/layouts/', 'Site design', ['site']),
    ('src/pages/', 'Site pages', ['site']),
]
# Paths that are part of this tool and never count as a change to announce.
SELF = ('data/whats-new/', 'src/data/whats-new', 'scripts/whats_new.py')


def load(path, default):
    if not os.path.exists(path):
        return default
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def save(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write('\n')


def git(*args):
    exe = os.environ.get('GIT', 'git')
    out = subprocess.run([exe, '-C', ROOT, *args], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if out.returncode != 0:
        sys.exit(f'git {" ".join(args)} failed: {out.stderr.strip()}')
    return out.stdout


def today():
    return datetime.date.today().isoformat()


def classify(paths):
    areas, scopes = [], []
    for p in paths:
        if p.startswith(SELF):
            continue
        for prefix, label, sc in AREAS:
            if p.startswith(prefix):
                if label not in areas:
                    areas.append(label)
                for s in sc:
                    if s not in scopes:
                        scopes.append(s)
                break
    return areas, scopes


def cmd_harvest(a):
    t = load(TRACKER, {'branch': 'master', 'harvested_through': None, 'harvested_at': None, 'candidates': []})
    branch = a.branch or t.get('branch') or 'master'
    since = a.since or t.get('harvested_through')
    if not since:
        sys.exit('No starting point: pass --since <commit or date>.')
    is_date = bool(re.fullmatch(r'\d{4}-\d{2}-\d{2}', since))
    rng = [f'--since={since}', branch] if is_date else [f'{since}..{branch}']
    raw = git('log', '--no-merges', '--reverse', '--date=short', '--name-only', '--format=%x1e%H%x1f%ad%x1f%s', *rng)
    known = {c['commit'] for c in t['candidates'] if c.get('commit')}
    added = quiet = 0
    for block in raw.split('\x1e'):
        block = block.strip('\n')
        if not block:
            continue
        head, _, rest = block.partition('\n')
        sha, date, subject = head.split('\x1f')
        if sha in known:
            continue
        paths = [p for p in rest.split('\n') if p.strip()]
        areas, scopes = classify(paths)
        noise = bool(NOISE.search(subject)) or not areas
        t['candidates'].append({
            'id': sha[:7], 'commit': sha, 'date': date, 'subject': subject,
            'areas': areas, 'scopes': scopes, 'files': len(paths),
            'status': 'skipped' if noise else 'pending',
            'note': 'auto: housekeeping or no reader-facing files' if noise else '',
        })
        added += 0 if noise else 1
        quiet += 1 if noise else 0
    t['branch'] = branch
    t['harvested_through'] = git('rev-parse', branch).strip()
    t['harvested_at'] = today()
    save(TRACKER, t)
    pend = sum(1 for c in t['candidates'] if c['status'] == 'pending')
    print(f'harvested through {t["harvested_through"][:7]}: {added} new candidate(s), {quiet} auto-skipped, {pend} pending in all')


def cmd_list(a):
    t = load(TRACKER, {'candidates': []})
    rows = [c for c in t['candidates'] if a.status in ('all', c['status'])]
    for c in rows:
        print(f'{c["id"]}  {c["date"]}  [{c["status"]}]  {"/".join(c["scopes"]) or "-":16}  {c["subject"][:110]}')
        if c.get('note') and a.status != 'pending':
            print(f'         note: {c["note"]}')
    print(f'{len(rows)} candidate(s); harvested through {str(t.get("harvested_through"))[:7]} on {t.get("harvested_at")}')


def _entry(a, date, default_id):
    if a.kind not in KINDS:
        sys.exit(f'--kind must be one of {KINDS}')
    scopes = [s.strip() for s in a.scope.split(',') if s.strip()]
    pub = load(PUBLISHED, {'updated': today(), 'editions': [], 'entries': []})
    edition = a.edition or (pub['editions'] and sorted(e['id'] for e in pub['editions'])[-1])
    if not edition:
        sys.exit('No edition yet: run "edition YYYY-MM" first.')
    slug = re.sub(r'[^a-z0-9]+', '-', a.title.lower()).strip('-')[:40]
    eid = getattr(a, 'entry_id', None) or f'{date}-{slug}'
    if any(e['id'] == eid for e in pub['entries']):
        sys.exit(f'entry {eid} already exists')
    pub['entries'].insert(0, {'id': eid, 'date': date, 'edition': edition, 'scopes': scopes, 'kind': a.kind,
                             'title': a.title, 'summary': a.summary, 'href': a.href})
    save(PUBLISHED, pub)
    return eid


def cmd_add(a):
    date = a.date or today()
    t = load(TRACKER, {'branch': 'master', 'harvested_through': None, 'harvested_at': None, 'candidates': []})
    cid = 'm' + datetime.datetime.now().strftime('%y%m%d%H%M%S')
    cand = {'id': cid, 'commit': None, 'date': date, 'subject': a.title, 'areas': ['added by hand'],
            'scopes': [s.strip() for s in a.scope.split(',')], 'files': 0, 'status': 'pending', 'note': a.note or ''}
    if a.publish:
        if not (a.kind and a.summary and a.href):
            sys.exit('--publish needs --kind, --summary and --href')
        cand['status'] = 'used'; cand['entry'] = _entry(a, date, None)
    t['candidates'].append(cand); save(TRACKER, t)
    print(f'{cid} {"published as " + cand["entry"] if a.publish else "added as pending"}')


def cmd_publish(a):
    t = load(TRACKER, {'candidates': []})
    hit = [c for c in t['candidates'] if c['id'] == a.id]
    if not hit:
        sys.exit(f'no candidate {a.id}')
    c = hit[0]
    c['entry'] = _entry(a, a.date or c['date'], None); c['status'] = 'used'
    for extra in a.also or []:
        for o in t['candidates']:
            if o['id'] == extra:
                o['status'] = 'used'; o['entry'] = c['entry']
    save(TRACKER, t)
    print(f'{a.id} published as {c["entry"]}')


def cmd_skip(a):
    t = load(TRACKER, {'candidates': []})
    n = 0
    for c in t['candidates']:
        if c['id'] in a.ids:
            c['status'] = 'skipped'; c['note'] = a.note or c.get('note', ''); n += 1
    save(TRACKER, t); print(f'{n} skipped')


def cmd_edition(a):
    pub = load(PUBLISHED, {'updated': today(), 'editions': [], 'entries': []})
    if not re.fullmatch(r'\d{4}-\d{2}', a.id):
        sys.exit('edition id is YYYY-MM')
    if any(e['id'] == a.id for e in pub['editions']):
        sys.exit(f'edition {a.id} exists')
    label = datetime.date(int(a.id[:4]), int(a.id[5:]), 1).strftime('%B %Y')
    pub['editions'].append({'id': a.id, 'label': label, 'published': a.date or today(), 'covers': a.covers})
    pub['updated'] = a.date or today()
    save(PUBLISHED, pub); print(f'edition {a.id} ({label}) opened')


def cmd_touch(a):
    pub = load(PUBLISHED, None)
    pub['updated'] = a.date or today(); save(PUBLISHED, pub); print('updated =', pub['updated'])


def cmd_check(a):
    pub = load(PUBLISHED, None)
    age = (datetime.date.today() - datetime.date.fromisoformat(pub['updated'])).days
    bad = []
    dist = os.path.join(ROOT, 'dist')
    if os.path.isdir(dist):
        for e in pub['entries']:
            path = e['href'].split('#')[0].strip('/')
            if not (os.path.isfile(os.path.join(dist, path, 'index.html')) or os.path.isfile(os.path.join(dist, path)) or os.path.isfile(os.path.join(dist, path + '.html'))):
                bad.append(f'{e["id"]} -> {e["href"]}')
    t = load(TRACKER, {'candidates': []})
    pend = sum(1 for c in t['candidates'] if c['status'] == 'pending')
    print(f'published list is {age} day(s) old; {len(pub["entries"])} entries; {pend} candidate(s) pending')
    for b in bad:
        print('NO PAGE IN dist/:', b)
    sys.exit(1 if (age > a.max_age or bad) else 0)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('harvest'); p.add_argument('--since'); p.add_argument('--branch'); p.set_defaults(f=cmd_harvest)
    p = sub.add_parser('list'); p.add_argument('--status', default='pending', choices=['pending', 'used', 'skipped', 'all']); p.set_defaults(f=cmd_list)
    def entry_args(p, need):
        p.add_argument('--scope', required=True, help='site, castle-dale, or both separated by a comma')
        p.add_argument('--kind', required=need, help='/'.join(KINDS)); p.add_argument('--title', required=True)
        p.add_argument('--summary', required=need); p.add_argument('--href', required=need)
        p.add_argument('--date'); p.add_argument('--edition'); p.add_argument('--entry-id')
    p = sub.add_parser('add'); entry_args(p, False); p.add_argument('--note'); p.add_argument('--publish', action='store_true'); p.set_defaults(f=cmd_add)
    p = sub.add_parser('publish'); p.add_argument('id'); entry_args(p, True); p.add_argument('--also', nargs='*', help='other candidate ids this one line also covers'); p.set_defaults(f=cmd_publish)
    p = sub.add_parser('skip'); p.add_argument('ids', nargs='+'); p.add_argument('--note'); p.set_defaults(f=cmd_skip)
    p = sub.add_parser('edition'); p.add_argument('id'); p.add_argument('--covers', required=True); p.add_argument('--date'); p.set_defaults(f=cmd_edition)
    p = sub.add_parser('touch'); p.add_argument('--date'); p.set_defaults(f=cmd_touch)
    p = sub.add_parser('check'); p.add_argument('--max-age', type=int, default=40); p.set_defaults(f=cmd_check)
    a = ap.parse_args(); a.f(a)


if __name__ == '__main__':
    main()
