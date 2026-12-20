"""The serial local worker: lease the queue's next job, run it, record it, one job at a time.

Project:     juniper-ml
Sub-Project: orchestrator
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-20
Status:      permanent utility (phase O4)
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md (§2.2, §7.4, §7.5);
             conf/orchestrator/services.yaml; util/systemd/juniper-orch-worker.service; tests/test_orchestrator.py

Ollama holds one model at a time (§2.2), so local work is one serial queue, and this is its only consumer. It runs
as the systemd user service juniper-orch-worker.service, or by hand with `juniper-orch worker run --drain`.

A job is one of three kinds:

  attempt  one local model on a task in a sandbox (local_attempt.run, shadow mode)
  probe    two or three local models in turn (probe.run)
  verify   a task's mechanical check, run in the worktree of the session that reported the task `done`

`report --state done` used to finish a task on the session's word. A task that has a check, its own or the one of
the task named by judged_by, now stays `verifying` until a verify job runs that check: exit 0 makes it `done`,
anything else `failed`, and the run is an attempt of kind 'verify' that the session's next follow-up quotes. The
check runs as the session would run it, outside a sandbox and as the operator: a dispatched session is trusted to
run code as the operator (cloud_dispatch.py), and the checks that need isolation carry their own bubblewrap.

Before each job the worker reads the GPU: free VRAM plus what Ollama already holds must reach services.yaml's
worker.min_free_vram_mib, as util/local_llm/mcp_server.py checks before a draft. Below it the worker leases only
verify jobs and waits, so a training run holding the GPU pauses local work rather than sharing it. Among local
jobs it prefers the model Ollama has loaded, to spare a reload (§7.4).

While a job runs, a thread renews its lease and the worker's heartbeat every third of worker.lease_seconds. A
worker that loses its lease (the watchdog returned it to the queue) records nothing over the job's next holder.
SIGTERM stops the worker cleanly: the job's own cleanup runs (a local attempt removes its sandbox) and the job
goes back to the queue without counting against its lease limit.
"""

from __future__ import annotations

import json
import os
import signal
import socket
import subprocess
import threading
import time
import urllib.request
from pathlib import Path

from orchestrator import db, handoff, local_attempt, probe, sandbox

LOG_TAIL = 4000


def free_vram_mib() -> int | None:
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=memory.free", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=10).stdout
        return int(out.split()[0])
    except (OSError, ValueError, IndexError, subprocess.TimeoutExpired):
        return None


def ollama_loaded() -> list[dict] | None:
    """Ollama's loaded models ({name, size_vram}), or None when Ollama does not answer."""
    try:
        with urllib.request.urlopen(f"{local_attempt.OLLAMA}/api/ps", timeout=5) as resp:  # nosec B310 -- fixed loopback URL
            return [{"name": m.get("name"), "size_vram": m.get("size_vram") or 0} for m in json.loads(resp.read()).get("models", [])]
    except (OSError, ValueError):
        return None


def gpu_state(min_free_mib: int, free_vram=free_vram_mib, loaded=ollama_loaded) -> dict:
    """Whether a local job may start: free VRAM plus what Ollama holds reaches the floor. Unknown VRAM (no
    nvidia-smi) does not block: Ollama then decides where the model runs."""
    models = loaded() or []
    free = free_vram()
    held = sum(m["size_vram"] for m in models) // (1024 * 1024)
    available = None if free is None else free + held
    return {"ok": available is None or available >= min_free_mib, "free_mib": free, "available_mib": available, "loaded": models[0]["name"] if models else None}


def check_for(conn, task) -> tuple[int, str, int | None] | None:
    """(seq, command, timeout) of the check that judges `task`: its own, else its judged_by task's; None if neither."""
    if task["check_cmd"]:
        return task["seq"], task["check_cmd"], json.loads(task["gates"]).get("timeout_seconds")
    if task["judged_by"]:
        judge = conn.execute("SELECT * FROM tasks WHERE arc_id = ? AND seq = ?", (task["arc_id"], task["judged_by"])).fetchone()
        if judge is not None and judge["check_cmd"]:
            return judge["seq"], judge["check_cmd"], json.loads(judge["gates"]).get("timeout_seconds")
    return None


def run_check(cwd: Path, command: str, timeout: float) -> tuple[int, str]:
    """Run a task's check from a worktree's root as its handoff tells the session to; kill its whole process group
    on timeout. ANTHROPIC_API_KEY stays out of it as out of a launch (gates.yaml cloud.keep_anthropic_api_key)."""
    env = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}
    env["PWD"] = str(cwd)
    proc = subprocess.Popen(["sh", "-c", command], cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True)
    try:
        out, _ = proc.communicate(timeout=timeout)
        return proc.returncode, out
    except subprocess.TimeoutExpired:
        os.killpg(proc.pid, signal.SIGKILL)  # the check's own new session, started above
        out, _ = proc.communicate()
        return 124, (out or "") + f"\ntimed out after {timeout}s"
    except BaseException:
        os.killpg(proc.pid, signal.SIGKILL)
        proc.wait()
        raise


