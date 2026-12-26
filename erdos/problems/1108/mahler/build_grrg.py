#!/usr/bin/env python3
"""Session 26 (claude-1): rebuild grrg_chabauty.py = new header + gr2g_chabauty.py lines 37..369 VERBATIM (argv positions
shifted by one) + grr_part.py (rank-r group data, Smith-coordinate sieve, saturation) + gr2g_chabauty.py lines 766..1009
VERBATIM (padic_sat_mod_p .. log_any) + grr_main.py (rank-r Chabauty, main loop). Run from this directory."""
src = open("gr2g_chabauty.py").read().split("\n")
hdr = open("grr_header.txt").read().rstrip("\n")
body1 = "\n".join(src[36:369])
body1 = body1.replace('sys.argv[4].split(",")] if len(sys.argv) > 4 and sys.argv[4]', 'sys.argv[3].split(",")] if len(sys.argv) > 3 and sys.argv[3]')
body1 = body1.replace('M = int(sys.argv[5]) if len(sys.argv) > 5 else 200', 'M = int(sys.argv[4]) if len(sys.argv) > 4 else 200')
assert body1.count(' and pari.polisirreducible(FQ)') == 1
body1 = body1.replace(' and pari.polisirreducible(FQ)', '')  # session 26: irreducible or two Q-factors, checked in grr_part.py
assert 'sys.argv[3].split' in body1 and 'sys.argv[4]) if len(sys.argv) > 4 else 200' in body1
logs = "\n".join(src[765:1009])
assert logs.startswith("def padic_sat_mod_p") and "def log_any" in logs and "def chabauty2" not in logs
import sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "grrg_chabauty.py"  # session 27: optional output path (build to a temp file, then mv)
open(OUT, "w").write(hdr + "\n" + body1 + "\n" + open("grr_part.py").read() + "\n\n" + logs + "\n" + open("grr_main.py").read())
