#!/usr/bin/env python3
"""Sheet, verdict ledger and tally for arc unseen2's attempts: the second batch of units the line check has not seen.

Project:     juniper-ml
Sub-Project: orchestrator (phase O8e, unseen units)
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-30
Status:      ad-hoc -- evidence for notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.23
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record
Related:     util/ad-hoc/2026-12-29_orch_o8_unseen_batch1_landing.py (its sheet and tally are reused, pointed at unseen2);
             util/ad-hoc/2026-12-30_orch_o8_unseen_batch2_build.py (the tasks and their references)

unseen2's tasks ran from 578f884d: task 1 live on qwen2.5-coder:7b, then every task in shadow on qwen3:8b and on
qwen2.5-coder:7b (the live attempt de-certified line-edit on qwen2.5-coder:7b, so the worker refused the other live
jobs). Nothing here lands a line or changes a task: the first batch's landing and validate steps are not offered.

  --step sheet     per attempt: its rounds, gate verdicts, the diff's changed lines beside the lead's reference line,
                   and the line check's shadow findings
  --step verdicts  the lead's verdict ledger, as TSV on stdout, for every attempt that passed its gates. Each check
                   compares the SHA-256 of the task's whole line with the reference's, so a gate pass should be the
                   reference exactly. This step does not take the gate's word: it reads the attempt's own diff and
                   writes `approve` only when the diff removes one line, the reference's old line, and adds one line,
                   the reference's new line. Anything else is `rework`, with what differed.
  --step tally     per attempt and per model, with --verdicts naming the ledger

Usage: ~/.local/share/juniper/orchestrator/runner/bin/python \
      util/ad-hoc/2026-12-30_orch_o8_unseen_batch2_results.py --step sheet|verdicts|tally [--verdicts TSV] [--db PATH]
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("unseen_batch1_landing", ROOT / "util" / "ad-hoc" / "2026-12-29_orch_o8_unseen_batch1_landing.py")
batch1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(batch1)

batch1.ARC = "unseen2"
batch1.BASE = "578f884d"
batch1.PLAN = "2026-12-30_unseen-units-batch2.yaml"
batch1.REFS = ROOT / "util" / "ad-hoc" / "2026-12-30_orch_o8_unseen_batch2_references.yaml"


def reference(refs: dict, seq: int) -> tuple[str, str]:
    """(old line, new line) of the lead's reference answer for task `seq`."""
    block = refs[f"{batch1.PLAN}#{seq}"]
    old = block.split("<<<<<<< SEARCH\n")[1].split("\n=======\n")[0]
    new = block.split("=======\n")[1].split("\n>>>>>>> REPLACE")[0]
    return old, new


def verdicts(conn, arc) -> int:
    refs = yaml.safe_load(batch1.REFS.read_text(encoding="utf-8"))
    print("attempt\tmodel\ttask\tshape\tverdict\tnote")
    for a in batch1.attempts(conn, arc):
        if a["state"] != "passed":
            continue
        rounds = json.loads(a["result"] or "{}").get("rounds") or []
        diff = Path(a["results_dir"]) / f"round-{rounds[-1]['round']}" / "attempt.diff"
        changed = [line for line in diff.read_text(encoding="utf-8").splitlines() if line[:1] in "+-" and not line.startswith(("+++", "---"))]
        old, new = reference(refs, a["seq"])
        took = f"in round {rounds[-1]['round']} of {len(rounds)}" if len(rounds) > 1 else "in one round"
        if changed == [f"-{old}", f"+{new}"]:
            verdict, note = "approve", f"the reference, exactly, {took}"
        else:
            verdict, note = "rework", f"the diff is not the reference's one line ({len(changed)} changed line(s)), {took}"
        print(f"{a['id']}\t{a['model']}\t{a['seq']}\tline-edit\t{verdict}\t{note}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--step", choices=("sheet", "verdicts", "tally"), required=True)
    parser.add_argument("--verdicts")
    parser.add_argument("--db")
    args = parser.parse_args()
    conn = batch1.db.connect(args.db)
    arc = batch1.db.get_arc(conn, batch1.ARC)
    if args.step == "sheet":
        return batch1.sheet(conn, arc)
    if args.step == "verdicts":
        return verdicts(conn, arc)
    return batch1.tally(conn, arc, batch1.read_verdicts(args.verdicts))


if __name__ == "__main__":
    sys.exit(main())
