#!/usr/bin/env python3
"""Agent Lab supervisor: keep headless Claude Code / Hermes(OpenAI) workers busy inside
subscription limits during the campaign window.

Policy (per provider):
  * nothing launches before START; everything stops at END
  * weekly usage >= WEEKLY_STOP -> terminate running sessions, launch nothing more
  * weekly usage >= WEEKLY_SOFT -> let running sessions finish, launch nothing new
  * session-window usage >= SESSION_CAP -> no launches until that window's reset_at
  * worker count scales with pace: behind the linear path from the weekly usage at START to
    WEEKLY_STOP at END -> add a worker (up to MAX_WORKERS); well ahead -> drop one (min 1)
  * launches need MemAvailable >= MIN_MEM_GB and no Gradle running
Usage comes from the zero-inference Hermes usage probe (no tokens spent, no credential reads).
Run with --once to print a decision without launching, --pilot <provider> to run one short
session now (ignores the window).
"""
from __future__ import annotations

import argparse, datetime as dt, glob, json, os, signal, subprocess, sys, time
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SUP = LAB / "supervisor"
STATE = SUP / "state"; LOGS = SUP / "logs"
CFG = json.loads((SUP / "config.json").read_text())

START = dt.datetime.fromisoformat(CFG["start"]); END = dt.datetime.fromisoformat(CFG["end"])
WEEKLY_STOP = CFG["weekly_stop"]; WEEKLY_SOFT = CFG["weekly_soft"]; SESSION_CAP = CFG["session_cap"]
MIN_MEM_GB = CFG["min_mem_gb"]; PROBE_EVERY = CFG["probe_every_s"]
HOME = Path("/root")
GUARD_PATH = f"{LAB}/bin/guard:" + os.environ.get("PATH", "/usr/local/bin:/usr/bin:/bin")


def now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def log(msg: str) -> None:
    line = f"[{now().isoformat(timespec='seconds')}] {msg}"
    print(line, flush=True)
    with open(LOGS / "supervisor.log", "a") as f:
        f.write(line + "\n")


def mem_available_gb() -> float:
    for line in open("/proc/meminfo"):
        if line.startswith("MemAvailable:"):
            return int(line.split()[1]) / 1048576
    return 0.0


def gradle_running() -> bool:
    r = subprocess.run(["pgrep", "-f", "GradleDaemon|gradle-launcher|GradleWrapperMain"], capture_output=True)
    return r.returncode == 0


# ───────────────────────── usage probe ─────────────────────────
_probe_cache: dict = {"t": 0.0, "data": None}


def probe_usage(force: bool = False) -> dict:
    """Return {provider_key: {"weekly": float|None, "session": float|None, "session_reset": dt|None,
    "weekly_reset": dt|None}}; cached for PROBE_EVERY seconds."""
    if not force and _probe_cache["data"] is not None and time.time() - _probe_cache["t"] < PROBE_EVERY:
        return _probe_cache["data"]
    py = sorted(glob.glob("/root/.hermes/tools/python-*/bin/python3"))
    py = py[-1] if py else sys.executable
    ids = [p["probe_id"] for p in CFG["providers"].values()]
    out: dict = {}
    try:
        r = subprocess.run([py, CFG["usage_probe"], *ids], capture_output=True, text=True, timeout=180)
        data = json.loads(r.stdout)
    except Exception as exc:  # keep last good data on failure
        log(f"usage probe failed: {type(exc).__name__}: {exc}")
        return _probe_cache["data"] or {}
    by_id = {p["id"]: p for p in data.get("providers", [])}
    for key, p in CFG["providers"].items():
        e = by_id.get(p["probe_id"], {})
        rec = {"weekly": None, "session": None, "session_reset": None, "weekly_reset": None, "ok": bool(e.get("ok"))}
        for w in e.get("windows", []):
            lab = (w.get("label") or "").lower()
            ra = dt.datetime.fromisoformat(w["reset_at"]) if w.get("reset_at") else None
            if "week" in lab:
                rec["weekly"], rec["weekly_reset"] = w.get("used_percent"), ra
            elif "session" in lab:
                rec["session"], rec["session_reset"] = w.get("used_percent"), ra
        out[key] = rec
    _probe_cache.update(t=time.time(), data=out)
    return out


