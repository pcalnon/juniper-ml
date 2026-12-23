#!/usr/bin/env python3
"""Count the round-1 shadow packs that show the lines the reference answer's SEARCH copies, old pack against new.

Project:     juniper-ml
Sub-Project: orchestrator (phase O5, shadow round 2)
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-23
Status:      ad-hoc -- evidence for notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.7
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record

A local model can copy a SEARCH only from lines its context pack shows. For each round-1 shadow attempt in the live
database (attempts 37 to 82), this reads the pack the worker wrote (the primary checkout's tmp/orchestrator/attempts/<id>/pack.txt), rebuilds
it with this checkout's util/orchestrator/context_pack.py from the attempt's base, the same budget, tier and memory
directory, and reports, for both, whether every non-blank line of the lead's reference SEARCH text
(util/ad-hoc/2026-12-23_orch_o5_shadow_references.yaml) appears in the pack's excerpts.

Usage: python3 util/ad-hoc/2026-12-23_orch_o5_pack_anchor_census.py [--first 37] [--last 82]
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "util"))

import yaml  # noqa: E402

from orchestrator import config, context_pack, db, local_attempt, sandbox  # noqa: E402

REFERENCES = ROOT / "util" / "ad-hoc" / "2026-12-23_orch_o5_shadow_references.yaml"
PLANS = {"row17": "2026-10-03_ci-tools-reevaluation.yaml", "row22": "2026-10-03_logging-arc.yaml"}


def shown(pack_text: str, search: str) -> bool:
    excerpts = pack_text.split(context_pack.EXCERPT_HEADER.strip(), 1)[-1]
    plain = {re.sub(r"^\d+: ", "", line) for line in excerpts.splitlines()}
    return all(line in plain for line in search.splitlines() if line.strip())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--first", type=int, default=37)
    ap.add_argument("--last", type=int, default=82)
    args = ap.parse_args()
    primary = sandbox.primary_checkout(config.checkout())
    conn = db.connect()
    refs = yaml.safe_load(REFERENCES.read_text(encoding="utf-8"))
    memory = local_attempt.memory_dir(primary)
    totals = {"old": 0, "new": 0, "n": 0}
    for row in conn.execute("SELECT a.id, a.base_sha, a.result, a.results_dir, t.id AS tid, t.seq, r.slug FROM attempts a JOIN tasks t ON t.id = a.task_id JOIN arcs r ON r.id = t.arc_id WHERE a.id BETWEEN ? AND ? ORDER BY a.id", (args.first, args.last)):
        key = f"{PLANS.get(row['slug'], '?')}#{row['seq']}"
        if key not in refs:
            continue
        searches = re.findall(r"<<<<<<< SEARCH\n(.*?)=======\n", refs[key], re.S)
        result = json.loads(row["result"])
        old_text = (Path(row["results_dir"]) / "pack.txt").read_text(encoding="utf-8")
        task_row = conn.execute("SELECT * FROM tasks WHERE id = ?", (row["tid"],)).fetchone()
        task = db.task_input(task_row)
        tier = (db.latest_triage(conn, row["tid"]) or {}).get("shadow_tier") or "T1"
        with tempfile.TemporaryDirectory() as tree:
            for rel in task["files"]:
                blob = subprocess.run(["git", "-C", str(primary), "show", f"{row['base_sha']}:{rel}"], capture_output=True)
                if blob.returncode == 0:
                    (Path(tree) / rel).parent.mkdir(parents=True, exist_ok=True)
                    (Path(tree) / rel).write_bytes(blob.stdout)
            new = context_pack.build(task, primary.name, primary.parent, Path(tree), result["pack"]["budget"], tier, result["model"], memory)
        old_ok = all(shown(old_text, s) for s in searches)
        new_ok = all(shown(new["text"], s) for s in searches)
        totals["old"] += old_ok
        totals["new"] += new_ok
        totals["n"] += 1
        print(f"{row['id']}\t{row['slug']}#{row['seq']}\t{result['model']}\told {'shown' if old_ok else 'MISSING'}\tnew {'shown' if new_ok else 'MISSING'}\t{new['tokens']}/{new['budget']} tokens")
    print(f"reference SEARCH lines shown: old packs {totals['old']} of {totals['n']}, new packs {totals['new']} of {totals['n']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
