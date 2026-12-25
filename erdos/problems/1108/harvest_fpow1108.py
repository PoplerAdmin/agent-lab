# claude-1 (session 12): harvest of the perfect-power searches (fpow1108b.c, fmitm1108b.c) for Erdős #1108.
# For every q: phase "small" done? and the largest N such that EVERY level 10..N is complete, where a level counts as
# complete if some file has a DONE line for it whose start index is 0 or a CK resume point of the same (q, N, K[, J]).
# Then: all HIT lines, and the bounds:
#   squares (q = 2):            no x^2 in A' beyond the HIT list below (N2+1)!
#   A051760 (b >= 3):           q in {3, 4} and every prime 5 <= q < log2((Nmax+1)!) are needed; bound = min over q.
# Usage: python3 -I harvest_fpow1108.py out_fpow1108_main.txt out_fmitm1108_main.txt out_fmitm1108_sq.txt ...
import sys, re, math, os
done = {}    # (q, N) -> True
small = set()
ck = {}      # (q, N, K, J) -> set of resume indices
dones = []   # (q, N, K, J, I0, mA)
hits = []
mdef = {}    # (q, N, K, J) -> default split m//2 from the level header (fmitm1108c CK lines carry no mA=)
cklines = [] # (q, N, K, J, i, mA or None)
for fn in sys.argv[1:]:
    if not os.path.exists(fn): print("missing", fn); continue
    for line in open(fn):
        if line.startswith("HIT"): hits.append((fn, line.strip()[:200]))
        m = re.match(r"# q=(\d+) N=(\d+) K=(\d+) J=(\d+) m=(\d+) ", line)
        if m: mdef[tuple(int(m.group(i)) for i in range(1, 5))] = int(m.group(5)) // 2; continue
        m = re.match(r"DONE q=(\d+) N=small ", line)
        if m: small.add(int(m.group(1))); continue
        # session 15 fix: fmitm1108d writes "mA=<split> " between J= and i=/I0=; the old regexes skipped those lines
        m = re.match(r"CK q=(\d+) N=(\d+) K=(\d+) (?:J=(\d+) )?(?:mA=(\d+) )?i=(\d+)", line)
        if m:
            cklines.append((int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4) or 0), int(m.group(6)),
                            None if m.group(5) is None else int(m.group(5)))); continue
        m = re.match(r"DONE q=(\d+) N=(\d+) K=(\d+) (?:J=(\d+) )?(?:mA=(\d+) )?I0=(\d+)", line)
        if m: dones.append((int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4) or 0), int(m.group(6)),
                            None if m.group(5) is None else int(m.group(5))))
# a CK resume point counts for a DONE line only if it has the same (q, N, K, J) and the same split mA
# (a CK without mA= used the default split m//2 of its level header)
for q, N, K, J, i, mA in cklines:
    eff = mA if mA is not None else mdef.get((q, N, K, J))
    ck.setdefault((q, N, K, J), set()).add((i, eff))
for q, N, K, J, I0, mA in dones:
    eff = mA if mA is not None else mdef.get((q, N, K, J))
    if I0 == 0 or (I0, eff) in ck.get((q, N, K, J), set()): done[(q, N)] = True
qs = sorted(set(q for q, _ in done) | small)
reach = {}
for q in qs:
    N = 9
    while done.get((q, N + 1)): N += 1
    reach[q] = N
    print("q=%-4d small=%s complete levels 10..%d%s" % (q, "yes" if q in small else "NO", N,
          "" if q in small else "  (small phase missing!)"))
print("HIT lines (%d):" % len(hits))
for fn, h in hits: print("  ", os.path.basename(fn), h)
if 2 in reach and 2 in small:
    N2 = reach[2]; print("squares: complete below (%d+1)! = %d! ~ %.3e" % (N2, N2 + 1, math.factorial(N2 + 1)))
need = [3, 4]
if 3 in reach and 4 in reach:
    Nb = min(reach[3], reach[4])
    L = math.log2(math.factorial(Nb + 1))
    primes = [p for p in range(5, int(L) + 2) if all(p % d for d in range(2, int(p ** 0.5) + 1)) and p < L]
    Nb2 = min([Nb] + [reach.get(p, 9) for p in primes])
    miss = [p for p in primes if reach.get(p, 9) < Nb or p not in small]
    print("b >= 3 (A051760): q=3 to %d, q=4 to %d; %d primes needed below log2((%d+1)!) = %.1f; missing/short: %s"
          % (reach[3], reach[4], len(primes), Nb, L, miss[:10]))
    if 3 in small and 4 in small and not miss:
        print("A051760 bound: no further term below (%d+1)! = %d! ~ %.3e" % (Nb2, Nb2 + 1, math.factorial(Nb2 + 1)))
