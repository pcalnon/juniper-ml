#!/usr/bin/env python3
"""Give arc unseen1's task 14 its tightened check in the orchestrator database, before its rerun.

Project:     juniper-ml
Sub-Project: orchestrator (phase O8e, unseen units)
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-30
Status:      ad-hoc, single use
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.21, §9.22;
             conf/orchestrator/decompositions/2026-12-29_unseen-units-batch1.yaml;
             util/ad-hoc/2026-12-29_orch_o8_unseen_batch1_build.py, which writes and validates the check

Live attempt 889 and shadow attempt 910 kept a stale "open" that task 14 said to drop, and the task's check passed
both (plan §9.21). The Overtoad, 2026-12-30: "Tighten task 14's check and rerun it on both models before anything
else". The build script now writes a check that also requires "open docs PR juniper-ml#768" gone, and validates that
the recorded bad line fails it. This copies that check from the decomposition to the task's row, which `arc
decompose` filled once, and records the change as a decision. It refuses unless the row holds the check that ran.

Usage (the runner's interpreter, which has the deployed code's dependencies):
  env -u ANTHROPIC_API_KEY ~/.local/share/juniper/orchestrator/runner/bin/python \
      util/ad-hoc/2026-12-30_orch_o8_unseen_task14_recheck.py [--db PATH] [--dry-run]
"""

import argparse
import sys
from pathlib import Path

import yaml

APP = Path.home() / ".local" / "share" / "juniper" / "orchestrator" / "app" / "current"
sys.path.insert(0, str(APP / "util"))
from orchestrator import db  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
PLAN = ROOT / "conf" / "orchestrator" / "decompositions" / "2026-12-29_unseen-units-batch1.yaml"
SEQ = 14
ADDED = " && ! grep -qF -- 'open docs PR juniper-ml#768' \"$F\""
SOURCE = "util/ad-hoc/2026-12-30_orch_o8_unseen_task14_recheck.py"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--db")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    new = yaml.safe_load(PLAN.read_text(encoding="utf-8"))["tasks"][SEQ - 1]["check"]
    if new.count(ADDED) != 1:
        raise SystemExit(f"{PLAN.name}: task {SEQ}'s check does not hold the added test once")
    conn = db.connect(args.db)
    arc = db.get_arc(conn, "unseen1")
    row = next(r for r in db.tasks(conn, arc["id"]) if r["seq"] == SEQ)
    if row["check_cmd"] == new:
        print(f"task {SEQ}: the tightened check is already in place")
        return 0
    if row["check_cmd"] != new.replace(ADDED, ""):
        raise SystemExit(f"task {SEQ}: its check is neither the one that ran nor the tightened one; nothing changed")
    print(f"task {SEQ} [{row['state']}]: check -> {new}")
    if not args.dry_run:
        with conn:
            conn.execute("UPDATE tasks SET check_cmd = ? WHERE id = ?", (new, row["id"]))
        text = f"unseen1's task {SEQ} gets a tightened check before its rerun (the Overtoad, 2026-12-30): it also requires 'open docs PR juniper-ml#768' gone, which live attempt 889 and shadow attempt 910 kept while passing the first check."
        db.add_decision(conn, arc["id"], text, "granted", SOURCE, row["id"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
