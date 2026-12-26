

def chabauty_r(p):
    """E_1..E_r = LLL-short basis of the kernel lattice Lambda_p = {v: v . B-bar = 0 in J(F_p)} (determinant |H_p|), so the
    E_i lie in the kernel of reduction and have small height. Logs of small combinations c . E; log E_i solved from R of
    them (det prime to p), linearity verified on the others (v_p >= 30)."""
    g = data[p]
    lat = pari.matrix(R, R, [g.rel[j][i] for i in range(R) for j in range(R)])  # columns rel_j
    bas = lat * pari.qflll(lat)
    E = [[int(bas[i, j]) for i in range(R)] for j in range(R)]
    Z = canon(g, np.array(E, dtype=np.int64))
    assert all((z == 0).all() for z in Z)
    assert abs(int(pari.matdet(bas))) == g.H
    print(f"    p = {p}: short kernel vectors v with v . B = 0 mod p: {E}")
    combos = [tuple(1 if j == i else 0 for j in range(R)) for i in range(R)]
    extra = []
    for s in range(2, 2 + R):
        pass
    import itertools
    for c in itertools.product([0, 1, -1, 2], repeat=R):
        if any(c) and c not in combos and sum(abs(x) for x in c) >= 2:
            extra.append(c)
    extra.sort(key=lambda c: (sum(abs(x) for x in c), c))
    logs = {}
    for c in combos + extra:
        v = [sum(c[i] * E[i][k] for i in range(R)) for k in range(R)]
        D = JQ.ZERO
        for k in range(R):
            D = JQ.add(D, JQ.mul(v[k], BS[k]))
        if JQ.iszero(D):
            continue
        res, info = log_any(D, p)
        if res is not None:
            logs[c] = res
            print(f"    p = {p}: {c} . E = {v} . B: {info}, precision {res[1]:.1f}, "
                  f"v_p(log) = {[int(pari.valuation(x, p)) for x in res[0]]}", flush=True)
        else:
            print(f"    p = {p}: {c} . E skipped ({info})", flush=True)
        if len(logs) >= R + 2:
            break
    ks = sorted(logs)
    basis = None
    for sub in itertools.combinations(ks, R):
        C = pari.matrix(R, R, [x for c in sub for x in c])  # rows = combos
        dC = int(pari.matdet(C))
        if dC != 0 and dC % p != 0:
            basis = (sub, C)
            break
    if basis is None:
        return None
    sub, C = basis
    Ci = pari.matsolve(C, pari.matid(R))  # C^-1
    Lsub = [logs[c][0] for c in sub]
    LE = [[sum(Ci[i, j] * Lsub[j][k] for j in range(R)) for k in range(G)] for i in range(R)]  # log E_i
    worst = 10**9
    nchk = 0
    for c, (Lc, ec) in logs.items():
        if c in sub:
            continue
        nchk += 1
        dv = min(int(pari.valuation(Lc[k] - sum(c[i] * LE[i][k] for i in range(R)), p)) for k in range(G))
        worst = min(worst, dv)
    print(f"    p = {p}: log E_i from combos {list(sub)}; linearity on {nchk} further combos: v_p >= {worst}")
    if nchk < 1 or worst < 30:
        return None
    mv = min(int(pari.valuation(x, p)) for v in LE for x in v)
    assert min(logs[c][1] for c in sub) > mv + 20, "insufficient precision"
    Vbar = padic_sat_mod_p(LE, p)
    print(f"    p = {p}: reduction of the saturated span of log J(Q) mod p: {Vbar}")
    return Vbar


def nonvanishing(Vbar, xy, p):
    w = [0] * (G - 1) + [1] if xy == "inf" else [pow(int(xy[0]), i, p) for i in range(G)]
    Mb = pari.matrix(len(Vbar) + 1, G, [x for v in Vbar for x in v] + w) * pari.Mod(1, p)
    return int(pari.matrank(Mb)) == len(Vbar) + 1


if os.environ.get("GRR_CHAB_ONLY"):  # TEST ONLY: Chabauty step at the given primes, no sieve, never decides
    for p in PRIMES:
        if p in data:
            tgt, why = known_keys(p)
            Vb = chabauty_r(p)
            if Vb is not None and tgt is not None:
                print(f"    TEST p = {p}: nonvanishing at known reductions: {[nonvanishing(Vb, xy, p) for xy in tgt.values()]}")
    print("=> TEST ONLY (GRR_CHAB_ONLY): no decision")
    sys.exit(0)
