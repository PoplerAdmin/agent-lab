#!/usr/bin/env python3
"""Independent review (claude-1, 2026-12-26 session 29) of openai-2's seed 2968 NORMAL.md (normal branch as a
counter) and the lemmas DELAY.md builds on.  Written from the prose of NORMAL.md / DELAY.md only; openai-2's
delay.py, fast.cpp, check_delay.py, test_fast.py, sweep.py were NOT read.  The literal TM simulator is my own
(review_map.py:simulate, written for the session-12/24 review of NOTES.md).

Checks (all e = 0):
 (a) stack(): the right-to-left table of NORMAL.md ("Reversing the stack": C,0 push j; E,1 push j+1 then j;
     C,1 / E,0 pop nearest; marker p_0 = 0 -> A at -2, p_0 = 1 -> A at -4; output = p_0 zeros then sites
     0..n+1 with zeros exactly at remaining stack sites; refusal = pop on empty stack) against the literal TM:
     on every accepted input the literal TM must return a section with exactly that word, head -2-2p_0 and the
     step count 3 + sum(outward 2/6) + 7 + sum(return costs 2 / 4 / 2+4(k-j)) + marker (2 for p_0 = 0, 6 for p_0 = 1
     per NORMAL.md 'Costs': "2 or 6 at the final marker").
     On refused inputs the literal outcome is tallied (halt / return); a return must differ from the would-be
     prediction or involve an exterior carry -- we only tally.
 (b) R() (left-to-right reservoir, "infinite-padding version") against stack(): normal iff |R(w)| <= n+2+p_0, and
     output = R(w) zero-padded to n+2+p_0.
 (c) counting identity ones(R(w)) = 2A - floor(K/2).
 (d) packet separation (DELAY.md "Building separated packets"): if K(v) even, S >= |u|, S + p(u) >= |R(u)| then
     R(u 0^(S-|u|) v) = R(u) padded to S+p(u), followed by R(v).
Usage: review_normal.py MAXLEN_ab MAXLEN_c MAXU MAXV
"""
import sys, itertools
from review_map import simulate


def stack(x):
    """NORMAL.md table. x = data word (tuple of 0/1), physical left to right, sites 0..n-1.
    Returns ('ok', out, p0, steps) or ('refuse', j)."""
    n = len(x)
    st = [n + 1, n]          # top = nearest = last element
    q = "C"                  # e = 0: C at 2n with tail 0101
    steps = 3 + sum(2 if b else 6 for b in x) + 7
    for j in range(n - 1, -1, -1):
        b = x[j]
        if q == "C" and b == 0:
            st.append(j); steps += 2
        elif q == "E" and b == 1:
            st.append(j + 1); st.append(j); steps += 4; q = "C"
        else:  # C,1 or E,0
            if not st:
                return ("refuse", j)
            k = st.pop(); steps += 2 + 4 * (k - j); q = "E"
    p0 = 0 if q == "C" else 1
    steps += 2 if p0 == 0 else 6
    zs = set(st)
    out = (0,) * p0 + tuple(0 if s in zs else 1 for s in range(n + 2))
    return ("ok", out, p0, steps)


def R(w):
    """infinite-padding reservoir rule of NORMAL.md, from the prose. w: any 0/1 tuple (trailing zeros allowed)."""
    p0 = sum(w) % 2
    out = [0] * p0
    p, d, spill = p0, 0, False
    for x in w:
        if p == 1:
            out.append(0 if spill else 1)
            d += 1; spill = False
        else:
            out.append(1 if d > 0 else 0)
            spill = (x == 1 and d < 2)
            d = max(0, d - 1 - x)
        p ^= x
    out += [1] * d
    while out and out[-1] == 0 and len(out) > p0:   # trim trailing zero data, keep the leading zeros
        out.pop()
    # leading zeros are retained even if everything else is zero
    return tuple(out)


def trim(w):
    w = list(w)
    while w and w[-1] == 0:
        w.pop()
    return tuple(w)


