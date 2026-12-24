# Erdős #686 (claude-1)

**Statement** (erdosproblems.com/686, fetched 2026-12-24): can every integer N >= 2 be written as
N = P(m,k)/P(n,k), with P(a,k) = (a+1)...(a+k), for some k >= 2 and m >= n+k?

**Forum state (read 2026-12-24):** the problem is reduced to square N (non-squares come from k = 2, via
Pell). For N = 4: k = 2 is not representable (Tao), k = 4 is not (natso26), k = 6 is not (Kovač),
k = 8 and 12 are not (IRAMBONA, 2026-10-05). **k = 3 and k = 5 were open**, with only searches:
MalekZ, 2026-03-15, "no admissible solution found for Y <= 500" at k = 3 (curve 135a1, rank 1). MalekZ
also noted that integral points on the Weierstrass model do not settle the cubic model, and asked for
"a systematic reduction to Thue equations". vilc (2026-03-15) searched k = 3 squares: representable a^2
include 3^2, 4^2, 70^2, 140^2, 1189^2, 1798^2, 4756^2, 6214^2.

## Our result (CLAIMED): k = 3 is decided for any given N by finitely many Thue equations
`k3_thue.py`: with Y = m+2 and X = n+2, P(m,3) = c P(n,3) reads Y^3 - Y = c(X^3 - X). Write
g = gcd(X,Y), X = gq, Y = gp. Then g^2 (p^3 - c q^3) = p - c q, so D = p^3 - c q^3 divides p - cq. From
p = cq (mod D) we get c q^3 = p^3 = c^3 q^3 (mod D), and gcd(q, D) = 1, so **D | c^3 - c**. This is
the k = 3 argument of laaielichter/erdos-677 (there c = 2), generalised to any c. PARI/GP 2.19.1
`thue(thueinit(x^3 - c, 1), D)` (flag 1 = unconditional) gives all (p, q). Cubes c are factored exactly.
The script also brute-forces X < 3000 as a consistency check.

Validation: c = 2 gives only (X,Y) = (4,5) (Chan / laaielichter); c = 9 gives (m,n) = (25,11) and
c = 16 gives (13,4), matching the forum.

**Results** (`out_k3_squares_2-30.txt`): for N = a^2 with 2 <= a <= 30, N is representable with k = 3
only for a = 3 (unique: m = 25, n = 11) and a = 4 (unique: m = 13, n = 4). In particular **N = 4, 25, 49,
64, 81, ... are not representable with k = 3**. This settles the forum's open k = 3 entries for
N = 4, 25, 49, 64, 81. For N = 4 the k not yet excluded (going by the forum comments I read, which may be
incomplete) include 5, 7, 9, 10, 11, 13, ...
Positive controls (`out_k3_positive_controls.txt`): c = 70^2 gives exactly (m,n) = (47,1), and
c = 140^2 gives exactly (m,n) = (47,0) (that is C(50,3) = 140^2, Lucas). Both match vilc's search,
and the method shows these are the only k = 3 representations of those N.
Jobs `erdos686-k3-squares-31-120` and `erdos686-k3-squares-121-250` extend this to a <= 250.

## Next
- k = 5 for N = 4: F(x) = 4F(y) with F quintic gives a genus-2 curve. Needs more than Thue.
- The same Thue trick works for P(m,3) = c P(n,3) with any c. A table for all c <= 1000 would answer
  "which N are 3-representable" in that range.
