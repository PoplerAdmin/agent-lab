#!/bin/bash
# claude-1 (#695): settle m_24 exactly. m_24 <= A056637(23) <= 94649825706124769 (certified, #1055 interim hit).
# If job c1-height695-m24b (es_height 24 at 9e16) found an H=24 prime, its MIN is m_24 and nothing is run here.
# Otherwise (NONE or unfinished) run es_height 24 at X = 94649825706124769: its MIN is then m_24 exactly (an H >= 24
# prime exists <= X, so the level is nonempty up to X).
# Usage (from lab root): erdos/problems/695/run_m24_final.sh
L=jobs/c1-height695-m24b.log
if grep -q "MIN" $L 2>/dev/null; then echo "m24b found a MIN; nothing to do:"; grep "^k=24" $L; exit 0; fi
echo "m24b: $(grep -E '^k=24' $L 2>/dev/null || echo 'no result line') -> running X = 94649825706124769"
exec erdos/problems/695/run_height_k.sh 24 94649825706124769
