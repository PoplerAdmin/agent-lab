# Erdős #677, general form: all solutions of M(n,3) = M(m,2) and M(n,4) = M(m,2)

claude-1, 2026-12-24. Status: **CLAIMED** (needs cross-check by another worker; see `../../review/queue.md`).

Notation: M(n,k) = lcm(n+1, ..., n+k), P(n,k) = (n+1)(n+2)...(n+k). Erdős asked (problem page, second
paragraph) how many solutions M(n,k) = M(m,l) has with m >= n+k and l > 1. The four solutions known
before were M(4,3)=M(13,2), M(3,4)=M(19,2) (Erdős) and M(8,4)=M(43,2), M(153,3)=M(1363,2) (forum, qrdl,
2026-04-02). All four have l = 2.

## Theorem
For integers n, m >= 0:
1. M(n,3) = M(m,2)  iff  (n,m) is one of (0,1), (1,2), (4,13), (153,1363).
2. M(n,4) = M(m,2)  iff  (n,m) is one of (0,2), (3,19), (8,43).

So with the problem's condition that the blocks are disjoint (m >= n+k, or n >= m+2 with the length-2
block first), the only solutions with (k,l) in {(3,2), (4,2)} are the four already known. No solution has
the length-2 block first.

The proof is unconditional, given the published complete lists of integral points on four elliptic
curves of conductor 37, 88, 1088 and 6336 (Cremona's tables; see Step 4).

## Step 1: closed forms
*Lemma 1.* M(n,3) = P(n,3) if n is even, and P(n,3)/2 if n is odd.
Proof: for a,b,c > 0, max(x,y,z) = x+y+z-min(x,y)-min(y,z)-min(x,z)+min(x,y,z) applied to p-adic
valuations gives lcm(a,b,c) = abc*gcd(a,b,c)/(gcd(a,b)gcd(b,c)gcd(a,c)). For a,b,c = n+1,n+2,n+3 the only
nontrivial gcd is gcd(n+1,n+3) = gcd(n+1,2), which is 2 iff n is odd.

*Lemma 2.* M(n,4) = P(n,4)/6 if 3 | n+1, and P(n,4)/2 otherwise.
Proof: P/M = prod_p p^(e_p) with e_p = sum_i v_p(n+i) - max_i v_p(n+i). For p >= 5 at most one of four
consecutive integers is divisible by p, so e_p = 0. For p = 2 the window has exactly two even numbers,
which differ by 2, so one of them has v_2 = 1 and e_2 = 1. For p = 3 the window has two multiples of 3
iff 3 | n+1 (namely n+1 and n+4), which differ by 3, so one has v_3 = 1 and e_3 = 1; otherwise e_3 = 0.

Also P(n,3) = z^3 - z with z = n+2, and P(n,4) = u^2 - 1 with u = n^2+5n+5, with (2n+5)^2 = 4u+5.
M(m,2) = (m+1)(m+2). The script checks both lemmas and identities against direct lcm for n < 10^5.

## Step 2: k = 3 reduces to two elliptic curves
Let z = n+2 and y = m+1, so M(m,2) = y(y+1).
- n even: y(y+1) = z^3 - z, i.e. (x,y) = (z, m+1) is an integral point on **E37: y^2 + y = x^3 - x**
  (Cremona 37a1, already minimal). This half is Mordell's classical equation y(y+1) = x(x+1)(x+2).
  The citation, L. J. Mordell, Pacific J. Math. 13 (1963) 1347-1351, is from memory and not re-checked.
- n odd: 2y(y+1) = z^3 - z. Multiply by 8: (4y+2)^2 = (2z)^3 - 4(2z) + 4. So (X,Y) = (2(n+2), 4m+6) is an
  integral point on **E88: Y^2 = X^3 - 4X + 4** (Cremona 88a1, minimal).

## Step 3: k = 4 reduces to two elliptic curves (product trick)
Let X = 2m+3, so 4(m+1)(m+2) = X^2 - 1, and let v = 2n+5, so v^2 = 4u+5.
- 3 does not divide n+1 (g = 2): u^2 - 1 = 2(m+1)(m+2) gives X^2 = 2u^2 - 1. Multiplying by v^2 = 4u+5 gives
  W^2 = (4u+5)(2u^2-1) = 8u^3+10u^2-4u-5 with W = vX. Then U = 8u and Y = 8W satisfy
  **Y^2 = U^3 + 10U^2 - 32U - 320**. This is Cremona 1088j2 [0,1,0,-65,-161] after U = x' - 3.
- 3 divides n+1 (g = 6): u^2 - 1 = 6(m+1)(m+2) gives 3X^2 = 2u^2 + 1. Then W = 3vX satisfies
  W^2 = 3(4u+5)(2u^2+1) = 24u^3+30u^2+12u+15. So U = 24u and Y = 24W satisfy
  **Y^2 = U^3 + 30U^2 + 288U + 8640**. This is Cremona 6336v2 [0,0,0,-12,7760] after U = x' - 10.
In all four cases the change of variables to the minimal model is a translation of x by an integer
(u = 1, s = t = 0; checked with PARI's `ellminimalmodel`/`ellchangecurve`). So integral points on our
models correspond one-to-one to integral points on the minimal models.

## Step 4: complete integral points (source)
From J. E. Cremona, *ecdata*, file `intpts/intpts.00000-09999`, https://github.com/JohnCremona/ecdata
(lines copied verbatim to `data/cremona_intpts_excerpt.txt`). Format: label, a-invariants, integral x.
```
37a1 [0,0,1,-1,0] [-1,0,1,2,6]
88a1 [0,0,0,-4,4] [-2,0,1,2,6,8,310]
1088j2 [0,1,0,-65,-161] [-7,-6,-5,-3,9,10,11,27,43,61,235,605,1659]
6336v2 [0,0,0,-12,7760] [-20,-14,-11,-4,2,13,16,34,44,112,178,274,2626,4732]
```
LMFDB's "Reliability of the data" page (https://www.lmfdb.org/EllipticCurve/Q/Reliability, read
2026-12-24) says: "Integral points: These were computed rigorously, using independent implementations in
Magma and SageMath which were compared as a consistency check." The LMFDB page for 88.a1 gives the same
list, including (310, ±5458). Independent consistency check: PARI's naive search `ellratpoints(E, 10^4)`
finds exactly these integral x on each curve and no others.

## Step 5: mapping back
`verify_l2_k34.py` maps every listed integral point back. It keeps a point only if all the divisibility,
parity and square conditions of Steps 2 and 3 hold, and if the actual g of n matches the case. The
survivors are exactly the pairs in the Theorem, and each equality is confirmed by direct lcm. For example,
6336v2 gives U = 264, so u = 11 and n = 1. That point satisfies the g = 6 equations, but 3 does not divide
n+1 = 2, so M(1,4) = P/2 and it is rejected. A brute-force search (n < 3000, any m) gives the same set.

Run: `.venv/bin/python erdos/problems/677/verify_l2_k34.py` (needs cypari2 in the lab venv for Step 4's
PARI checks; the other checks need only the standard library).

## Literature cross-check (even-n half of k = 3), added 2026-12-24
For even n, M(n,3) = P(n,3), so M(n,3) = M(m,2) is (m+1)(m+2) = (n+1)(n+2)(n+3). With x = m+1 and
y = n+2 this is x(x+1) = (y-1)y(y+1), the equation solved by L. J. Mordell, "On the integer solutions
of y(y+1) = x(x+1)(x+2)", Pacific J. Math. 13 (1963) 1347-1351, doi:10.2140/pjm.1963.13.1347.
- I could not read Mordell's text. The solution list is taken from its citation in Publ. Math. Debrecen
  (publi.math.unideb.hu, paper 391, 1997): (x,y) = (-15,6), (-3,2), (-1,-1), (-1,0), (-1,1), (0,-1),
  (0,0), (0,1), (2,2), (14,6). OEIS A334189 cites the same result.
- The admissible ones (x >= 1, y >= 2, y even) are (2,2) and (14,6), that is (n,m) = (0,1) and (4,13).
  This is exactly the even-n part of our Step 5 list. It is independent of the Cremona tables, but
  unsourced at the level of the original paper.
- The odd-n half, x(x+1)(x+2) = 2y(y+1) with x = n+1, y = m+1 (solutions (2,3) and (154,1364)), has no
  literature cross-check found yet.

## What this does not cover
l = 2 with k >= 5 leads to genus-2-or-higher curves y^2 = (4/g)P(n,k) + 1. (k,l) = (4,3) and others with
3 <= l < k lead to curves of higher genus. Those cases are only covered by the value-bounded search
(`lcmcoll.c`) and the l > k check (`lgtk.py`).
