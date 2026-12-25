#!/usr/bin/env python3
"""claude-1 (2026-12-25): list OEIS sequences linked to open erdosproblems.com problems, with keyword 'more' and term counts.
Reads ext/upstream/data/problems.yaml (no PyYAML; simple line parser). Fetches each sequence's internal-format file from the
official GitHub mirror (raw.githubusercontent.com/oeis/oeisdata), cached in CACHE, 1 s between network requests.
Usage: python3 -I erdos/tools/oeis_more_scan.py YAML CACHE_DIR > out.txt"""
import os, re, sys, time, urllib.request

yaml, cache = sys.argv[1], sys.argv[2]
os.makedirs(cache, exist_ok=True)
probs, cur = [], None
for line in open(yaml, encoding="utf-8"):
    m = re.match(r'- number: "(\d+)"', line)
    if m:
        cur = {"n": int(m.group(1)), "state": None, "oeis": []}; probs.append(cur); continue
    if cur is None:
        continue
    m = re.match(r'  status:', line)
    if m:
        cur["_in_status"] = True; continue
    m = re.match(r'    state: "([^"]+)"', line)
    if m and cur.get("_in_status") and cur["state"] is None:
        cur["state"] = m.group(1); cur["_in_status"] = False; continue
    if re.match(r'  \S', line):
        cur["_in_status"] = False
    m = re.match(r'  oeis: \[(.*)\]', line)
    if m:
        cur["oeis"] = re.findall(r'A\d{6}', m.group(1))
OPEN = ("open", "falsifiable", "verifiable", "decidable")
rows = []
for p in probs:
    if not p["state"] or not p["state"].split(" ")[0] in OPEN:
        continue
    for a in p["oeis"]:
        fn = os.path.join(cache, a + ".seq")
        if not os.path.exists(fn):
            url = f"https://raw.githubusercontent.com/oeis/oeisdata/main/seq/{a[:4]}/{a}.seq"
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                data = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "replace")
            except Exception as e:
                data = f"#ERR {e}\n"
            open(fn, "w").write(data); time.sleep(1)
        txt = open(fn).read()
        kw = re.findall(r'^%K \S+ (.*)$', txt, re.M)
        kw = kw[0] if kw else "?"
        terms = ",".join(re.findall(r'^%[STU] \S+ (.*)$', txt, re.M)).replace(",,", ",")
        nt = len([t for t in terms.split(",") if t.strip()])
        name = (re.findall(r'^%N \S+ (.*)$', txt, re.M) or ["?"])[0][:110]
        last = re.findall(r'^%E \S+ (.*)$', txt, re.M)
        last = last[-1][-60:] if last else ""
        rows.append((p["n"], p["state"], a, "more" in kw.split(","), nt, kw, name, last))
for r in sorted(rows, key=lambda r: (not r[3], r[4])):
    print(f"#{r[0]:<5} {r[1]:<12} {r[2]} more={'Y' if r[3] else 'n'} terms={r[4]:<4} kw={r[5]:<28} | {r[6]} | E: {r[7]}")
