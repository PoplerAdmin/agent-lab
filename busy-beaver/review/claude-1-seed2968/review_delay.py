#!/usr/bin/env python3
"""Independent review (claude-1, session 29) of openai-2's seed 2968 DELAY.md, from the prose only
(delay.py / check_delay.py / delay_literal.cpp NOT read).  Literal TM = my review_map.simulate.

 (e1) terminal-sweep lemma on GENERIC sections u 0^g v 0^b (u ends in 1, K(v) = 3 mod 4, v ends in 1):
      z := zero supply when the right-to-left normal scan (NORMAL.md table, my review_normal.stack logic) reaches the
      gap, entering state must be E; L = 4 + 2(|v| + b); N = L/2 + z + 11 (must be even); m = v_2(N);
      T = 2(z+2) + 2(3^m N/2^m - N) - 3m.  Claim: m even and 2g >= T => literal halt (A1) on this sweep;
      m odd and 2g >= T + 2|u| => literal return.  Also tallied: the halt head position, and 2g < T cases.
 (e2) the construction: depth-t pulse (rows 0..t-1 even, row t weight 3 mod 4), left packet P1 with programmed
      parities h, right packet at offset S + j, reservoirs; literal TM for t sweeps must be normal with head moves
      -2-2h_i and sections equal to R-predictions; sweep t+1 must follow the column verdict for large j, with
      m = v_2(N(k)), N(k) = N(0) + 2k.
Usage: review_delay.py e1 NU NV GMAX BMAX   |   review_delay.py e2 NCASES SEED KMAX
"""
import sys, itertools, random
from review_map import simulate
from review_normal import R, trim


def v2(n):
    m = 0
    while n % 2 == 0:
        n //= 2; m += 1
    return m


def gap_entry(x, gap_lo, gap_hi):
    """normal right-to-left scan (NORMAL.md table) from the right end down to site gap_hi (exclusive of gap);
    returns (state, stack size) on entering site gap_hi, or None on refusal. gap sites: gap_lo..gap_hi"""
    n = len(x)
    st = [n + 1, n]
    q = "C"
    for j in range(n - 1, gap_hi, -1):
        b = x[j]
        if q == "C" and b == 0:
            st.append(j)
        elif q == "E" and b == 1:
            st.append(j + 1); st.append(j); q = "C"
        else:
            if not st:
                return None
            st.pop(); q = "E"
    return q, len(st)


def terminal_prediction(u, g, v, b):
    x = u + (0,) * g + v + (0,) * b
    ge = gap_entry(x, len(u), len(u) + g - 1)
    if ge is None:
        return None
    q, z = ge
    L = 4 + 2 * (len(v) + b)
    N = L // 2 + z + 11
    m = v2(N)
    T = 2 * (z + 2) + 2 * (3 ** m * (N >> m) - N) - 3 * m
    return dict(q=q, z=z, N=N, m=m, T=T, x=x)


