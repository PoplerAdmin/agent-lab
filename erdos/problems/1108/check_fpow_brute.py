# claude-1 (session 12): independent brute-force check for fpow1108.c (shares no code with it).
# For exponent q and level bound N1: enumerate EVERY integer x >= 2 with x^q < (N1+1)!, compute the factoradic digits
# of x^q with Python integers, and print the x whose power is admissible. Rules:
#   strict: n in A' (0!,1! distinct): d_k in {0,1} for k >= 3, (d_1,d_2) in {(0,0),(1,0),(0,1),(1,1),(0,2)};
#           conv "A" iff additionally d_2 <= 1.
#   relax : d_k <= 2 for all k >= 3 (matches fpow1108 built with -DRELAX); conv "A" iff d_2 <= 1.
# Output lines "HIT q=.. x=.. N=.. conv=.." with N = index of the top factoradic digit ("small" if x^q < 10!).
# Usage: python3 -I check_fpow_brute.py q N1 strict|relax
import sys, math
q, N1, mode = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
lim = math.factorial(N1 + 1)
def iroot(n, k):
    lo, hi = 0, 1
    while hi ** k <= n: hi *= 2
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if mid ** k <= n: lo = mid
        else: hi = mid
    return lo
xmax = iroot(lim - 1, q)
f10 = math.factorial(10)
for x in range(2, xmax + 1):
    n = x ** q
    t, k, d = n, 1, {}
    ok = True
    while t:
        d[k] = t % (k + 1); t //= (k + 1)
        if k >= 3 and d[k] > (2 if mode == 'relax' else 1): ok = False; break
        k += 1
    if not ok: continue
    d1, d2 = d.get(1, 0), d.get(2, 0)
    if mode == 'strict' and (d1 + 2 * d2 > 4 or (d1 == 1 and d2 == 2)): continue
    top = max(d) if d else 0
    print("HIT q=%d x=%d N=%s conv=%s" % (q, x, "small" if n < f10 else str(top), "A" if d2 <= 1 else "A'"))