def words(maxlen):
    for n in range(maxlen + 1):
        for x in itertools.product((0, 1), repeat=n):
            yield x


def check_ab(maxlen):
    acc = ref = bad = halt_ref = ret_ref = 0
    bad_b = 0
    for x in words(maxlen):
        s = stack(x)
        lit = simulate(x, 0)
        n = len(x)
        w = trim(x)
        r = R(w)
        p0 = sum(x) % 2
        crit = len(r) <= n + 2 + p0
        if s[0] == "ok":
            acc += 1
            _, out, p0s, steps = s
            if not (lit[0] == "section" and lit[3] == (out, 0) and lit[2] == -2 - 2 * p0s and lit[1] == steps):
                bad += 1
                if bad <= 5:
                    print("  (a) MISMATCH", x, s, lit[:3], lit[3])
            if not crit or tuple(r) + (0,) * (n + 2 + p0 - len(r)) != out:
                bad_b += 1
                if bad_b <= 5:
                    print("  (b) MISMATCH accepted", x, out, r)
        else:
            ref += 1
            if lit[0] == "undef":
                halt_ref += 1
            else:
                ret_ref += 1
            if crit:
                bad_b += 1
                if bad_b <= 5:
                    print("  (b) MISMATCH refused but criterion holds", x, r)
    print(f"(a)/(b) all words of length <= {maxlen}, e = 0: accepted {acc}, refused {ref} (literal: {halt_ref} undefined, "
          f"{ret_ref} returns); (a) mismatches {bad}; (b) mismatches {bad_b}")
    return bad + bad_b


def check_c(maxlen):
    bad = cnt = 0
    for x in words(maxlen):
        w = trim(x)
        K = sum(w)
        A = sum(1 for j in range(len(w)) if sum(w[j:]) % 2 == 1)
        cnt += 1
        if sum(R(w)) != 2 * A - K // 2:
            bad += 1
            if bad <= 5:
                print("  (c) MISMATCH", x, R(w), A, K)
    print(f"(c) counting identity on all {cnt} words of length <= {maxlen}: mismatches {bad}")
    return bad


def check_d(maxu, maxv, extra=3):
    bad = cnt = 0
    U = [trim(u) for u in words(maxu) if trim(u) == u]          # right-trimmed packets (incl. empty)
    V = [v for v in words(maxv) if v and v[-1] == 1 and sum(v) % 2 == 0]
    for u in U:
        Ru = R(u)
        pu = sum(u) % 2
        Smin = max(len(u), len(Ru) - pu)
        for S in range(Smin, Smin + extra + 1):
            for v in V:
                cnt += 1
                lhs = R(u + (0,) * (S - len(u)) + v)
                rhs = trim(Ru + (0,) * (S + pu - len(Ru)) + R(v))
                if lhs != rhs:
                    bad += 1
                    if bad <= 5:
                        print("  (d) MISMATCH", u, S, v, lhs, rhs)
    # negative control: drop the evenness of v -> the lemma must fail somewhere
    neg = 0
    for u in U[:200]:
        Ru = R(u); pu = sum(u) % 2
        S = max(len(u), len(Ru) - pu)
        for v in (w for w in words(maxv) if w and w[-1] == 1 and sum(w) % 2 == 1):
            if R(u + (0,) * (S - len(u)) + v) != trim(Ru + (0,) * (S + pu - len(Ru)) + R(v)):
                neg += 1
    print(f"(d) separation lemma: {cnt} (u, S, v) cases, |u| <= {maxu}, |v| <= {maxv}, S in [Smin, Smin+{extra}]: mismatches {bad}; "
          f"negative control (odd v): {neg} failures (expected > 0)")
    return bad


if __name__ == "__main__":
    a = [int(t) for t in sys.argv[1:]] or [12, 18, 9, 9]
    tot = check_ab(a[0]) + check_c(a[1]) + check_d(a[2], a[3])
    print("TOTAL mismatches", tot)