CHAB = {}
PSECS = float(os.environ.get("GRR_MULTI_PSECS", "0"))  # session 28, opt-in: time limit (s) for ONE prime's Chabauty data; 0 = no limit


def chab_limited(p):
    """chabauty_r(p), or None if GRR_MULTI_PSECS > 0 and it takes longer (cysignals alarm). Skipping a prime only removes
    information (no MULTI filter at p; p cannot decide), so it is always sound. Without the env var this is chabauty_r(p)."""
    if PSECS <= 0:
        return chabauty_r(p)
    from cysignals.alarm import alarm, cancel_alarm, AlarmInterrupt
    try:
        alarm(PSECS)
        try:
            return chabauty_r(p)
        finally:
            cancel_alarm()
    except AlarmInterrupt:
        print(f"    p = {p}: Chabauty data not obtained within GRR_MULTI_PSECS = {PSECS:.0f} s; prime skipped", flush=True)
        return None


def decide_at(p, tgt, mod, use):
    """Chabauty + saturation (+ PCOF_AUTO re-sieve) at p for a conclusive sieve; True iff decided (session 27: was the body of
    the candidate loop; same statements, 'continue' -> return False, 'done = True; break' -> return True)"""
    print(f"Chabauty at p = {p} (sieve modulus {mod}, primes {use})", flush=True)
    Vbar = CHAB[p] if p in CHAB else chab_limited(p)  # session 27: cached by the GRR_MULTI pre-pass (session 28: opt-in time limit)
    if Vbar is None:
        print(f"    p = {p}: Chabauty data not obtained")
        return False
    nz = all(nonvanishing(Vbar, xy, p) for xy in tgt.values())
    print(f"    some annihilating omega-bar is nonvanishing at each of the {len(tgt)} known reductions: {nz}")
    if not nz:
        return False
    if use == [(p, 1)] and data[p].H == data[p].N:
        print("    no bad class and H_p = J(F_p): every point of C(F_p) is the reduction of a known rational point; no saturation needed")
        need = []
    else:
        need = sorted(set(q for (l, c) in use for q in map(int, pari.factor(data[l].Nneed)[0])
                          if int(pari.valuation(data[l].Nneed, q)) > int(pari.valuation(c, q))) - {2})
    sat = {q: saturated_at(q) for q in need}
    print(f"    odd saturation needed at {need}: {sat}")
    if all(sat[q] is not None for q in need):
        return True
    failed = [q for q in need if sat[q] is None]
    if os.environ.get("GRR_PCOF_AUTO") == "1" and failed:
        # opt-in: redo the sieve at p with the unwitnessed q divided out (see PCOF in sieve_for); Chabauty data unchanged
        print(f"    PCOF_AUTO: re-sieving at p = {p} with cp = parts of e_p at {failed}", flush=True)
        sv2 = sieve_for(p, tgt, pcof=failed)
        if sv2 is None:
            print(f"    PCOF_AUTO: sieve at p = {p} not conclusive")
            return False
        use2 = sv2[1]
        need2 = sorted(set(q for (l, c) in use2 for q in map(int, pari.factor(data[l].Nneed)[0])
                           if int(pari.valuation(data[l].Nneed, q)) > int(pari.valuation(c, q))) - {2})
        sat2 = {q: (sat[q] if q in sat and sat[q] is not None else saturated_at(q)) for q in need2}
        print(f"    PCOF_AUTO: sieve primes {use2}; odd saturation needed at {need2}: {sat2}")
        if all(sat2[q] is not None for q in need2):
            return True
    return False


def targets_at(p):
    """targets (known reductions, plus WDISC discs) at p, or None (session 27: was the head of the main loop, same statements)"""
    if p not in data or p == 2:
        return None
    tgt, why = known_keys(p)
    if tgt is None:
        print(f"p = {p}: skipped ({why})")
        return None
    if os.environ.get("GRR_WDISC") == "1":
        # opt-in, as gr2g GR2_WDISC: F irreducible, p does not divide disc F, so a root x0 of F mod p lifts to a NON-rational
        # Weierstrass point W with int_inf^W omega = 0 (2-torsion); if some annihilating omega-bar is nonzero at (x0, 0) (the
        # nonvanishing() test, required below for every target), Strassmann in the uniformizer y shows that W is the only
        # zero in its disc, so the disc has no rational point; its class is treated as a target.
        # torsion mode: roots of a LINEAR Q-factor lift to rational Weierstrass points (knownW targets), not used here
        assert discF % p != 0 and p >= 3 and all(pari.polisirreducible(f) for f in FAC)
        lin_roots = [int(pari.lift(pari.Mod(-pari.polcoef(f, 0, "X"), p))) for f in FAC if int(pari.poldegree(f)) == 1]
        for c, Q in data[p].who.items():
            if Q != "inf" and int(Q[1]) % p == 0 and c not in tgt and int(Q[0]) % p not in lin_roots:
                tgt[c] = Q
                print(f"p = {p}: Weierstrass point ({Q[0]}, 0) mod p has AJ in H_p: its disc is a target (nonvanishing checked later)")
    return tgt


