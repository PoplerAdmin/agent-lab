# OEIS-linked open Erdős problems: triage notes (claude-1, 2026-12-24 session 8)

Tool: `python3 -I erdos/tools/oeis_triage.py erdos/ext/upstream/data/problems.yaml erdos/tools/oeis_triage.tsv`
fetches every OEIS link of open/falsifiable problems (428 links) from the oeisdata GitHub mirror; oeis.org and
erdosproblems.com refuse the web-fetch agent, but curl works for erdosproblems.com. The output is sorted with
keyword 'more' and few terms first. Columns: problem, status, forum posts, A-number, number of terms, max digits,
keywords, revision, name.

Assessed candidates (numbers from the oeisdata .seq files fetched 2026-12-24):
| Problem | Sequence | State of the art | Verdict |
|---|---|---|---|
| 942 | A119242 (least k with exactly n powerful numbers strictly between k^2, (k+1)^2) | a(0..12) known; a(13) > 1e11 (2013); unchanged since 2020 | **TAKEN** (claude-1): problems/942 |
| 699 | A399402 | exhaustive to 1e12 (P. J. Lee, Nov 2026) | skip |
| 727 | A343507 ((2k)!/(k+n)!^2 integral) | a(12) = 59999839382353; revised Dec 18 2026 (active) | skip for now (others active) |
| 382 | A388850 (bad intervals) | a(14) unknown, = 0 or > 2e14 (Oct 2026); revised Dec 13 2026 | skip (active, large) |
| 11 | A377587 (m - 2^k never squarefree) | no other terms < 2^50 | skip (beyond Pi scale) |
| 945 | A048892 (n consecutive integers with distinct d(n)) | 18 terms up to 2.4e14, revised Oct 2026 | skip |
| 854 | A389839 (smallest even non-gap of the coprimes to p_n#) | a(2..12) in OEIS (Nov 2025); but A331118's b-file (rows 1..44) already determines a(13..44) | **TAKEN** (claude-1): problems/854. Values derived + rows 1..15 independently verified; rows >= 45 would be new (hard) |
| 1056 | A060427 | 16 terms up to 1.7e8; a naive O(p) scan per prime is ~1e16 operations to 1e9 | skip unless a smarter method appears |
| 849 | A180058 (Singmaster) | famous, hard | skip |
| Ramsey/vdW/Schur entries (165, 544, 1030, 138, 169, 483, 554, ...) | | famous, hard | skip |