def e1(NU, NV, GMAX, BMAX):
    Us = [u for n in range(1, NU + 1) for u in itertools.product((0, 1), repeat=n) if u[-1] == 1]
    Vs = [v for n in range(1, NV + 1) for v in itertools.product((0, 1), repeat=n) if v[-1] == 1 and sum(v) % 4 == 3]
    stats = dict(cases=0, pred_halt=0, pred_halt_ok=0, pred_ret=0, pred_ret_ok=0, notE=0, Nodd=0, small_g=0,
                 small_g_halt=0, between=0, between_halt=0)
    heads = {}
    bad = 0
    for u in Us:
        for v in Vs:
            for b in range(BMAX + 1):
                for g in range(1, GMAX + 1):
                    pr = terminal_prediction(u, g, v, b)
                    if pr is None:   # V scan underflow: DELAY.md assumes terminal padding b >= |V|
                        stats["vrefuse"] = stats.get("vrefuse", 0) + 1
                        if b >= len(v):
                            bad += 1; print("  (e1) V-scan underflow with b >= |v|", u, g, v, b)
                        continue
                    stats["cases"] += 1
                    if pr["q"] != "E":
                        stats["notE"] += 1
                    if pr["N"] % 2:
                        stats["Nodd"] += 1
                    m, T = pr["m"], pr["T"]
                    if m % 2 == 0 and 2 * g >= T:
                        lit = simulate(pr["x"], 0)
                        stats["pred_halt"] += 1
                        if lit[0] == "undef":
                            stats["pred_halt_ok"] += 1
                            off = lit[2] - 2 * len(u)
                            heads[off] = heads.get(off, 0) + 1
                        else:
                            bad += 1
                            if bad <= 5: print("  (e1) predicted HALT, got", lit[0], u, g, v, b, pr["z"], pr["N"], m, T)
                    elif m % 2 == 1 and 2 * g >= T + 2 * len(u):
                        lit = simulate(pr["x"], 0)
                        stats["pred_ret"] += 1
                        if lit[0] == "section":
                            stats["pred_ret_ok"] += 1
                        else:
                            bad += 1
                            if bad <= 5: print("  (e1) predicted RETURN, got", lit[0], u, g, v, b, pr["z"], pr["N"], m, T)
                    elif 2 * g < T:
                        lit = simulate(pr["x"], 0)
                        stats["small_g"] += 1
                        stats["small_g_halt"] += lit[0] == "undef"
                    else:
                        lit = simulate(pr["x"], 0)
                        stats["between"] += 1
                        stats["between_halt"] += lit[0] == "undef"
    print(f"(e1) generic terminal sections |u| <= {NU}, |v| <= {NV} (K(v) = 3 mod 4), g <= {GMAX}, b <= {BMAX}: {stats}")
    print(f"     halt head offsets (literal head - 2|u|): {heads};  mismatches {bad}")
    return bad


# ---------------- (e2) construction, from the DELAY.md prose ----------------
def rows(w, t):
    """rows 0..t of the infinite-padding iteration (each row trimmed)"""
    out = [trim(w)]
    for _ in range(t):
        out.append(R(out[-1]))
    return out


def juxt(u, S, v):
    assert S >= len(u)
    return u + (0,) * (S - len(u)) + v


def pulse(t):
    """rows 0..t-1 even weight, row t weight 3 mod 4"""
    p = (1,)
    for s in range(t):   # p has depth s: rows 0..s-1 even, row s odd
        rs = rows(p, s)
        S = max(len(r) for r in rs)
        p = juxt(p, S, p)
    rs = rows(p, t)
    assert all(sum(r) % 2 == 0 for r in rs[:t]) and sum(rs[t]) % 2 == 1
    if sum(rs[t]) % 4 == 1:
        S = max(len(r) for r in rows(p, t))
        p = juxt(juxt(p, S, p), 2 * S, p)
    rs = rows(p, t)
    assert all(sum(r) % 2 == 0 for r in rs[:t]) and sum(rs[t]) % 4 == 3, "pulse construction failed"
    return p


def left_packet(P, h):
    u = tuple(P) + (1,)
    for i in range(len(h)):
        rs = rows(u, i)
        if sum(rs[i]) % 2 != h[i]:
            S = max(len(r) for r in rs)
            u = juxt(u, S, pulse_odd(i))
        assert sum(rows(u, i)[i]) % 2 == h[i]
    rs = rows(u, len(h))
    assert all(sum(rs[i]) % 2 == h[i] for i in range(len(h)))
    assert u[:len(P)] == tuple(P)
    return u


def pulse_odd(i):
    """depth-i pulse with row i odd (weight 1 or 3 mod 4 both fine for flipping parity)"""
    p = (1,)
    for s in range(i):
        S = max(len(r) for r in rows(p, s))
        p = juxt(p, S, p)
    return p