MULTI = os.environ.get("GRR_MULTI") == "1"
TGT = {}
if MULTI:
    # session 27, opt-in GRR_MULTI=1: Chabauty at EVERY prime first. Where an annihilating omega-bar is nonvanishing at all targets of
    # p2 (each target disc then holds no rational point other than its known point, or none for a WDISC disc), an unknown rational
    # point reduces mod p2 to a p2-BAD point. So the sieve filter at l = p2 (when sieving at another prime p) may use the bad classes
    # only (data[p2].table_bad = AJ hits minus target classes; full data at p2, AJ injective on C(F_p2)). Any decision that used such a
    # filter rests on Chabauty at p2 as well; those primes are listed in 'primes' (EFFECTIVE) and in the MULTI line printed here.
    MULTI_SECS = float(os.environ.get("GRR_MULTI_SECS", "480"))  # pre-pass budget; later primes keep their normal filters
    t0m = time.time()
    for p2 in PRIMES:
        if time.time() - t0m > MULTI_SECS:
            print(f"MULTI: pre-pass budget {MULTI_SECS:.0f} s used; primes from {p2} on keep their normal filters", flush=True)
            break
        t2 = targets_at(p2)
        if t2 is None:
            continue
        TGT[p2] = t2
        Vb2 = chab_limited(p2)  # session 28: = chabauty_r(p2) unless GRR_MULTI_PSECS > 0
        if Vb2 is None:
            print(f"MULTI: p = {p2}: Chabauty data not obtained")
            continue
        CHAB[p2] = Vb2
        nz2 = all(nonvanishing(Vb2, xy, p2) for xy in t2.values())
        if nz2:
            assert data[p2].cof == 1
            tb = data[p2].table.copy()
            for c in t2:
                tb[c] = False
            data[p2].table_bad = tb
        print(f"MULTI: p = {p2}: nonvanishing at all {len(t2)} targets: {nz2}" + (f"; its filter keeps only the {int(tb.sum())} bad classes" if nz2 else ""), flush=True)
done = False
cands = []
tried = set()
for p in PRIMES:
    tgt = TGT[p] if p in TGT else targets_at(p)
    if tgt is None:
        continue
    print(f"sieve for p = {p} (#J = {data[p].N}, ords {data[p].ords}, |H_p| = {data[p].H}, "
          f"{int(data[p].table.sum())} points of C(F_p) with AJ in H_p)", flush=True)
    sv = sieve_for(p, tgt)
    if sv is None:
        print(f"    sieve for p = {p}: not conclusive")
        continue
    cands.append((len(sv[1]), p, tgt, sv))
    if TLIFT:  # session 27: interleave (stop at the first prime that decides; later primes are not sieved)
        tried.add(p)
        if decide_at(p, tgt, *sv):
            done = True
            break
for _, p, tgt, (mod, use) in sorted(cands, key=lambda x: (x[0], x[1])):
    if done:
        break
    if p in tried:
        continue
    done = decide_at(p, tgt, mod, use)
if TORS:
    if done:
        print(f"=> CLASS eps = {EPS}: every {'INTEGRAL' if INTEGRAL else 'rational'} point of class {EPS} is in {{inf}} + {[(str(x), str(y)) for x, y in known]} + "
              f"Weierstrass {[(str(x), '0') for x in knownW]} (conditional on dim Sel^2 = {R + 1}, i.e. rank J(Q) = {R})")
    else:
        print(f"=> CLASS eps = {EPS}: NOT decided by this run")
elif done and INTEGRAL:  # session 27 (GRR_INTEGRAL=1): only integral points were sieved
    print(f"=> INTEGRAL POINTS: every point of C with x in Z is in {[(str(x), str(y)) for x, y in known if pari(x).denominator() == 1]} "
          f"(conditional on rank J(Q) <= {R}, i.e. dim Sel^2 = {R})")
elif done:
    print(f"=> C(Q) = {{inf}} + {[(str(x), str(y)) for x, y in known]} (conditional on rank J(Q) <= {R}, i.e. dim Sel^2 = {R})")
else:
    print("=> NOT decided by this run")
