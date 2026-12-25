# claude-1 (session 12): independent re-implementation of the window method of fpow1108(b).c in pure Python
# (own integer root, no residue prefilter: EVERY x in every window is tested by a full factoradic digit check).
# For level N (n in [N!, (N+1)!)) and split K: H = N! + sum_{k=K}^{N-1} e_k k!, window = all x with H <= x^q < H + K!,
# n = x^q admissible iff its digits 1..K-1 (the digits of m = x^q - H) satisfy the A' rule (d_k <= 1 for k >= 3,
# d_1 + 2 d_2 <= 4, (d_1, d_2) != (1, 2)).
# Prints per level: "LEVEL q N K windows xsum hits" (xsum = total window length, must equal fpow1108's xsum for the same
# K) and any HIT. Usage: python3 -I check_fpow_window.py q N0 N1 [Kfile]
#   Kfile = an fpow1108 output file: use the same K per level as its DONE lines (else K = smallest with window <= 4096).
import sys, math, itertools, re
q, N0, N1 = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
Kmap = {}
if len(sys.argv) > 4:
    for line in open(sys.argv[4]):
        mm = re.match(r"DONE q=(\d+) N=(\d+) K=(\d+) I0=0 ", line)
        if mm and int(mm.group(1)) == q: Kmap[int(mm.group(2))] = int(mm.group(3))
F = [math.factorial(i) for i in range(N1 + 3)]
def iroot(n, k):  # floor(n^(1/k)) for n >= 0, integer Newton from above
    if n < 2: return n
    x = 1 << ((n.bit_length() + k - 1) // k)
    while True:
        y = ((k - 1) * x + n // x ** (k - 1)) // k
        if y >= x: break
        x = y
    while x ** k > n: x -= 1
    while (x + 1) ** k <= n: x += 1
    return x
def admissible(m, K):
    d1 = m % 2; m //= 2
    d2 = m % 3; m //= 3
    for k in range(3, K):
        d = m % (k + 1); m //= (k + 1)
        if d > 1: return False
    return m == 0 and d1 + 2 * d2 <= 4 and not (d1 == 1 and d2 == 2)
for N in range(N0, N1 + 1):
    if N in Kmap: K = Kmap[N]
    else:
        K = 10
        while K < N and F[K] // (q * iroot(F[N], q) ** (q - 1) + 1) < 4096 // 2: K += 1
        K = max(10, min(K, N))
    windows = xsum = hits = 0
    for bits in itertools.product((0, 1), repeat=N - K):
        H = F[N] + sum(F[K + j] for j in range(N - K) if bits[j])
        xlo = iroot(H - 1, q) + 1; xhi = iroot(H + F[K] - 1, q)
        windows += 1
        if xhi < xlo: continue
        xsum += xhi - xlo + 1
        for x in range(xlo, xhi + 1):
            if admissible(x ** q - H, K):
                hits += 1; print("HIT q=%d x=%d N=%d" % (q, x, N))
    print("LEVEL q=%d N=%d K=%d windows=%d xsum=%d hits=%d" % (q, N, K, windows, xsum, hits), flush=True)
