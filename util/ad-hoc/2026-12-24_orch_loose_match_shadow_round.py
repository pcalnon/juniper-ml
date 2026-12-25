#!/usr/bin/env python3
"""Shadow round 3: round 2's line and wrapped edits again, on the deployed loose SEARCH match (juniper-ml#3104).

Project:     juniper-ml
Sub-Project: orchestrator (the looser SEARCH match after phase O6)
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-24
Status:      ad-hoc -- evidence for notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.10
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record

Round 2 (plan §9.7) ran arc o5r2's line-edit tasks 11 to 22 once each and its wrapped-edit tasks 23 to 27 twice each,
per model, from round 1's base a3a34f0b6. `queue` queues exactly that again through the deployed CLI, with
ANTHROPIC_API_KEY unset, so the only input that changed is the deployed code. Tasks 1 to 3 are not touched: they are
dict-entry, which is certified, and are row 22's tasks 1 to 3's evidence copies (the O6 handoff).

`tally` prints one row per (model, shape) for the attempts after FIRST (the last attempt id before the round), with the
lead's verdicts when given (a TSV: attempt, model, task, shape, verdict, note), how many applied by a loose rule, and
which rule; `--list` adds one line per attempt.

Usage: python3 util/ad-hoc/2026-12-24_orch_loose_match_shadow_round.py queue|tally [--after N] [--verdicts TSV] [--list]
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "util"))

from orchestrator import db  # noqa: E402

BASE = "a3a34f0b6972c5ef1bf18689c478b614c84f1ba6"
MODELS = ("qwen2.5-coder:7b", "qwen3:8b")
LINE_EDIT = list(range(11, 23))
WRAPPED_EDIT = [23, 24, 25, 26, 27] * 2
FIRST = 175  # the last attempt before this round
APP = Path.home() / ".local/share/juniper/orchestrator"


def queue() -> int:
    env = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}
    cli = [str(APP / "runner/bin/python"), str(APP / "app/current/util/orchestrator/cli.py")]
    for model in MODELS:
        for seq in LINE_EDIT + WRAPPED_EDIT:
            subprocess.run(cli + ["queue", "add", "o5r2", str(seq), "--kind", "attempt", "--model", model, "--base", BASE], env=env, check=True)
    return 0


def tally(after: int, verdicts_path: str | None, listing: bool) -> int:
    verdicts = {}
    if verdicts_path:
        for line in Path(verdicts_path).read_text(encoding="utf-8").splitlines()[1:]:
            cols = line.split("\t")
            verdicts[int(cols[0])] = cols[4]
    rows = db.connect().execute(
        "SELECT a.id, a.model, a.state, a.kind, a.result, t.seq, t.category FROM attempts a JOIN tasks t ON t.id = a.task_id JOIN arcs r ON r.id = t.arc_id WHERE r.slug = 'o5r2' AND a.id > ? AND t.category IN ('line-edit', 'wrapped-edit') ORDER BY a.id",
        (after,),
    ).fetchall()
    tallies: dict = defaultdict(Counter)
    for row in rows:
        result = json.loads(row["result"] or "{}")
        last = (result.get("rounds") or [{}])[-1]
        loose = [m for m in last.get("loose_match") or [] if m != "exact"]
        t = tallies[(row["model"], row["category"])]
        t["attempts"] += 1
        t[row["state"]] += 1
        t["approve"] += verdicts.get(row["id"]) == "approve"
        t["loose"] += bool(loose) and row["state"] == "passed"
        t.update(f"rule {m}" for m in loose if row["state"] == "passed")
        t["model ds"] += round(10 * (result.get("model_seconds") or 0))
        if listing:
            print(f"{row['id']}\t{row['model']}\t{row['seq']}\t{row['category']}\t{row['state']}\trounds={len(result.get('rounds') or [])}\tloose={','.join(loose) or '-'}\tverdict={verdicts.get(row['id'], '-')}")
    print("model\tshape\tattempts\tpassed every gate\tlead approves\tmalformed\tfailed a gate\tpassed by a loose rule (fragment, wrapped)\tmodel s per attempt")
    for (model, shape), t in sorted(tallies.items()):
        print(f"{model}\t{shape}\t{t['attempts']}\t{t['passed']}\t{t['approve'] if verdicts else '-'}\t{t['malformed']}\t{t['failed']}\t{t['loose']} ({t['rule fragment']}, {t['rule wrapped']})\t{t['model ds'] / 10 / t['attempts']:.0f}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=("queue", "tally"))
    ap.add_argument("--after", type=int, default=FIRST)
    ap.add_argument("--verdicts")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()
    return queue() if args.step == "queue" else tally(args.after, args.verdicts, args.list)


if __name__ == "__main__":
    sys.exit(main())
