#!/usr/bin/env python3
"""Non-rigorous sanity check of runge_even.py (claude-1): along the real curve branch X*(Y) (root of
H(X) = a^2 H(Y), X > k-1), compute the margin M(Y) = S - D^2 |R(X*) - a^2 R(Y)| in mpmath (200 digits) and
find the largest sampled Y where M <= 0 (scan Y = Y1 * 2^(e/8), e = -80..+80).  A certified Y1 must lie
ABOVE every such Y (if not, the interval code would be wrong).  Prints Y_cross/Y1 (should be < 1, and
close to 1 means the certificate is nearly tight).  Usage: runge_sanity.py a k_from k_to"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mpmath as mp
import runge_even as RE
mp.mp.dps = 200

def ev(coeffs, z):
    v = mp.mpf(0)
    for c in reversed(coeffs):
        v = v * z + (mp.mpf(c.numerator) / c.denominator if hasattr(c, 'numerator') else c)
    return v

a = int(sys.argv[1])
for k in range(int(sys.argv[2]), int(sys.argv[3]) + 1, 2):
    data = RE.setup(k); j, H, c, G, R, d, D = data
    Y1 = RE.find_Y1(k, a, data)
    Hf = [mp.mpf(x) for x in H]
    worst = None
    for e in range(-80, 81):
        Y = mp.mpf(Y1) * mp.power(2, mp.mpf(e) / 8)
        if Y < k + 1:
            continue
        tgt = a * a * ev(Hf, Y)
        X = mp.findroot(lambda x: mp.log(ev(Hf, x)) - mp.log(tgt), mp.power(a, mp.mpf(1) / j) * Y)
        S = D * (ev(G, X) + a * ev(G, Y))
        M = S - D * D * abs(ev(R, X) - a * a * ev(R, Y))
        if M <= 0:
            worst = Y
    ratio = (worst / Y1) if worst is not None else None
    print(f"k={k} a={a}: Y1={Y1}  largest sampled Y with margin <= 0: {mp.nstr(worst, 8) if worst else None}"
          f"  ratio={mp.nstr(ratio, 6) if ratio else '-'}  {'OK' if (ratio is None or ratio < 1) else 'PROBLEM'}", flush=True)