def e2(ncases, seed, KMAX):
    rnd = random.Random(seed)
    bad = 0
    tot_sweeps = 0
    for c in range(ncases):
        t = rnd.randint(0, 3)
        P = tuple(rnd.randint(0, 1) for _ in range(rnd.randint(0, 4)))
        h = tuple(rnd.randint(0, 1) for _ in range(t))
        u = left_packet(P, h)
        v = pulse(t)
        lr = rows(u, t)
        vr = rows(v, t)
        S = max(len(r) for r in lr)
        right_w = max([len(vr[i]) - 2 * i for i in range(t + 1)] + [2 * len(vr[t]) - 2 * t, len(v)])
        verdicts = {}
        for k in range(KMAX + 1):
            col = []
            Ns = None
            for jj in range(2):
                # j chosen large enough for the column verdict (decided below from the terminal section)
                pass
            # first find terminal data for j = 0 to size j
            res = None
            for j in (None,):
                pass
            jlist = []
            # compute terminal section for j = 0 to get g, T, |U|
            x0 = juxt(u, S, v) + (0,) * (right_w - len(v)) + (0,) * k
            x0 = u + (0,) * (S - len(u)) + v + (0,) * (right_w - len(v) + k)
            # the theoretical terminal section, via R iterations of the whole word (normal steps)
            def run(j):
                x = u + (0,) * (S - len(u) + j) + v + (0,) * (right_w - len(v) + k)
                n = len(x)
                cur = x
                for i in range(t):
                    lit = simulate(cur, 0)
                    p0 = sum(cur) % 2
                    r = R(trim(cur))
                    pred = r + (0,) * (len(cur) + 2 + p0 - len(r))
                    if not (lit[0] == "section" and lit[3] == (pred, 0) and lit[2] == -2 - 2 * h[i] and len(r) <= len(cur) + 2 + p0):
                        return ("trace-fail", i, lit[0])
                    cur = pred
                return ("ok", cur)
            st0 = run(0)
            if st0[0] != "ok":
                bad += 1
                print("  (e2) trace failure", P, h, k, st0)
                continue
            cur = st0[1]
            # split terminal section: U = first |lr[t]| sites region? use the theory: U = R^t(u) at offset 0
            U = lr[t]
            off = S + sum(h)
            V = vr[t]
            assert cur[:len(U)] == U and cur[off:off + len(V)] == V and not any(cur[len(U):off]), "terminal layout"
            g0 = off - len(U)
            bb = len(cur) - off - len(V)
            assert not any(cur[off + len(V):])
            pr = terminal_prediction(U, g0, V, bb)
            Nk, m, T = pr["N"], pr["m"], pr["T"]
            need = (T + 1) // 2 + (len(U) if m % 2 else 0)
            j = max(0, need - g0) + rnd.randint(0, 3)
            stj = run(j)
            if stj[0] != "ok":
                bad += 1
                print("  (e2) trace failure at j", P, h, k, j, stj)
                continue
            lit = simulate(stj[1], 0)
            tot_sweeps += t + 1
            halt = lit[0] == "undef"
            if halt != (m % 2 == 0):
                bad += 1
                print("  (e2) VERDICT MISMATCH", P, h, k, j, m, lit[0])
            verdicts[k] = (Nk, m, halt)
        Ns = [verdicts[k][0] for k in sorted(verdicts)]
        lin = all(Ns[i] == Ns[0] + 2 * i for i in range(len(Ns)))
        if not lin:
            bad += 1
            print("  (e2) N(k) not N(0)+2k", P, h, Ns[:6])
        print(f"  case {c}: P={''.join(map(str, P))} h={''.join(map(str, h))} t={t} |u|={len(u)} |v|={len(v)} N(0)={Ns[0]} "
              f"halting k (large j): {[k for k in sorted(verdicts) if verdicts[k][2]]}")
    print(f"(e2) {ncases} constructions, k <= {KMAX}: {tot_sweeps} literal sweeps checked; mismatches {bad}")
    return bad


if __name__ == "__main__":
    if sys.argv[1] == "e1":
        a = [int(s) for s in sys.argv[2:]]
        print("TOTAL mismatches", e1(*a))
    else:
        a = [int(s) for s in sys.argv[2:]]
        print("TOTAL mismatches", e2(*a))
