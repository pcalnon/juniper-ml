#!/usr/bin/env python3
"""Tally phase O5's second shadow round per (model, edit shape), with the lead's verdicts when they are recorded.

Project:     juniper-ml
Sub-Project: orchestrator (phase O5, shadow round 2)
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-23
Status:      ad-hoc -- evidence for notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.7
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record

Reads every attempt on the live database's arc o5r2 and, when given, the lead's verdict ledger (a TSV whose first
column is the attempt id and whose fifth is approve, rework or -), and prints one row per (model, category): attempts,
passed every gate, lead-approved, malformed, failed a gate, rounds that were malformed, and model seconds.

Usage: python3 util/ad-hoc/2026-12-23_orch_o5_round2_tally.py [--verdicts reports/orchestrator-o5-shadow-round2-2026-12-23/lead-verdicts.tsv] [--list]
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "util"))

from orchestrator import db  # noqa: E402

ORDER = ["dict-entry", "call-insert", "line-edit", "wrapped-edit"]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--arc", default="o5r2")
    ap.add_argument("--verdicts")
    ap.add_argument("--list", action="store_true", help="also print one line per attempt")
    args = ap.parse_args()
    verdicts = {}
    if args.verdicts:
        for line in Path(args.verdicts).read_text(encoding="utf-8").splitlines()[1:]:
            cols = line.split("\t")
            verdicts[int(cols[0])] = cols[4]
    conn = db.connect()
    rows = conn.execute(
        "SELECT a.id, a.model, a.state, a.result, t.seq, t.category FROM attempts a JOIN tasks t ON t.id = a.task_id JOIN arcs r ON r.id = t.arc_id WHERE r.slug = ? ORDER BY a.id",
        (args.arc,),
    ).fetchall()
    tally: dict = defaultdict(lambda: defaultdict(float))
    for row in rows:
        result = json.loads(row["result"] or "{}")
        rounds = result.get("rounds", [])
        t = tally[(row["model"], row["category"])]
        t["attempts"] += 1
        t[row["state"]] += 1
        t["approve"] += verdicts.get(row["id"]) == "approve"
        t["malformed rounds"] += sum(r.get("state") == "malformed" for r in rounds)
        t["model s"] += result.get("model_seconds") or 0
        if args.list:
            last = rounds[-1] if rounds else {}
            print(f"{row['id']}\to5r2#{row['seq']}\t{row['category']}\t{row['model']}\t{row['state']}\trounds {len(rounds)}\t{verdicts.get(row['id'], '')}\t{(last.get('malformed') or last.get('note') or '')[:100]}")
    print("| Model | Shape | Attempts | Passed every gate | Lead approves | Malformed | Failed a gate | Malformed rounds | Model s per attempt |")
    print("|---|---|---|---|---|---|---|---|---|")
    for (model, category), t in sorted(tally.items(), key=lambda kv: (kv[0][0], ORDER.index(kv[0][1]) if kv[0][1] in ORDER else 9)):
        n = int(t["attempts"])
        approve = int(t["approve"]) if verdicts else "-"
        print(f"| {model} | {category} | {n} | {int(t['passed'])} | {approve} | {int(t['malformed'])} | {int(t['failed'])} | {int(t['malformed rounds'])} | {t['model s'] / n:.0f} |")
    states = defaultdict(int)
    for row in rows:
        states[row["state"]] += 1
    print(f"{len(rows)} attempts: " + ", ".join(f"{k} {v}" for k, v in sorted(states.items())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
