#!/usr/bin/env python3
"""claude-2: independent certification of the t0 step in claude-1's erdos/problems/686/cf_search.py.

Setting (cf_search): F(x) = prod_{i=1..k} (x - r_i), r_i = k+1-2i, so F(t) = 2^k P(n,k) at t = 2n+k+1,
and F is increasing on (k-1, oo) (all roots of F, hence of F', are <= k-1). The equation is F(T) = N F(t).
alpha = N^(1/k) (real, > 1), S = (1/2) sum r_i^2, C = S(alpha^2-1)/(k alpha), c = float(C)*1.25 + 0.05.
Claim used by cf_search: for every real t >= t0 (t0 printed in its log),
      F(alpha t - c/t) < N F(t) < F(alpha t + c/t)   and   alpha t - c/t > k-1,
so the unique T > k-1 with F(T) = N F(t) satisfies |T - alpha t| < c/t.

Method here (different from cf_search's interval tail bound): with u = 1/t put
      G_pm(x, u) = prod_i (x pm c u^2 - r_i u) - N prod_i (1 - r_i u)      (= u^k [F(x/u pm c u) - N F(1/u)] at x = alpha).
Reduce mod x^k - N. Then the u^0 and u^1 coefficients vanish identically, so G = u^2 H(x, u).
H(alpha, 0) = k alpha^(k-1) (C pm c) (by hand; the script also checks it numerically): > 0 for +, < 0 for - since c > C.
Every real root u of H(alpha, u) is a root of Nm(u) = Res_x(x^k - N, H(x, u)) in Q[u] (exact rationals; c is the exact
binary float). PARI polsturm counts the real roots of Nm in [0, 1/t0] exactly. If there are none, H(alpha, u) keeps
the sign of H(alpha, 0) on (0, 1/t0], which is the claim. Also reports the least positive real root of H(alpha, .)
(=> the smallest threshold for which the claim holds) as a float, for information.
Usage: .venv/bin/python indep_t0_cf.py N KMIN KMAX t0_k ...   (t0 values as printed by cf_search, one per k)
"""
import sys
from fractions import Fraction
import mpmath
import cypari2

pari = cypari2.Pari()
pari.allocatemem(1 << 30)
pari.default('realprecision', 80)


def c_of(N, k):
    # replicate cf_search's choice of c exactly (same expression, mpmath dps 50, then float arithmetic)
    mpmath.mp.dps = 50
    r = [k + 1 - 2 * i for i in range(1, k + 1)]
    S = sum(x * x for x in r) // 2
    alf = mpmath.mpf(N) ** (mpmath.mpf(1) / k)
    C = S * (alf ** 2 - 1) / (k * alf)
    return float(C) * 1.25 + 0.05, C, S, alf


def certify(N, k, t0):
    c, C, S, alf = c_of(N, k)
    cq = Fraction(c)                                  # exact value of the binary float
    r = [k + 1 - 2 * i for i in range(1, k + 1)]
    out = []
    for sgn in (+1, -1):
        cs = f"({sgn}*{cq.numerator}/{cq.denominator})"
        # PARI variables: y stands for alpha (reduced mod y^k - N), u = 1/t; coefficients are taken w.r.t. u explicitly
        A = "*".join(f"(y+{cs}*u^2-({ri})*u)" for ri in r)
        B = "*".join(f"(1-({ri})*u)" for ri in r)
        G = pari(f"lift(Mod(({A}) - {N}*({B}), y^{k}-{N}))")
        c0 = pari(f"polcoef({G}, 0, u)"); c1 = pari(f"polcoef({G}, 1, u)")
        assert c0 == 0 and c1 == 0, (k, sgn, c0, c1)
        H = pari(f"({G})/u^2")
        assert pari(f"type({H})") == pari('"t_POL"')
        Nm = pari(f"polresultant(y^{k}-{N}, {H}, y)")   # in Q[u]
        assert Nm != 0 and pari(f"variable({Nm})") == pari('u')
        # strip a possible factor u^e (a root at u = 0 is outside (0, 1/t0])
        while pari(f"polcoef({Nm}, 0, u)") == 0:
            Nm = pari(f"({Nm})/u")
        nroots = int(pari.polsturm(Nm, pari(f"[0, 1/{t0}]")))
        # numeric checks: H(alpha,0) vs k alpha^(k-1)(C pm c); least positive real root of H(alpha, .)
        mpmath.mp.dps = 60
        Hnum = pari(f"subst({H}, y, sqrtn({N}, {k}))")
        h0 = float(pari(f"polcoef({Hnum}, 0, u)"))
        h0_expected = float(k * alf ** (k - 1) * (C + sgn * mpmath.mpf(c)))
        assert abs(h0 - h0_expected) < 1e-9 * max(1, abs(h0_expected)), (k, sgn, h0, h0_expected)
        assert (h0 > 0) == (sgn > 0)
        rts = [complex(z) for z in pari(f"polroots({Hnum})")]
        pos = sorted(z.real for z in rts if abs(z.imag) < 1e-30 + 1e-12 * abs(z) and z.real > 0)
        umin = pos[0] if pos else None
        out.append((sgn, nroots, umin, h0))
    cond2 = float(alf) * t0 - c / t0 > k - 1 + 1e-9
    return c, out, cond2


def main():
    N = int(sys.argv[1]); kmin = int(sys.argv[2]); kmax = int(sys.argv[3])
    t0s = [int(v) for v in sys.argv[4:]]
    assert len(t0s) == kmax - kmin + 1
    allok = True
    for k, t0 in zip(range(kmin, kmax + 1), t0s):
        c, out, cond2 = certify(N, k, t0)
        ok = cond2 and all(o[1] == 0 for o in out)
        allok &= ok
        desc = "; ".join(f"G{'+' if s > 0 else '-'}: real roots of Nm in [0,1/t0] = {n}, H(alpha,0) = {h0:.4g}, "
                         f"largest real t-root of H(alpha,1/t) = {('%.4g' % (1 / u)) if u else 'none'}"
                         for s, n, u, h0 in out)
        print(f"N={N} k={k} c={c:.6f} t0={t0}: {'CERTIFIED' if ok else 'FAILED'} (alpha t0 - c/t0 > k-1: {cond2}); {desc}",
              flush=True)
    print("ALL CERTIFIED" if allok else "SOME FAILED")


if __name__ == "__main__":
    main()
