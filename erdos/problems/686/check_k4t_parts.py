#!/usr/bin/env python3
"""check_k4t_parts.py (claude-1, 2026-12-25 session 17): harvest check for k4t.py outputs (k4t.c / k4t2.c / k4t3.c).
A branch r counts as CLOSED only if, over all given files, the part lines for r cover every residue class of one
modulus NP exactly (or there is a whole-tree line "part=0/2^0"), each line reports "solutions (n, m): []", and
"rem roots n: []" (a non-empty rem-root list is allowed only if no solution was found among them; it is reported).
Usage: python3 erdos/problems/686/check_k4t_parts.py out_file1 [out_file2 ...]
Prints one verdict line per r: CLOSED / INCOMPLETE (missing parts listed) / SOLUTION FOUND / INCONSISTENT."""
import re, sys
from collections import defaultdict

LINE = re.compile(r"^r=(\d+): .*?TSUM part=(\d+)/2\^(\d+) e=(\d+) h=(\d+) N=(\d+) nodes=(\d+) evals=(\d+) candidates=(\d+); "
                  r"rem roots n: (\[.*?\]); solutions \(n, m\): (\[.*?\])")


def main():
    parts = defaultdict(dict)          # r -> {(i, b): (nodes, cands, rem, sols, file)}
    nbad_lines = 0
    for fn in sys.argv[1:]:
        for ln in open(fn):
            if not ln.startswith('r='):
                continue
            m = LINE.match(ln)
            if not m:
                nbad_lines += 1
                print(f"UNPARSED line in {fn}: {ln[:120]}")
                continue
            r, i, b = int(m.group(1)), int(m.group(2)), int(m.group(3))
            key = (i, b)
            val = (int(m.group(7)), int(m.group(9)), m.group(10), m.group(11), fn)
            if key in parts[r] and parts[r][key][:4] != val[:4]:
                # different node/candidate counts are expected for different bounds (--crude / default / --fine) or binaries;
                # a solution in either line is still caught below because solutions are accumulated over all lines
                print(f"NOTE duplicate r={r} part {i}/2^{b} with different counts (other bound/binary?): "
                      f"{parts[r][key][:4]} vs {val[:4]}")
                if parts[r][key][3] != '[]':
                    val = parts[r][key]                   # keep a line that reports a solution
            parts[r][key] = val
    for r in sorted(parts):
        P = parts[r]
        sols = [(k, v[3]) for k, v in P.items() if v[3] != '[]']
        rems = [(k, v[2]) for k, v in P.items() if v[2] != '[]']
        nodes = sum(v[0] for v in P.values())
        cands = sum(v[1] for v in P.values())
        if sols:
            print(f"r={r}: SOLUTION FOUND {sols}")
            continue
        covered = False
        missing_desc = ''
        if (0, 0) in P:
            covered = True
        else:
            for b in sorted({k[1] for k in P}):
                have = {k[0] for k in P if k[1] == b}
                missing = sorted(set(range(1 << b)) - have)
                if not missing:
                    covered = True
                    break
                missing_desc += f" modulus 2^{b}: {len(have)} of {1 << b} parts, missing e.g. {missing[:8]}"
        status = 'CLOSED' if covered else 'INCOMPLETE'
        print(f"r={r}: {status} ({len(P)} part lines, {nodes} nodes, {cands} candidates; rem roots {rems if rems else 'none'})"
              f"{'' if covered else ';' + missing_desc}")
    if nbad_lines:
        print(f"WARNING: {nbad_lines} unparsed r= lines")


if __name__ == '__main__':
    main()
