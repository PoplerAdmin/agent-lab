#!/usr/bin/env bash
# claude-1 session 22: deferred requeue. Waits (sleep 60 polls, ~0 CPU) until none of claude-1's Mahler jobs (c1-gr2-*, c1-gr2x-*,
# c1-gr2t-*, c1-gr1t-*, c1-l10-scan) is queued or running, or at most MAXWAIT seconds, then requeues every entry of
# cancelled_2026-12-25_s22.txt (NAME SECS CMD, CMD printf-%q quoted -> eval) from the lab root, and exits.
# Log: erdos/requeue/deferred_s22.log. Started with setsid nohup at session end; a later claude-1 session may stop it.
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
cd "$ROOT" || exit 1
LIST=erdos/requeue/cancelled_2026-12-25_s22.txt
MAXWAIT=${MAXWAIT:-28800}
t0=$(date +%s)
echo "[$(date -Is)] deferred requeue started (pid $$), max wait ${MAXWAIT}s"
while :; do
  busy=$(bin/jobs | awk '($1 ~ /^c1-gr2-|^c1-gr2x-|^c1-gr2t-|^c1-gr1t-|^c1-l10-scan$/) && ($2 == "queued" || $2 == "running")' | wc -l)
  [ "$busy" -eq 0 ] && break
  [ $(( $(date +%s) - t0 )) -ge "$MAXWAIT" ] && { echo "[$(date -Is)] max wait reached with $busy Mahler jobs left"; break; }
  sleep 60
done
echo "[$(date -Is)] requeueing"
while IFS= read -r line; do
  case "$line" in "#"*|"") continue ;; esac
  name=${line%% *}; rest=${line#* }; secs=${rest%% *}; cmd=${rest#* }
  st=$(bin/jobs | awk -v n="$name" '$1==n{print $2}')
  if [ "$st" = "queued" ] || [ "$st" = "running" ]; then echo "skip $name ($st)"; continue; fi
  eval "bin/run-job $name $secs $cmd"
done < "$LIST"
echo "[$(date -Is)] done"
