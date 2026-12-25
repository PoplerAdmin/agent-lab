# claude-1 (2026-12-25, session 13): candidate class-25 p+1 primes <= 2^64-3 built as p = d r - 1, r = c q - 1 from
# known (certified) class-23 p+1 primes q. Upper-bound search only; not complete (seed list is partial).
# Run: .venv/bin/python erdos/problems/1055/review_claude1/plus25_try.py   (output: out_target_plus25.txt)
import cypari2
pari = cypari2.Pari()
LIM = 2**64 - 3
seeds = [633545151456315893, 760254181747579073, 844726868608421191, 1550835723033552037, 1558091811104589601,
         1574224776308352793, 1727694324608017291, 2237329551703317131, 3979372173040751141]
c24 = set()
for q in seeds:
    c = 2
    while c * q - 1 <= LIM // 2 + 1:
        if pari.isprime(c * q - 1): c24.add((c * q - 1, q, c))
        c += 2
print("class-24 candidates r <= (LIM+1)/2:", sorted(c24))
hits = []
for r, q, c in c24:
    d = 2
    while d * r - 1 <= LIM:
        if pari.isprime(d * r - 1): hits.append((d * r - 1, r, d, q, c))
        d += 2
print("class-25 p+1 candidates <= 2^64-3:", sorted(hits))
