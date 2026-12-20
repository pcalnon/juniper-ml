"""The orchestrator's watchdog: one pass over the worker, the queue, Ollama, sandboxes and disk; record and export it.

Project:     juniper-ml
Sub-Project: orchestrator
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-20
Status:      permanent utility (phase O4)
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md (§7.5);
             conf/orchestrator/services.yaml; util/systemd/juniper-orch-watchdog.{service,timer}; tests/test_orchestrator.py

juniper-orch-watchdog.timer runs `juniper-orch watchdog` every 5 minutes. Each pass:

  leases     returns every expired lease to the queue, or fails its job after worker.max_leases (warn; alert)
  worker     the newest worker heartbeat is younger than watchdog.heartbeat_stale_seconds (alert)
  ollama     Ollama answers /api/version (alert while local jobs wait, else warn)
  gpu        a local job has waited past watchdog.gpu_wait_alert_minutes while the worker waits on the GPU (warn)
  attempts   no local attempt is still running past watchdog.attempt_budget_minutes (alert)
  verifying  every task left `verifying` has a verify job queued or leased (alert)
  sandboxes  no sandbox under Juniper/worktrees/ is older than watchdog.sandbox_max_age_hours (alert)
  disk       the state directory's and the worktrees' file systems keep watchdog.min_free_disk_gib free (alert)

A pass is a row of watchdog_runs (findings and metrics), which `status` shows, and a Prometheus textfile written
with prometheus_client's write_to_textfile (juniper-observability has no textfile helper), so a node exporter's
textfile collector can graph it. It exits 1 when any finding is an alert, which leaves the oneshot unit failed in
`systemctl --user --failed` as a second signal. It repairs nothing but expired leases: an orphaned sandbox or a
stuck attempt is reported for the operator, because a sandbox kept with --keep is deliberate.
"""

from __future__ import annotations

import json
import shutil
import time
import urllib.request
from pathlib import Path

from orchestrator import db, local_attempt, sandbox, worker

DEFAULT_TEXTFILE = db.DEFAULT_PATH.parent / "metrics" / "juniper_orch.prom"
LOCAL_KINDS = ("attempt", "probe")


def ollama_up() -> bool:
    try:
        with urllib.request.urlopen(f"{local_attempt.OLLAMA}/api/version", timeout=5):  # nosec B310 -- fixed loopback URL
            return True
    except OSError:
        return False


def sandboxes(root: Path) -> list[tuple[Path, float]]:
    """Every sandbox under `root` with its age in hours, by its directory's modification time."""
    if not root.is_dir():
        return []
    now = time.time()
    return sorted((p, (now - p.stat().st_mtime) / 3600) for p in root.glob(f"{sandbox.PREFIX}*") if p.is_dir())


def local_tokens(conn) -> int:
    """Tokens Ollama served to local attempts: prompt plus generation, from each attempt's recorded counts."""
    total = 0
    for (result,) in conn.execute("SELECT result FROM attempts WHERE kind IN ('shadow', 'probe') AND result IS NOT NULL"):
        counts = (json.loads(result) or {}).get("ollama") or {}
        total += (counts.get("prompt_eval_count") or 0) + (counts.get("eval_count") or 0)
    return total