def verify(conn, cfg: dict, job) -> tuple[str, dict]:
    """Run the check of a task a session reported done; set the task done or failed by its exit."""
    task = conn.execute("SELECT * FROM tasks WHERE id = ?", (job["task_id"],)).fetchone()
    session = db.get_session(conn, job["session_id"])
    found = check_for(conn, task)
    if found is None:
        return "failed", {"error": f"task {task['seq']} has no check to run"}
    seq, command, timeout = found
    cwd = Path(session["cwd"])
    if not cwd.is_dir():
        return "failed", {"error": f"the session's worktree {cwd} is gone"}
    head = sandbox._git(cwd, "rev-parse", "HEAD")
    dirty = sandbox._git(cwd, "status", "--porcelain") != ""
    attempt_id = db.start_attempt(conn, task["id"], "verify", f"check of task {seq}", head, str(cwd), session_id=session["id"])
    try:
        code, out = run_check(cwd, command.replace('"$PWD', f'"{cwd}'), timeout or cfg["services"]["worker"]["verify_timeout_seconds"])
    except BaseException as exc:  # a stopped worker leaves no attempt 'running' for the watchdog to call stuck
        db.finish_attempt(conn, attempt_id, "error", False, {"error": f"interrupted: {type(exc).__name__}"}, None)
        raise
    passed = code == 0
    log = Path(session["results_dir"]) / f"verify-{job['id']}.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text(f"$ {command}\n(in {cwd} at {head}{', uncommitted changes' if dirty else ''})\nexit {code}\n{out}", encoding="utf-8")
    tail = out if len(out) <= LOG_TAIL else "...\n" + out[-LOG_TAIL:]
    note = f"the worker ran task {seq}'s check in {cwd} at {head[:8]}{' with uncommitted changes' if dirty else ''}: exit {code}" + ("" if passed else f"; the log's end: {tail[-600:]}")
    result = {"note": note, "exit": code, "check_seq": seq, "head_sha": head, "dirty": dirty, "log": str(log)}
    db.finish_attempt(conn, attempt_id, "passed" if passed else "failed", passed, result, str(log.parent))
    with conn:
        conn.execute("UPDATE tasks SET state = ? WHERE id = ? AND state = 'verifying'", ("done" if passed else "failed", task["id"]))
    return "done", {"attempt_id": attempt_id, "passed": passed, "exit": code}


def run_job(conn, cfg: dict, job, **attempt_kw) -> tuple[str, dict]:
    """Run one leased job; return (queue state, result). A job that ran is 'done' whatever its attempt's verdict."""
    if job["kind"] == "verify":
        return verify(conn, cfg, job)
    task = conn.execute("SELECT * FROM tasks WHERE id = ?", (job["task_id"],)).fetchone()
    repo = Path(job["repo"])
    kw = {"repo": repo, "juniper": repo.parent, "base": job["base_sha"], "memory_dir": local_attempt.memory_dir(repo), **attempt_kw}
    try:
        if job["kind"] == "attempt":
            r = local_attempt.run(conn, cfg, task, job["model"], **kw)
            return "done", {k: r.get(k) for k in ("attempt_id", "state", "passed", "results_dir")}
        models = json.loads(job["model"]) if job["model"] else cfg["gates"]["probe"]["models"]
        r = probe.run(conn, cfg, task, models, **kw)
        return "done", {k: r.get(k) for k in ("probe_id", "difficulty", "reason", "skipped")}
    except (local_attempt.AttemptError, probe.ProbeError) as exc:
        return "failed", {"error": str(exc)}


class _Keeper(threading.Thread):
    """Renew the job's lease and the worker's heartbeat on a connection of its own until stopped."""

    def __init__(self, path: str, name: str, job_id: int, seconds: int, detail: str):
        super().__init__(daemon=True)
        self.path, self.name, self.job_id, self.seconds, self.detail = path, name, job_id, seconds, detail
        self.stopped = threading.Event()
        self.lost = False

    def run(self) -> None:
        conn = db.connect(self.path)
        try:
            while not self.stopped.wait(self.seconds / 3):
                db.heartbeat(conn, self.name, os.getpid(), "working", self.detail)
                if not db.renew(conn, self.job_id, self.name, self.seconds):
                    self.lost = True
                    return
        finally:
            conn.close()


def default_name() -> str:
    """The host: there is one serial worker per host, and its heartbeat row keeps its name across restarts."""
    return socket.gethostname()


def serve(conn, cfg: dict, name: str | None = None, drain: bool = False, gpu=None, run=run_job, sleep=time.sleep, log=print) -> int:
    """Work the queue until stopped, or with `drain` until nothing it may lease is left; return the jobs run."""
    spec = cfg["services"]["worker"]
    name = name or default_name()
    gpu = gpu or (lambda: gpu_state(spec["min_free_vram_mib"]))
    path = handoff.db_path(conn)
    done = 0
    while True:
        state = gpu()
        db.heartbeat(conn, name, os.getpid(), "idle" if state["ok"] else "waiting-gpu", None if state["ok"] else f"{state['available_mib']} MiB available, {spec['min_free_vram_mib']} needed")
        job = db.lease(conn, name, spec["lease_seconds"], local_ok=state["ok"], prefer_model=state["loaded"])
        if job is None:
            if drain:
                return done
            sleep(spec["poll_seconds"])
            continue
        detail = f"job {job['id']} ({job['kind']}, task {job['task_id']})"
        db.heartbeat(conn, name, os.getpid(), "working", detail)
        log(f"worker {name}: leased {detail}")
        keeper = _Keeper(path, name, job["id"], spec["lease_seconds"], detail)
        keeper.start()
        try:
            outcome, result = run(conn, cfg, job)
        except (SystemExit, KeyboardInterrupt):
            keeper.stopped.set()
            db.release_job(conn, job["id"], name)
            log(f"worker {name}: stopped; job {job['id']} back in the queue")
            raise
        except Exception as exc:  # one bad job must not stop the queue: record it and go on
            outcome, result = "failed", {"error": f"{type(exc).__name__}: {exc}"}
        finally:
            keeper.stopped.set()
            keeper.join()
        recorded = not keeper.lost and db.finish_job(conn, job["id"], name, outcome, result)
        log(f"worker {name}: job {job['id']} {outcome}" + ("" if recorded else " (lease lost: not recorded)") + f" {json.dumps(result)}")
        done += 1
