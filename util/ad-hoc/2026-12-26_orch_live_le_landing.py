#!/usr/bin/env python3
"""Give the five landed live line edits of arc le12 the check their combined landing passes.

Project:     juniper-ml
Sub-Project: orchestrator (the first live line edits)
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-26
Status:      ad-hoc, single use
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.16;
             conf/orchestrator/decompositions/2026-12-25_line-edit-tightened.yaml

le12's tasks 1, 4, 7, 8 and 12 ran live on qwen2.5-coder:7b from fbb17c84 and the lead approved each diff. Each
task's check ends with a test that `git diff -U0 HEAD` of its file is one hunk replacing its one line, which holds
for an attempt judged in its sandbox and never for a landed commit, where HEAD already has the change (plan §9.12).
The five land together, two on one file and three on another, so the landing check keeps each task's own content
tests and replaces the last test with one against the attempts' base: the file's hunks since fbb17c84 include this
task's line and no line but the batch's.

  --step landing    write the landing checks to the database and record the change as a decision. Run it only
                    after the attempts: the context pack shows the model its check.
  --step validate   run each landing check in --cwd (a checkout with the five edits applied) and print its exit.
                    With --db PATH it reads the checks from that database; without --db it builds them from the
                    live database's current checks and writes nothing.
  --step tally      print one line per live attempt of the batch (241 to 247) with the lead's verdict from
                    --verdicts TSV (first column the attempt, fifth approve or -), then the totals. Reads only.

Usage (the runner's interpreter, which has the deployed code's dependencies):
  env -u ANTHROPIC_API_KEY ~/.local/share/juniper/orchestrator/runner/bin/python \
      util/ad-hoc/2026-12-26_orch_live_le_landing.py --step landing|validate|tally [--cwd DIR] [--verdicts TSV] [--db PATH] [--dry-run]
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

APP = Path.home() / ".local" / "share" / "juniper" / "orchestrator" / "app" / "current"
sys.path.insert(0, str(APP / "util"))
from orchestrator import db  # noqa: E402

BASE = "fbb17c84"
BANNER = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-09/HANDOFF_2026-09-11_ci-tools-0-9-0-shipped-and-every-no-owner-item-is-closed.md"
ROADMAP = "notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md"
# task -> (file, the one line it replaces)
LANDED = {1: (BANNER, 352), 4: (BANNER, 391), 7: (ROADMAP, 943), 8: (ROADMAP, 34), 12: (ROADMAP, 147)}
ATTEMPT_TEST = ' && git diff --no-ext-diff --no-color -U0 HEAD -- "$F" > "$TMPDIR/one-line.diff"'
SOURCE = "util/ad-hoc/2026-12-26_orch_live_le_landing.py"


def landing_check(seq: int, check: str) -> str:
    """The task's own content tests, then the batch test against the attempts' base."""
    if ATTEMPT_TEST not in check:
        raise SystemExit(f"task {seq}: its check does not end with the attempt's one-line test")
    path, line = LANDED[seq]
    batch = "|".join(f"{n} \\+{n}" for p, n in sorted(LANDED.values()) if p == path)
    return (
        check.split(ATTEMPT_TEST)[0]
        + f' && git diff --no-ext-diff --no-color -U0 {BASE} -- "$F" > "$TMPDIR/landing.diff"'
        + f" && grep -q '^@@ -{line} +{line} @@' \"$TMPDIR/landing.diff\""
        + f" && ! grep '^@@' \"$TMPDIR/landing.diff\" | grep -qvE '^@@ -({batch}) @@'"
    )


def tally(conn, arc, verdicts_path: str | None) -> int:
    verdicts = {}
    if verdicts_path:
        for line in Path(verdicts_path).read_text(encoding="utf-8").splitlines()[1:]:
            cols = line.split("\t")
            verdicts[int(cols[0])] = cols[4]
    rows = conn.execute("SELECT a.id, a.model, a.state, a.result, t.seq FROM attempts a JOIN tasks t ON t.id = a.task_id WHERE t.arc_id = ? AND a.kind = 'live' ORDER BY a.id", (arc["id"],)).fetchall()
    seconds = 0.0
    for row in rows:
        result = json.loads(row["result"])
        seconds += result["model_seconds"]
        print(f"{row['id']}\t{row['model']}\tle12#{row['seq']}\tline-edit\t{row['state']}\trounds={len(result['rounds'])}\tverdict={verdicts.get(row['id'], '-')}\tmodel_s={result['model_seconds']}")
    states = [row["state"] for row in rows]
    print("model\tshape\tlive attempts\tpassed every gate\tlead approves without rework\tmalformed\tfailed a gate\tmodel s per attempt")
    print(f"{rows[0]['model']}\tline-edit\t{len(rows)}\t{states.count('passed')}\t{sum(v == 'approve' for v in verdicts.values())}\t{states.count('malformed')}\t{states.count('failed')}\t{seconds / len(rows):.0f}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--step", choices=("landing", "validate", "tally"), required=True)
    parser.add_argument("--cwd")
    parser.add_argument("--verdicts")
    parser.add_argument("--db")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    conn = db.connect(args.db)
    arc = db.get_arc(conn, "le12")
    if args.step == "tally":
        return tally(conn, arc, args.verdicts)
    rows = {r["seq"]: r for r in db.tasks(conn, arc["id"]) if r["seq"] in LANDED}
    failed = 0
    for seq, row in sorted(rows.items()):
        check = row["check_cmd"] if ATTEMPT_TEST not in row["check_cmd"] else landing_check(seq, row["check_cmd"])
        if args.step == "validate":
            cwd = Path(args.cwd).resolve()
            tmp = cwd / "tmp"
            tmp.mkdir(exist_ok=True)
            done = subprocess.run(["sh", "-c", check], cwd=cwd, env={**os.environ, "PWD": str(cwd), "TMPDIR": str(tmp)}, capture_output=True, text=True)
            print(f"#{seq}: exit {done.returncode}")
            failed += done.returncode != 0
            continue
        print(f"#{seq}: check -> {check}")
        if not args.dry_run:
            with conn:
                conn.execute("UPDATE tasks SET check_cmd = ? WHERE id = ?", (check, row["id"]))
    if args.step == "landing" and not args.dry_run:
        text = f"le12's tasks 1, 4, 7, 8 and 12 judged by a landing check after their live attempts: each task's content tests, then that its file's hunks since {BASE} include its line and no line outside the batch."
        db.add_decision(conn, arc["id"], text, "granted", SOURCE)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
