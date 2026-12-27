#!/usr/bin/env python3
"""Record live attempt 242's verdict, which the worker could not write: "database is locked".

Project:     juniper-ml
Sub-Project: orchestrator (the first live line edits)
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-26
Status:      ad-hoc, single use
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.16;
             juniper-orchestrator's util/orchestrator/local_attempt.py (run's finally block)

Queue job 213 ran le12's task 2 live on qwen2.5-coder:7b as attempt 242. The model failed it: round 1 failed the
task's check and round 2's SEARCH matched nothing, so the attempt ended malformed. local_attempt.run wrote
result.json and then db.finish_attempt raised sqlite3.OperationalError ("database is locked") inside its finally
block. Nothing after that line ran: the attempt stayed 'running', the task was not escalated, and the sandbox was
not removed. The live record therefore did not count a failure that is the model's.

This finishes that block from result.json, with the deployed code's own functions: the attempt becomes malformed
with its results directory, the task is escalated with a new triage (plan §4.5), and the sandbox is removed. The
attempt's finished_at is result.json's modification time, when the attempt ended, and the stored result carries a
"repair" note saying who wrote it and why.

Usage (the runner's interpreter, which has the deployed code's dependencies):
  env -u ANTHROPIC_API_KEY ~/.local/share/juniper/orchestrator/runner/bin/python \
      util/ad-hoc/2026-12-26_orch_live_le_attempt_242_repair.py [--db PATH] [--dry-run]
"""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

APP = Path.home() / ".local" / "share" / "juniper" / "orchestrator" / "app" / "current"
sys.path.insert(0, str(APP / "util"))
from orchestrator import config, db, sandbox  # noqa: E402
from orchestrator import triage as triage_mod  # noqa: E402

ATTEMPT = 242
MODEL = "qwen2.5-coder:7b"
SOURCE = "util/ad-hoc/2026-12-26_orch_live_le_attempt_242_repair.py (Amp thread T-01a2b40a-209e-74cb-b01a-19a0da811b96)"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--db")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    cfg = config.load()
    conn = db.connect(args.db)
    attempt = conn.execute("SELECT * FROM attempts WHERE id = ?", (ATTEMPT,)).fetchone()
    if attempt is None or (attempt["state"], attempt["kind"], attempt["model"]) != ("running", "live", MODEL):
        print(f"attempt {ATTEMPT} is not a running live attempt by {MODEL}: nothing to repair", file=sys.stderr)
        return 1
    task = conn.execute("SELECT * FROM tasks WHERE id = ?", (attempt["task_id"],)).fetchone()
    out = sandbox.results_root(config.checkout()) / "attempts" / str(ATTEMPT)
    path = out / "result.json"
    result = json.loads(path.read_text(encoding="utf-8"))
    states = [step.get("state") for step in result["rounds"]]
    if result["base_sha"] != attempt["base_sha"] or result["model"] != MODEL or states[-1] != "malformed" or "error" in result:
        print(f"{path} is not attempt {ATTEMPT}'s malformed result: rounds {states}", file=sys.stderr)
        return 1
    ended = datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    tri = db.latest_triage(conn, task["id"])
    if tri["mode"] != "live" or task["state"] != "triaged":
        print(f"task {task['seq']} is {task['state']} with a {tri['mode']} triage: not as the failed write left it", file=sys.stderr)
        return 1
    box = Path(attempt["sandbox"])
    root = sandbox.default_root(sandbox.target_checkout(config.checkout(), "juniper-ml"))
    print(f"attempt {ATTEMPT} (task {task['seq']}): rounds {states} -> malformed, finished {ended}, results {out}")
    print(f"task {task['seq']}: {task['state']} -> escalated to {cfg['tiers']['shadow_route']}")
    print(f"sandbox {box}: {'remove' if box.is_dir() else 'already gone'}")
    if args.dry_run:
        return 0
    result["repair"] = f"recorded on {db.now()} by {SOURCE}: queue job 213's worker raised 'database is locked' writing this verdict"
    db.finish_attempt(conn, ATTEMPT, "malformed", False, result, str(out))
    with conn:
        conn.execute("UPDATE attempts SET finished_at = ? WHERE id = ?", (ended, ATTEMPT))
    db.record_triage(conn, task["id"], triage_mod.escalate(tri, cfg, f"live attempt {ATTEMPT} by {MODEL} was malformed"))
    db.set_task_state(conn, task["id"], "escalated")
    if box.is_dir():
        sandbox.remove(box, root)
    return 0


if __name__ == "__main__":
    sys.exit(main())