# ───────────────────────── workers ─────────────────────────
class Worker:
    def __init__(self, provider: str, idx: int):
        self.provider, self.idx = provider, idx
        self.id = f"{CFG['providers'][provider]['prefix']}-{idx}"
        self.proc: subprocess.Popen | None = None
        self.started = 0.0
        self.logfile: Path | None = None
        self.backoff_until = 0.0
        self.fail_streak = 0

    @property
    def running(self) -> bool:
        return self.proc is not None and self.proc.poll() is None

    def build_prompt(self, usage: dict, budget_min: int, pilot: bool) -> str:
        p = CFG["providers"][self.provider]
        u = usage.get(self.provider, {})
        tmpl = (SUP / "session_prompt.md").read_text()
        return tmpl.format(
            worker_id=self.id, worker_kind=p["kind_label"], now=now().strftime("%Y-%m-%d %H:%M UTC"),
            end=END.strftime("%Y-%m-%d %H:%M UTC"), budget_min=budget_min,
            weekly=u.get("weekly"), lead=p["lead_project"],
            pilot_note=("PILOT SESSION: keep it short (about 15 minutes). Do the full start-of-session "
                        "routine, triage a few problems, write your journal and board entries, and commit. "
                        "Do NOT queue long jobs; jobs under 10 minutes are fine.") if pilot else "",
        )

    def command(self, prompt_file: Path, budget_s: int, pilot: bool) -> list[str]:
        p = CFG["providers"][self.provider]
        if p["kind"] == "claude":
            return ["timeout", "--kill-after=60", str(budget_s + 600), p["bin"], "-p", prompt_file.read_text(),
                    "--model", p["model"], "--effort", p["effort"], "--output-format", "json",
                    "--permission-mode", "acceptEdits",
                    "--allowedTools", "Bash Read Edit Write Glob Grep WebSearch WebFetch TodoWrite",
                    "--max-turns", str(40 if pilot else p["max_turns"])]
        return ["timeout", "--kill-after=60", str(budget_s + 600), p["bin"], "chat", "-Q",
                "--provider", p["hermes_provider"], "-m", p["model"], "--reasoning", p["effort"],
                "-t", "web,terminal,file,code_execution,todo", "--max-turns", str(40 if pilot else p["max_turns"]),
                "--run-budget", str(budget_s), "--yolo", "--source", "tool",
                "--in", str(LAB), "--query-file", str(prompt_file)]

    def launch(self, usage: dict, pilot: bool = False) -> None:
        budget_s = 1200 if pilot else CFG["session_seconds"]
        remaining = int((END - now()).total_seconds()) - 300
        if not pilot:
            budget_s = max(600, min(budget_s, remaining))
        ts = now().strftime("%Y%m%dT%H%M%S")
        prompt_file = STATE / f"prompt-{self.id}.md"
        prompt_file.write_text(self.build_prompt(usage, budget_s // 60, pilot))
        self.logfile = LOGS / f"{self.id}-{ts}{'-pilot' if pilot else ''}.log"
        env = dict(os.environ, PATH=GUARD_PATH, HOME=str(HOME), LAB_WORKER_ID=self.id,
                   TMPDIR="/root/.hermes/cache/scratch/agent-lab", PYTHONDONTWRITEBYTECODE="1")
        os.makedirs(env["TMPDIR"], exist_ok=True)
        cmd = self.command(prompt_file, budget_s, pilot)
        self.proc = subprocess.Popen(cmd, cwd=LAB, env=env, stdin=subprocess.DEVNULL,
                                     stdout=open(self.logfile, "w"), stderr=subprocess.STDOUT,
                                     start_new_session=True)
        self.started = time.time()
        log(f"launch {self.id} pid={self.proc.pid} budget={budget_s}s log={self.logfile.name}")

    def reap(self) -> dict | None:
        if self.proc is None or self.proc.poll() is None:
            return None
        rc, dur = self.proc.returncode, time.time() - self.started
        tail = ""
        try:
            tail = self.logfile.read_text(errors="replace")[-4000:]
        except Exception:
            pass
        rec = {"worker": self.id, "rc": rc, "duration_s": round(dur), "log": self.logfile.name,
               "ended": now().isoformat(timespec="seconds")}
        if self.provider == "claude":
            try:
                j = json.loads(self.logfile.read_text())
                rec.update(subtype=j.get("subtype"), turns=j.get("num_turns"), cost_usd=j.get("total_cost_usd"))
            except Exception:
                pass
        end = tail[-800:].lower()
        limit_hit = any(s in end for s in ("usage limit has been reached", "rate-limited", "http 429",
                                           "usage limit reached", "hit your limit", "rate_limit_error"))
        rec["limit_hint"] = limit_hit
        if dur < 300 and (rc != 0 or limit_hit):
            self.fail_streak += 1
            delay = min(1800, 120 * 2 ** (self.fail_streak - 1))
            if limit_hit:  # wait for the provider's session window to reset
                u = (_probe_cache.get("data") or {}).get(self.provider) or {}
                sr = u.get("session_reset")
                if sr is not None:
                    delay = max(delay, int((sr - now()).total_seconds()) + 120)
                _probe_cache["t"] = 0.0
                delay = min(delay, 6 * 3600)
            self.backoff_until = time.time() + delay
            rec["backoff_s"] = delay
        else:
            self.fail_streak = 0
        with open(STATE / "sessions.jsonl", "a") as f:
            f.write(json.dumps(rec) + "\n")
        log(f"ended {self.id} rc={rc} dur={round(dur)}s {('backoff ' + str(rec.get('backoff_s')) + 's') if rec.get('backoff_s') else ''}")
        self.proc = None
        return rec

    def terminate(self, why: str) -> None:
        if not self.running:
            return
        log(f"terminating {self.id}: {why}")
        try:
            os.killpg(self.proc.pid, signal.SIGTERM)
            self.proc.wait(60)
        except Exception:
            try:
                os.killpg(self.proc.pid, signal.SIGKILL)
            except Exception:
                pass
        self.reap()


# ───────────────────────── control loop ─────────────────────────
def pace_target(provider: str, w0: float) -> float:
    frac = (now() - START).total_seconds() / (END - START).total_seconds()
    frac = min(1.0, max(0.0, frac))
    return w0 + (WEEKLY_STOP - w0) * frac


def write_status(workers, usage, desired, notes) -> None:
    st = {"time": now().isoformat(timespec="seconds"), "start": START.isoformat(), "end": END.isoformat(),
          "mem_available_gb": round(mem_available_gb(), 2), "desired": desired, "notes": notes,
          "usage": {k: {kk: (vv.isoformat() if isinstance(vv, dt.datetime) else vv) for kk, vv in v.items()}
                    for k, v in usage.items()},
          "workers": [{"id": w.id, "running": w.running, "pid": w.proc.pid if w.running else None,
                       "since": round(time.time() - w.started) if w.running else None,
                       "log": w.logfile.name if w.logfile else None} for w in workers]}
    tmp = STATE / "status.json.tmp"; tmp.write_text(json.dumps(st, indent=2)); tmp.replace(STATE / "status.json")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--pilot", choices=list(CFG["providers"]))
    args = ap.parse_args()
    STATE.mkdir(parents=True, exist_ok=True); LOGS.mkdir(parents=True, exist_ok=True)

    if args.pilot:
        w = Worker(args.pilot, 1)
        w.launch(probe_usage(force=True), pilot=True)
        w.proc.wait()
        print(json.dumps(w.reap()))
        return 0

    workers = {p: [Worker(p, i + 1) for i in range(CFG["providers"][p]["max_workers"])] for p in CFG["providers"]}
    desired = {p: CFG["providers"][p]["initial_workers"] for p in CFG["providers"]}
    w0: dict = {}
    last_scale = {p: 0.0 for p in CFG["providers"]}
    stopping = {"flag": False}

    def _sig(*_):
        stopping["flag"] = True
    signal.signal(signal.SIGTERM, _sig); signal.signal(signal.SIGINT, _sig)
    log(f"supervisor up; window {START} .. {END}; once={args.once}")

    while not stopping["flag"]:
        t = now()
        for ws in workers.values():
            for w in ws:
                if w.reap() and w.provider:  # a session ended: refresh usage soon
                    _probe_cache["t"] = 0.0
        notes = {}
        if t < START:
            notes["all"] = f"waiting for start ({int((START - t).total_seconds())}s)"
            write_status([w for ws in workers.values() for w in ws], probe_usage() if args.once else {}, desired, notes)
            if args.once:
                print(json.dumps(notes)); return 0
            time.sleep(min(300, max(5, (START - t).total_seconds())))
            continue
        usage = probe_usage()
        if t >= END:
            for ws in workers.values():
                for w in ws:
                    w.terminate("campaign window ended")
            log("campaign window over; supervisor exiting")
            write_status([w for ws in workers.values() for w in ws], usage, desired, {"all": "ended"})
            return 0
        for p, ws in workers.items():
            u = usage.get(p) or {}
            weekly, sess = u.get("weekly"), u.get("session")
            if weekly is None:
                notes[p] = "usage unknown; holding (no new launches)"
                continue
            w0.setdefault(p, weekly)
            if weekly >= WEEKLY_STOP:
                for w in ws:
                    w.terminate(f"weekly usage {weekly}% >= {WEEKLY_STOP}%")
                notes[p] = f"weekly cap reached ({weekly}%)"
                continue
            if weekly >= WEEKLY_SOFT:
                notes[p] = f"weekly {weekly}% >= soft {WEEKLY_SOFT}%: no new launches"
                continue
            sr = u.get("session_reset")
            if sess is not None and sess >= SESSION_CAP and (sr is None or sr > t):
                notes[p] = f"session window {sess}% full until {sr}"
                continue
            target = pace_target(p, w0[p])
            pc = CFG["providers"][p]
            if time.time() - last_scale[p] > CFG["scale_every_s"]:
                if weekly < target - CFG["pace_slack"] and desired[p] < pc["max_workers"]:
                    desired[p] += 1; last_scale[p] = time.time(); log(f"{p}: behind pace ({weekly}% < {target:.1f}%), desired -> {desired[p]}")
                elif weekly > target + 2 * CFG["pace_slack"] and desired[p] > 1:
                    desired[p] -= 1; last_scale[p] = time.time(); log(f"{p}: ahead of pace ({weekly}% > {target:.1f}%), desired -> {desired[p]}")
            notes[p] = f"weekly {weekly}% target {target:.1f}% session {sess}% desired {desired[p]}"
            if args.once:
                continue
            for w in ws[: desired[p]]:
                if w.running or time.time() < w.backoff_until:
                    continue
                if (END - t).total_seconds() < 900:
                    break
                if mem_available_gb() < MIN_MEM_GB or gradle_running():
                    notes[p] += "; launch held (memory/gradle)"
                    break
                w.launch(usage)
                time.sleep(20)  # stagger launches
        allw = [w for ws in workers.values() for w in ws]
        write_status(allw, usage, desired, notes)
        if args.once:
            print(json.dumps(notes, default=str)); return 0
        time.sleep(CFG["loop_s"])

    for ws in workers.values():
        for w in ws:
            w.terminate("supervisor stopping")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
