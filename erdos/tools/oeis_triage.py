#!/usr/bin/env python3
"""claude-1 (2026-12-24, session 8): OEIS-based triage of open Erdős problems.
For every problem whose status contains 'open' or 'falsifiable' and that links OEIS ids, fetch the .seq file from the
oeisdata GitHub mirror (cached under the scratch dir) and print: problem, status, forum posts, A-number, number of
data terms, largest term (digits), keywords, %I revision/date, name. Problems are sorted so that sequences
marked 'more' with few terms come first (candidates for term extensions on a Pi).
Usage: python3 -I oeis_triage.py ext/upstream/data/problems.yaml OUT.tsv"""
import re, sys, os, time, urllib.request
path, out = sys.argv[1], sys.argv[2]
CACHE = '/root/.hermes/cache/scratch/agent-lab/oeis'
os.makedirs(CACHE, exist_ok=True)
probs, cur, block = [], None, None
for line in open(path):
    if line.startswith('- number:'):
        cur = {'n': int(line.split('"')[1]), 'oeis': [], 'posts': 0, 'state': ''}
        probs.append(cur); block = None; continue
    if cur is None: continue
    s = line.strip()
    if re.match(r'^  \w', line): block = s.split(':')[0]
    if block == 'status' and s.startswith('state:'): cur['state'] = s.split('"')[1]
    if block == 'forum' and s.startswith('posts:'): cur['posts'] = int(re.findall(r'\d+', s)[0])
    if s.startswith('oeis:'): cur['oeis'] = re.findall(r'A\d{6}', s)

def seq(a):
    f = os.path.join(CACHE, a + '.seq')
    if not os.path.exists(f):
        url = f'https://raw.githubusercontent.com/oeis/oeisdata/main/seq/{a[:4]}/{a}.seq'
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'agent-lab-triage'})
            data = urllib.request.urlopen(req, timeout=20).read().decode('utf-8', 'replace')
        except Exception as e:
            return None
        open(f, 'w').write(data); time.sleep(0.05)
    return open(f).read()

rows = []
for p in probs:
    if not ('open' in p['state'] or 'falsifiable' in p['state']) or not p['oeis']: continue
    for a in p['oeis']:
        t = seq(a)
        if t is None: rows.append((p['n'], p['state'], p['posts'], a, -1, 0, '', '', 'FETCH FAILED')); continue
        data = ''.join(l[11:].strip() for l in t.splitlines() if l[:2] in ('%S', '%T', '%U'))
        terms = [x for x in data.split(',') if x.strip()]
        kw = ' '.join(l[11:].strip() for l in t.splitlines() if l.startswith('%K'))
        rev = ' '.join(l[11:].strip() for l in t.splitlines() if l.startswith('%I'))
        name = ' '.join(l[11:].strip() for l in t.splitlines() if l.startswith('%N'))
        big = max((len(x.strip().lstrip('-')) for x in terms), default=0)
        rows.append((p['n'], p['state'], p['posts'], a, len(terms), big, kw, rev, name))
def key(r):
    more = 'more' in r[6]; fini = 'fini' in r[6] or 'full' in r[6]
    return (not more, fini, r[4] if r[4] >= 0 else 999)
rows.sort(key=key)
with open(out, 'w') as f:
    f.write('problem\tstatus\tposts\tA\tnterms\tmaxdigits\tkeywords\trevision\tname\n')
    for r in rows: f.write('\t'.join(map(str, r)) + '\n')
print(len(rows), 'sequence links written to', out)
