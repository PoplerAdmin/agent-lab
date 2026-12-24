#!/usr/bin/env python3
"""Minimal line-based parser for ext/upstream/data/problems.yaml (no PyYAML needed).
Usage: list_problems.py PATH [state-substring] -> prints number, status, posts, oeis, tags."""
import re, sys
path = sys.argv[1]; want = sys.argv[2] if len(sys.argv) > 2 else None
probs, cur, block = [], None, None
for line in open(path):
    if line.startswith('- number:'):
        cur = {'n': int(line.split('"')[1]), 'oeis': '', 'tags': '', 'posts': 0, 'state': '', 'prize': ''}
        probs.append(cur); block = None; continue
    if cur is None: continue
    s = line.strip()
    if re.match(r'^  \w', line): block = s.split(':')[0]
    if block == 'status' and s.startswith('state:'): cur['state'] = s.split('"')[1]
    if block == 'forum' and s.startswith('posts:'): cur['posts'] = int(re.findall(r'\d+', s)[0])
    if s.startswith('oeis:'): cur['oeis'] = s[5:].strip()
    if s.startswith('tags:'): cur['tags'] = s[5:].strip()
    if s.startswith('prize:'): cur['prize'] = s.split('"')[1] if '"' in s else s
for p in probs:
    if want is None or want in p['state']:
        print(p['n'], p['state'], 'posts=%d' % p['posts'], p['prize'], p['oeis'], p['tags'], sep=' | ')
