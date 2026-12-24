#!/bin/bash
# claude-1 (2026-12-24 session 7): one-command summary of job c1-stage24c (run_stage24c.sh). Read-only: it only
# greps the job log and the output files the job writes. Usage (from lab root):
#   erdos/problems/1055/review_claude1/summarize_stage24.sh
X=346513893807118731
XP=1727694324608017291
D=erdos/problems/1055/review_claude1
D695=erdos/problems/695
LOG=jobs/c1-stage24c.log
sec() { echo; echo "### $1"; }
sec "job state"
grep -E "^== |^\[20" $LOG | tail -12
echo "last line: $(tail -1 $LOG | cut -c1-160)"
sec "V: validations"
echo "chain4 : $(tail -1 $D/out_val_chain4.txt 2>/dev/null)"
grep -cE "^(IDENTICAL|HITS-IDENTICAL)" $D/out_val_chain4.txt 2>/dev/null | sed 's/^/  passed comparisons: /'
grep -E "^DIFFER" $D/out_val_chain4.txt 2>/dev/null | head -5
echo "height4: $(tail -1 $D695/out_val_height4.txt 2>/dev/null)"
grep -c "^OK " $D695/out_val_height4.txt 2>/dev/null | sed 's/^/  passed comparisons: /'
grep -E "^DIFFER" $D695/out_val_height4.txt 2>/dev/null | head -5
grep -E "not validated|validated:|sha256" $LOG | cut -c1-140
sec "C: es_gpf level 24 at X=$X -> A082449(23) (MIN) and A082449(24) (next level up to 2X+1)"
F=$D695/out_gpf_R24_X$X.txt
if [ -e $F ]; then grep -E "^(nodes|MIN|NONE|level-24 primes|child test|SPURIOUS|n=|primes with g|no prime)" $F | cut -c1-220
  grep -E "^p=" $F | cut -c1-160; else echo "not finished (no $F)"; fi
sec "A: p-1 R=23 at X=$X -> A056637(24) (next level up to 2X+1)"
F=$D/stage24/out_a23_harvest_s-1.txt
if [ -e $F ]; then grep -E "^(nodes|MIN|NONE|class-23|s=|class-24|no class|level)" $F | cut -c1-220
  grep -E "class 23 \(proven|NOT|not class" $F | cut -c1-120; else echo "not finished (no $F)"; fi
sec "B: es_height 24 at X=$X -> m_24 (MIN) and m_25 (next level)"
F=$D695/out_height_m24_m25_X$X.txt
if [ -e $F ]; then grep -E "^(nodes|MIN|NONE|H=24 primes|child test|SPURIOUS|k=|primes with H|no prime|p=)" $F | cut -c1-220
else echo "not finished (no $F)"; fi
sec "D: p+1 R=23 at XPLUS=$XP -> A005113(24) (next level up to 2*XPLUS)"
F=$D/stage24/out_a23_harvest_s1.txt
if [ -e $F ]; then grep -E "^(nodes|MIN|NONE|class-23|s=|class-24|no class|level)" $F | cut -c1-220
  grep -E "class 23 \(proven|NOT|not class" $F | cut -c1-120; else echo "not finished (no $F)"; fi
