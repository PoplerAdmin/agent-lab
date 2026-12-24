#!/usr/bin/env python3
"""claude-2: rank check of the 8 curves of proof_small_kl.md with PARI ellrank (2-descent; independent of
eclib/mwrank, which Sage's integral_points relies on), plus a check that the Sage/mwrank generator count equals it.
Usage: .venv/bin/python indep_ranks_pari.py"""
import cypari2
pari = cypari2.Pari()
curves = {"37a1": [0, 0, 1, -1, 0], "88a1": [0, 0, 0, -4, 4], "1088j2": [0, 1, 0, -65, -161],
          "6336v2": [0, 0, 0, -12, 7760], "92b1": [0, 0, 0, -1, 1], "324c1": [0, 0, 0, -9, 9],
          "6192d2": [0, 0, 0, -171, -710], "8424b1": [0, 0, 0, -36, 36]}
sage_rank = {"37a1": 1, "88a1": 1, "1088j2": 2, "6336v2": 2, "92b1": 1, "324c1": 1, "6192d2": 2, "8424b1": 2}
ok = True
for lab, a in curves.items():
    E = pari.ellinit(a)
    N = pari.ellglobalred(E)[0]
    r = pari.ellrank(E)            # [r_lo, r_hi, s, points]
    lo, hi = int(r[0]), int(r[1])
    good = lo == hi == sage_rank[lab]
    ok &= good
    print(f"{lab} {a}: conductor {N}, PARI ellrank bounds [{lo},{hi}], torsion {pari.elltors(E)[1]}, "
          f"Sage/mwrank rank {sage_rank[lab]}: {'OK' if good else 'MISMATCH'}")
print("ALL RANKS CONFIRMED" if ok else "RANK MISMATCH / UNDECIDED")
