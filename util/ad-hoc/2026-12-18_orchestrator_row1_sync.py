#!/usr/bin/env python3
"""Sync row 1's revised decomposition and its rulings into an orchestrator database that already holds the arc.

Project:     juniper-ml
Sub-Project: orchestrator
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-18
Status:      ad-hoc, single use (phase O3)
Related:     conf/orchestrator/decompositions/2026-12-14_lmu-followups-ml2763.yaml;
             notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.3

Phase O3 revised the decomposition after the prompt-validator review of the first generated handoff (task 2 owns the
setsid launch change; tasks 2 to 4 are judged by task 5's check; the checks run in the bwrap sandbox). The live arc
`row1` was taken in from the earlier text, and its tasks carry attempts, so this updates each task in place by seq,
re-triages the changed ones, and records the arc's rulings and approvals as decisions. Idempotent.

Usage: python3 util/ad-hoc/2026-12-18_orchestrator_row1_sync.py [--db PATH] [--dry-run]
"""

import argparse
import json
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "util"))
from orchestrator import config, db, triage  # noqa: E402

DECOMPOSITION = REPO / "conf" / "orchestrator" / "decompositions" / "2026-12-14_lmu-followups-ml2763.yaml"
SOURCE = "HANDOFF_2026-12-14_lmu-followups-residue-ml2967-ml2968-harcot36-landed-ml2763-next.md"
RQ = "the primary's tmp/lmu-followups-20261204/s-rustling-frolicking-wren/s-rustling/rulings/2026-12-12_owner_rulings.md"
SQ = "the primary's tmp/lmu-followups-20261204/s-peaceful-meandering-charm/rulings/2026-12-13_owner_rulings.md"
DECISIONS = [
    ("Merge approval for this work arc: juniper-ml#2763 under ruling S-Q1 as one juniper-ml pull request, merged once CI is green.", "granted", SOURCE),
    ("Ruling S-Q1 (ml#2763): launch each service as its own process-group leader and record the group id and the leader's start time at launch; teardown signals only recorded groups (kill -- -PGID), refusing ids of 1 or less and the launcher's own or ancestor groups; no /proc sweep.", "granted", SQ),
    ("Ruling R-Q1: one pull request per issue, smallest first; leave ml#2831, ml#2945 and rec#248 alone.", "granted", RQ),
    ("Cut any release (the model with rec#271, a client MINOR with rec#270, the app with rec#269's README): cutting a release waits for the Overtoad's word.", "waiting", RQ),
]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--db")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    cfg = config.load()
    conn = db.connect(args.db)
    arc = db.get_arc(conn, "row1")
    if arc is None:
        print("no arc row1", file=sys.stderr)
        return 2
    items = yaml.safe_load(DECOMPOSITION.read_text(encoding="utf-8"))["tasks"]
    rows = {r["seq"]: r for r in db.tasks(conn, arc["id"])}
    if sorted(rows) != list(range(1, len(items) + 1)):
        print(f"row1 has tasks {sorted(rows)}, the decomposition {len(items)}", file=sys.stderr)
        return 2
    for seq, item in enumerate(items, 1):
        new = {"title": item["title"].strip(), "description": item.get("description", ""), "files": json.dumps(item.get("files", [])), "category": item.get("category"), "check_cmd": item.get("check"), "judged_by": item.get("judged_by")}
        changed = {k: v for k, v in new.items() if rows[seq][k] != v}
        if not changed:
            continue
        print(f"task {seq}: {', '.join(changed)}")
        if not args.dry_run:
            with conn:
                conn.execute(f"UPDATE tasks SET {', '.join(f'{k} = ?' for k in changed)} WHERE id = ?", [*changed.values(), rows[seq]["id"]])
            row = conn.execute("SELECT * FROM tasks WHERE id = ?", (rows[seq]["id"],)).fetchone()
            db.record_triage(conn, row["id"], triage.triage(db.task_input(row), cfg))
    have = {d["text"] for d in db.decisions(conn, arc["id"])}
    for text, state, source in DECISIONS:
        if text not in have:
            print(f"decision ({state}): {text[:70]}")
            if not args.dry_run:
                db.add_decision(conn, arc["id"], text, state, source)
    return 0


if __name__ == "__main__":
    sys.exit(main())
