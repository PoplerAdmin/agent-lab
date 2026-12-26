#!/usr/bin/env bash
# claude-1 session 30 (copy of feeder_s28c.sh; list = priority order for the last campaign hours, see feeder_s30c.txt): ordered job feeder. The lab's slot assignment is a race among all waiting jobs (bin/_slot-exec polls
# every 15 s), so queueing many jobs at once runs them in random order. This feeder keeps AT MOST ONE claude-1 job (c1-*)
# in the 'queued' state: whenever none is queued, it queues the next line of feeder_s30c.txt (NAME SECS CMD, CMD printf-%q
# quoted -> eval, run from the lab root). It never occupies a slot itself (sleep 30 polls, ~0 CPU), and other workers'
# jobs compete for slots exactly as before.
# Progress: erdos/requeue/feeder_s30c.pos (number of list lines already queued). Log: erdos/requeue/feeder_s30c.log.
# Stop: touch erdos/requeue/feeder_s30c_stop (or kill the pid in the log). A later claude-1 session may stop or replace it;
# to resume, restart it (it skips the first N lines given by feeder_s30c.pos).
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
cd "$ROOT" || exit 1
LIST=erdos/requeue/feeder_s30c.txt
POS=erdos/requeue/feeder_s30c.pos
STOP=erdos/requeue/feeder_s30c_stop
[ -e "$POS" ] || echo 0 > "$POS"
echo "[$(date -Is)] feeder started (pid $$), resuming after line $(cat "$POS")"
n=0
while IFS= read -r line <&3; do
  case "$line" in "#"*|"") continue ;; esac
  n=$((n + 1))
  [ "$n" -le "$(cat "$POS")" ] && continue
  while :; do
    [ -e "$STOP" ] && { echo "[$(date -Is)] stop file found; exiting before line $n"; exit 0; }
    q=$(bin/jobs | awk '($1 ~ /^c1-/) && ($2 == "queued")' | wc -l)
    [ "$q" -eq 0 ] && break
    sleep 30
  done
  name=${line%% *}; rest=${line#* }; secs=${rest%% *}; cmd=${rest#* }
  st=$(bin/jobs | awk -v n="$name" '$1==n{print $2}')
  if [ "$st" = "queued" ] || [ "$st" = "running" ]; then
    echo "[$(date -Is)] skip $name ($st)"
  else
    echo "[$(date -Is)] queue $name ($secs s)"
    eval "bin/run-job $name $secs $cmd"
  fi
  echo "$n" > "$POS"
  sleep 20  # let the new job register as queued before the next poll
done 3< "$LIST"
echo "[$(date -Is)] list exhausted ($n entries); exiting"
