#!/usr/bin/env python3
"""Draw O8a's label-check sample: about 20 units, unlabeled and shuffled, for a fresh cloud reviewer to judge blind.

Project:     juniper-ml
Sub-Project: orchestrator (O8a, the adversarial checker replayed)
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-27
Status:      ad-hoc, data preparation
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §12.7 (ruling 2)

The plan's §12.7 compares the checker with the lead's recorded verdicts and has "a fresh cloud reviewer" judge a
sample of about 20 units to test those labels. This draws 10 sound and 10 defective units from the units file
(2026-12-27_orch_o8a_checker_units.py's output) with a fixed seed, shuffles them, names them A to T, and writes:

- the sample: each unit's task (title and description) and diff, with no label, attempt id or reason;
- the key: letter, attempt, round, label, source, reason.

Usage: python3 util/ad-hoc/2026-12-27_orch_o8a_review_sample.py --units FILE --sample OUT.md --key OUT.tsv [--seed N]
"""

import argparse
import csv
import json
import pathlib
import random
import sqlite3
import string
import sys

STATE_DB = pathlib.Path.home() / ".local/state/juniper/orchestrator/state.db"
HEADER = ("diff --git ", "index ")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--units", required=True)
    parser.add_argument("--sample", required=True)
    parser.add_argument("--key", required=True)
    parser.add_argument("--seed", type=int, default=20261227)
    args = parser.parse_args()
    with open(args.units, encoding="utf-8", newline="") as handle:
        units = list(csv.DictReader(handle, delimiter="\t"))
    rng = random.Random(args.seed)
    picked = rng.sample([u for u in units if u["label"] == "sound"], 10) + rng.sample([u for u in units if u["label"] == "defective"], 10)
    rng.shuffle(picked)
    conn = sqlite3.connect(f"file:{STATE_DB}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    out = ["# Twenty changes to review", ""]
    with open(args.key, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["letter", "attempt", "round", "label", "source", "reason"])
        for letter, u in zip(string.ascii_uppercase, picked):
            row = conn.execute("SELECT a.results_dir, t.title, t.description FROM attempts a JOIN tasks t ON t.id = a.task_id WHERE a.id = ?", (int(u["attempt"]),)).fetchone()
            diff = (pathlib.Path(row["results_dir"]) / f"round-{u['round']}" / "attempt.diff").read_text(encoding="utf-8", errors="replace")
            diff = "".join(line for line in diff.splitlines(keepends=True) if not line.startswith(HEADER))
            out += [f"## Change {letter}", "", f"**Task**: {row['title']}", "", row["description"].strip(), "", "```diff", diff.rstrip("\n"), "```", ""]
            writer.writerow([letter, u["attempt"], u["round"], u["label"], u["source"], u["reason"]])
    pathlib.Path(args.sample).write_text("\n".join(out), encoding="utf-8")
    print(json.dumps({"sample": args.sample, "units": len(picked)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
