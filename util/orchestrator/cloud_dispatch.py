"""Launch a cloud session on an arc or a task, or send a follow-up to one, through scripts/wake_the_claude.bash.

Project:     juniper-ml
Sub-Project: orchestrator
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-18
Status:      permanent utility (phases O3 and O4)
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md (§5.1, §5.3, §7.1);
             util/orchestrator/handoff.py; scripts/wake_the_claude.bash; tests/test_orchestrator.py

dispatch() gives one session one worktree: `Juniper/worktrees/<repo>--feature--orch-<arc>-<task>--<stamp>--<sha8>`
on branch `feature/orch-<arc>-<task>`, from the base commit. It renders a full handoff, refuses it unless
handoff.check() passes, and launches

    wake_the_claude.bash --id <uuid> --model <m> --effort <e> --headless --file <handoff> [--skip-permissions]

in that worktree. The launcher runs Claude Code under nohup and returns; its log and session-id file go to the
session's results directory (the primary checkout's tmp/orchestrator/sessions/<uuid>/), through WTC_LOGS_DIR and
WTC_SESSIONS_DIR. follow_up() sends `--resume <uuid>` from the same worktree, so the message reaches the same
session (Claude Code keeps the id unless --fork-session is passed), and only when handoff.choose_kind() says the
session holds the arc and its Claude Code process has exited. --skip-permissions applies to the invocation that passes
it: a follow-up does not inherit it from the dispatch.

The launched session inherits the operator's environment, less ANTHROPIC_API_KEY unless gates.yaml's
cloud.keep_anthropic_api_key is true, and works in a linked worktree on purpose: unlike a local sandbox (sandbox.py,
the plan's §6.3), a cloud session is a trusted Claude Code session that pushes and opens pull requests with the
operator's credentials, as any session the operator starts does. The launcher's exit only says that it started
claude under nohup, so cloud.launch_settle_seconds after a dispatch the session must still be running, or the
launch is recorded failed with what it wrote to the launcher's log (phase O4; the plan's §9.3). A session of kind
'external' records work done outside the orchestrator and gets no follow-up.

A task routed to a local tier is refused (`juniper-orch attempt` runs those), and so is a launch over gates.yaml's
cloud caps: running sessions, and T4 sessions per UTC day. A dry run records the session and its handoff and prints
the command, without a worktree or a launch.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

from orchestrator import db, handoff, sandbox

REPO = Path(__file__).resolve().parents[2]
LAUNCHER = REPO / "scripts" / "wake_the_claude.bash"


class DispatchError(Exception):
    pass


def launcher_cmd(launcher: Path, model: str, effort: str | None, prompt: Path, new_id: str | None = None, resume: str | None = None, skip_permissions: bool = False) -> list[str]:
    cmd = ["bash", str(launcher), *(["--resume", resume] if resume else ["--id", new_id]), "--model", model]
    if effort:
        cmd += ["--effort", effort]
    cmd += ["--headless", "--file", str(prompt)]
    return cmd + (["--skip-permissions"] if skip_permissions else [])


ID_FLAGS = ("--session-id", "--resume", "--id")  # claude's, and wake_the_claude.bash's while it launches


def is_running(claude_id: str) -> bool:
    """Whether a process runs this Claude Code session: its argv holds the id right after a session flag (Linux
    /proc). Matching the id anywhere in a command line also matched a shell that named the session's log path,
    which refused a follow-up to a session that had exited (measured 2026-12-20)."""
    for proc in Path("/proc").glob("[0-9]*"):
        try:
            argv = (proc / "cmdline").read_bytes().split(b"\0")
        except OSError:
            continue
        args = [a.decode(errors="replace") for a in argv]
        if any(flag in ID_FLAGS and value == claude_id for flag, value in zip(args, args[1:])):
            return True
    return False


def run_launcher(cmd: list[str], cwd: Path, env: dict) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, timeout=120)


def launch_env(env: dict | None, out: Path, keep_api_key: bool) -> dict:
    """The launcher's environment: the operator's, without ANTHROPIC_API_KEY unless gates.yaml's
    cloud.keep_anthropic_api_key says so. Claude Code prefers that key to the claude.ai login, and on 2026-12-19
    an exported key with no credit killed the first real launch at once (the plan's §9.3)."""
    child = {k: v for k, v in os.environ.items() if keep_api_key or k != "ANTHROPIC_API_KEY"}
    return {**child, **(env or {}), "WTC_LOGS_DIR": str(out), "WTC_SESSIONS_DIR": str(out), "WTC_DEBUG": "1"}


def _launch(conn, session, kind: str, text: str, name: str, cmd_args: dict, skip_permissions: bool, env: dict | None, dry_run: bool, runner, launcher: Path, keep_api_key: bool = False, settle: float = 0, alive=None, sleep=time.sleep) -> dict:
    """Write the prompt, run the launcher, and record the message. The launcher returns once claude is started
    under nohup, so its exit says nothing about claude: `settle` seconds later a session whose process is gone
    is failed, with what the launch added to the launcher's log."""
    out = Path(session["results_dir"])
    out.mkdir(parents=True, exist_ok=True)
    path = out / name
    path.write_text(text, encoding="utf-8")
    cmd = launcher_cmd(launcher, session["model"], session["effort"], path, skip_permissions=skip_permissions, **cmd_args)
    sha = hashlib.sha256(text.encode()).hexdigest()
    if dry_run:
        db.add_message(conn, session["id"], kind, str(path), sha, cmd, "dry-run", None)
        return {"session_id": session["id"], "state": "dry-run", "handoff": str(path), "command": cmd}
    log = out / "wake_the_claude.nohup.log"
    offset = log.stat().st_size if log.exists() else 0
    result = runner(cmd, Path(session["cwd"]), launch_env(env, out, keep_api_key))
    output = (result.stdout or "") + (result.stderr or "")
    state = "sent" if result.returncode == 0 else "failed"
    if state == "sent" and alive is not None:
        sleep(settle)
        if not alive(session["claude_session_id"]):
            tail = log.read_bytes()[offset:].decode(errors="replace")[-2000:] if log.exists() else ""
            state = "failed"
            output += f"\nclaude is not running {settle} s after the launch; its log ({log}) says:\n{tail.strip() or '(nothing)'}"
    db.add_message(conn, session["id"], kind, str(path), sha, cmd, state, output)
    return {"session_id": session["id"], "state": state, "handoff": str(path), "command": cmd, "output": output, "log": str(log)}


def _route(conn, cfg: dict, arc, task) -> tuple[str, str, str | None]:
    """(tier, model, effort) for a task's route, or the arc's lead when task is None; refuse a local route."""
    if task is None:
        tri = json.loads(arc["triage"]) if arc["triage"] else None
        if not tri:
            raise DispatchError(f"arc {arc['slug']} has no triage")
        tier, effort = tri["lead_tier"], tri["lead_effort"]
    else:
        tri = db.latest_triage(conn, task["id"])
        if not tri:
            raise DispatchError(f"task {task['seq']} has not been triaged")
        tier, effort = tri["route_tier"], tri["effort"]
    spec = cfg["tiers"]["tiers"][tier]
    if spec["executor"] != "cloud":
        raise DispatchError(f"task {task['seq']} routes to local tier {tier}: run it with `juniper-orch attempt`")
    return tier, spec["model"], effort


def _check_caps(conn, cfg: dict, tier: str, running) -> None:
    caps = cfg["gates"]["cloud"]
    live = [s for s in db.sessions(conn) if s["state"] == "active" and running(s["claude_session_id"])]
    if len(live) >= caps["max_running_sessions"]:
        raise DispatchError(f"{len(live)} cloud session(s) running, at gates.yaml's cloud.max_running_sessions of {caps['max_running_sessions']}")
    if tier == "T4":
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        used = sum(1 for s in db.sessions(conn) if s["tier"] == "T4" and s["state"] != "dry-run" and s["created_at"].startswith(today))
        if used >= caps["max_t4_sessions_per_day"]:
            raise DispatchError(f"{used} T4 session(s) today, at gates.yaml's cloud.max_t4_sessions_per_day of {caps['max_t4_sessions_per_day']}")


def dispatch(conn, cfg: dict, arc, task, repo: Path, juniper: Path, base: str = "origin/main", effort: str | None = None, skip_permissions: bool = False, dry_run: bool = False, worktrees: Path | None = None, results: Path | None = None, env: dict | None = None, runner=run_launcher, running=is_running, launcher: Path = LAUNCHER, alive=is_running, sleep=time.sleep) -> dict:
    """Start a new session with a full handoff; return what was sent."""
    if arc["state"] != "open":
        raise DispatchError(f"arc {arc['slug']} is {arc['state']}")
    if task is not None and task["state"] in ("done", "verifying"):
        raise DispatchError(f"task {task['seq']} is {task['state']}")
    tier, model, route_effort = _route(conn, cfg, arc, task)
    effort = effort or route_effort
    if effort not in cfg["tiers"]["tiers"][tier]["efforts"]:
        raise DispatchError(f"effort {effort!r} is not one of tier {tier}'s {cfg['tiers']['tiers'][tier]['efforts']}")
    if not dry_run:
        _check_caps(conn, cfg, tier, running)
    repo = Path(repo).resolve()
    primary = sandbox.primary_checkout(repo)
    try:
        base_sha = sandbox._git(repo, "rev-parse", "--verify", f"{base}^{{commit}}")
    except sandbox.SandboxError as exc:
        raise DispatchError(str(exc)) from exc
    part = f"t{task['seq']}" if task is not None else "lead"
    branch = f"feature/orch-{arc['slug']}-{part}"
    stamp = datetime.now().strftime("%Y%m%d-%H%M")
    cwd = Path(worktrees or primary.parent / "worktrees") / f"{primary.name}--{branch.replace('/', '--')}--{stamp}--{base_sha[:8]}"
    claude_id = str(uuid.uuid4())
    out = Path(results or primary / "tmp" / "orchestrator") / "sessions" / claude_id
    sid = db.add_session(conn, arc_id=arc["id"], task_id=task["id"] if task is not None else None, tier=tier, model=model, effort=effort, claude_session_id=claude_id, repo=str(repo), cwd=str(cwd), branch=branch, base_sha=base_sha, skip_permissions=int(skip_permissions), state="dry-run", results_dir=str(out))
    session = db.get_session(conn, sid)
    text = handoff.render_full(conn, arc, task, dict(session), repo, handoff.cli_for(repo, session), Path(juniper))
    findings = handoff.check(text, repo, base_sha, str(cwd))
    name = f"HANDOFF_{datetime.now(timezone.utc).strftime('%Y-%m-%d')}_orch-{arc['slug']}-{part}.md"
    if findings:
        out.mkdir(parents=True, exist_ok=True)
        (out / name).write_text(text, encoding="utf-8")
        db.set_session_state(conn, sid, "failed")
        raise DispatchError(f"the handoff fails the rubric's mechanical checks ({out / name}): " + "; ".join(f"{f['id']} {f['problem']}" for f in findings))
    if not dry_run:
        if subprocess.run(["git", "-C", str(repo), "show-ref", "--verify", "--quiet", f"refs/heads/{branch}"]).returncode == 0:
            db.set_session_state(conn, sid, "failed")
            raise DispatchError(f"branch {branch} exists: a session already worked this; send it a follow-up or remove the branch")
        try:
            sandbox._git(repo, "worktree", "add", "-q", "-b", branch, str(cwd), base_sha)
        except sandbox.SandboxError as exc:
            db.set_session_state(conn, sid, "failed")
            raise DispatchError(str(exc)) from exc
    caps = cfg["gates"]["cloud"]
    sent = _launch(conn, session, "full", text, name, {"new_id": claude_id}, skip_permissions, env, dry_run, runner, launcher, caps["keep_anthropic_api_key"], caps["launch_settle_seconds"], alive, sleep)
    if not dry_run:
        db.set_session_state(conn, sid, "active" if sent["state"] == "sent" else "failed")
    return {**sent, "claude_session_id": claude_id, "tier": tier, "model": model, "effort": effort, "cwd": str(cwd), "branch": branch, "base_sha": base_sha}


def follow_up(conn, session, task, note: str | None = None, skip_permissions: bool = False, dry_run: bool = False, env: dict | None = None, runner=run_launcher, running=is_running, launcher: Path = LAUNCHER, keep_api_key: bool = False, settle: float = 0, alive=is_running, sleep=time.sleep) -> dict:
    """Send a follow-up to a session that holds its arc; refuse when it needs a full handoff or is still running."""
    if session["kind"] == "external":
        raise DispatchError(f"session {session['id']} is external: the orchestrator cannot message it")
    if handoff.choose_kind(conn, session) != "follow-up":
        raise DispatchError(f"session {session['id']} ({session['state']}) holds no full handoff: start a new session with `juniper-orch dispatch`")
    if running(session["claude_session_id"]):
        raise DispatchError(f"session {session['id']} is still running; send the follow-up when it finishes")
    if task is not None and task["arc_id"] != session["arc_id"]:
        raise DispatchError(f"task {task['seq']} belongs to another arc")
    arc = conn.execute("SELECT * FROM arcs WHERE id = ?", (session["arc_id"],)).fetchone()
    text = handoff.render_followup(conn, arc, task, session, note, handoff.cli_for(Path(session["repo"]), session))
    n = len(db.messages(conn, session["id"]))
    return _launch(conn, session, "follow-up", text, f"followup-{n}.md", {"resume": session["claude_session_id"]}, skip_permissions, env, dry_run, runner, launcher, keep_api_key, settle, alive, sleep)