def inspect(conn, cfg: dict, worktrees: Path, state_dir: Path, up=None, gpu=None, disk=shutil.disk_usage) -> tuple[list[dict], dict]:
    """One pass: (findings, metrics). Each finding is {check, severity, detail}; metrics map a name to labelled values."""
    spec, wspec = cfg["services"]["watchdog"], cfg["services"]["worker"]
    findings: list[dict] = []

    def find(check: str, severity: str, detail: str) -> None:
        findings.append({"check": check, "severity": severity, "detail": detail})

    for e in db.expire_leases(conn, wspec["max_leases"]):
        find("leases", "alert" if e["state"] == "failed" else "warn", f"job {e['job']}: the lease {e['worker']} held expired; " + ("failed after worker.max_leases" if e["state"] == "failed" else "back in the queue"))

    beats = db.workers(conn)
    newest = max(beats, key=lambda w: w["heartbeat_at"]) if beats else None
    beat_age = db.age_seconds(newest["heartbeat_at"]) if newest else None
    if newest is None:
        find("worker", "alert", "no worker has ever run")
    elif beat_age > spec["heartbeat_stale_seconds"]:
        find("worker", "alert", f"worker {newest['name']} (pid {newest['pid']}) last beat {int(beat_age)} s ago, {newest['state']}")

    queued = db.queue_rows(conn, "queued")
    local_waiting = [j for j in queued if j["kind"] in LOCAL_KINDS]
    is_up = (up or ollama_up)()
    if not is_up:
        find("ollama", "alert" if local_waiting else "warn", f"Ollama does not answer at {local_attempt.OLLAMA}" + (f"; {len(local_waiting)} local job(s) wait" if local_waiting else ""))

    state = (gpu or (lambda: worker.gpu_state(wspec["min_free_vram_mib"])))()
    if local_waiting and newest is not None and newest["state"] == "waiting-gpu":
        oldest = db.age_seconds(local_waiting[0]["created_at"]) / 60
        if oldest > spec["gpu_wait_alert_minutes"]:
            find("gpu", "warn", f"{len(local_waiting)} local job(s) waiting on the GPU, the oldest {int(oldest)} min ({newest['detail']})")

    for a in conn.execute("SELECT id, task_id, model, created_at FROM attempts WHERE state = 'running' AND kind IN ('shadow', 'probe', 'verify')").fetchall():
        minutes = db.age_seconds(a["created_at"]) / 60
        if minutes > spec["attempt_budget_minutes"]:
            find("attempts", "alert", f"attempt {a['id']} ({a['model']}, task id {a['task_id']}) running for {int(minutes)} min")

    pending = {j["task_id"] for j in db.queue_rows(conn) if j["kind"] == "verify" and j["state"] in ("queued", "leased")}
    for t in conn.execute("SELECT t.id, t.seq, a.slug FROM tasks t JOIN arcs a ON a.id = t.arc_id WHERE t.state = 'verifying'").fetchall():
        if t["id"] not in pending:
            find("verifying", "alert", f"arc {t['slug']} task {t['seq']} is verifying with no verify job queued or leased")

    boxes = sandboxes(worktrees)
    for path, hours in boxes:
        if hours > spec["sandbox_max_age_hours"]:
            find("sandboxes", "alert", f"{path.name} is {int(hours)} h old: an orphaned sandbox")

    free_disk = {}
    for path in (state_dir, worktrees):
        if path.exists():
            free_disk[str(path)] = disk(path).free
            if free_disk[str(path)] < spec["min_free_disk_gib"] * 1024**3:
                find("disk", "alert", f"{path}: {free_disk[str(path)] / 1024**3:.1f} GiB free, under {spec['min_free_disk_gib']} GiB")

    def counts(sql: str) -> list[tuple[dict, float]]:
        rows = conn.execute(sql).fetchall()
        return [({k: row[k] for k in row.keys() if k != "n"}, row["n"]) for row in rows]

    metrics = {
        "queue_jobs": counts("SELECT kind, state, COUNT(*) AS n FROM queue GROUP BY kind, state"),
        "tasks": counts("SELECT state, COUNT(*) AS n FROM tasks GROUP BY state"),
        "attempts": counts("SELECT kind, state, COUNT(*) AS n FROM attempts GROUP BY kind, state"),
        "sessions": counts("SELECT kind, state, COUNT(*) AS n FROM sessions WHERE state != 'dry-run' GROUP BY kind, state"),
        "local_tokens": [({}, local_tokens(conn))],
        "worker_heartbeat_age_seconds": [({}, beat_age)] if beat_age is not None else [],
        "ollama_up": [({}, int(is_up))],
        "free_vram_mib": [({}, state["free_mib"])] if state["free_mib"] is not None else [],
        "sandboxes": [({"stale": "false"}, sum(1 for _, h in boxes if h <= spec["sandbox_max_age_hours"])), ({"stale": "true"}, sum(1 for _, h in boxes if h > spec["sandbox_max_age_hours"]))],
        "free_disk_bytes": [({"path": p}, v) for p, v in free_disk.items()],
        "watchdog_findings": [({"severity": s}, sum(1 for f in findings if f["severity"] == s)) for s in ("warn", "alert")],
        "watchdog_last_run_timestamp_seconds": [({}, time.time())],
    }
    return findings, metrics


HELP = {
    "queue_jobs": "Work-queue jobs by kind and state.",
    "tasks": "Orchestrator tasks by state.",
    "attempts": "Attempts by kind (shadow, probe, cloud, verify) and state.",
    "sessions": "Cloud and external sessions by state (dry runs excluded).",
    "local_tokens": "Prompt plus generated tokens Ollama served to local attempts.",
    "worker_heartbeat_age_seconds": "Seconds since the newest worker heartbeat.",
    "ollama_up": "1 when Ollama answered /api/version.",
    "free_vram_mib": "Free GPU memory reported by nvidia-smi, in MiB.",
    "sandboxes": "Sandboxes under Juniper/worktrees/, stale when older than sandbox_max_age_hours.",
    "free_disk_bytes": "Free bytes on the file system of each watched path.",
    "watchdog_findings": "Findings of the last watchdog pass by severity.",
    "watchdog_last_run_timestamp_seconds": "Unix time of the last watchdog pass.",
}


def write_textfile(metrics: dict, path: Path) -> None:
    """Write the metrics as a Prometheus textfile, atomically (write_to_textfile renames a temporary file)."""
    from prometheus_client import CollectorRegistry, Gauge, write_to_textfile

    registry = CollectorRegistry()
    for name, samples in metrics.items():
        labels = sorted({k for lab, _ in samples for k in lab})
        gauge = Gauge(f"juniper_orch_{name}", HELP[name], labels, registry=registry)
        for lab, value in samples:
            (gauge.labels(**{k: str(lab.get(k, "")) for k in labels}) if labels else gauge).set(value)
    path.parent.mkdir(parents=True, exist_ok=True)
    write_to_textfile(str(path), registry)


def run(conn, cfg: dict, worktrees: Path, state_dir: Path, textfile: Path | None = DEFAULT_TEXTFILE, **probes) -> dict:
    """A pass, recorded in the database and, unless textfile is None, exported; return it with its run id."""
    findings, metrics = inspect(conn, cfg, worktrees, state_dir, **probes)
    if textfile is not None:
        try:
            write_textfile(metrics, Path(textfile))
        except ImportError:
            findings.append({"check": "metrics", "severity": "warn", "detail": "prometheus_client is not installed: no textfile written"})
        except OSError as exc:
            findings.append({"check": "metrics", "severity": "warn", "detail": f"cannot write {textfile}: {exc}"})
    run_id = db.add_watchdog_run(conn, findings, metrics)
    return {"run_id": run_id, "findings": findings, "metrics": metrics, "alerts": sum(1 for f in findings if f["severity"] == "alert")}
