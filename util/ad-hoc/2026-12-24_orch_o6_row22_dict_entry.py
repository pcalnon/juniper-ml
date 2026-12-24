#!/usr/bin/env python3
"""Put row 22's tasks 1 to 3 on O6's live route, and later give them the check their combined landing passes.

Project:     juniper-ml
Sub-Project: orchestrator
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-24
Status:      ad-hoc, single use (phase O6)
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.8;
             conf/orchestrator/decompositions/2026-10-03_logging-arc.yaml; conf/orchestrator/tiers.yaml

Row 22's tasks 1 to 3 each add one EXCLUDED_FILES entry to util/ad-hoc/2026-09-22_p04_log_marker_census.py: the
dict-entry shape the Overtoad certified for qwen2.5-coder:7b on 2026-12-23. Round 2's dict-entry tasks o5r2 #1 to #3
were cut from them with the same description, check and gates, so the live attempts run under the evidence's own
conditions.

  --step live      set the three tasks' category to dict-entry, re-triage them (they route T1 live to
                   qwen2.5-coder:7b) and record the recategorization as a decision.
  --step landing   after the live attempts: each check asks for exactly "8 excluded by rule", which holds for one
                   task on its base but not for all three landed together (10). Replace each with a check that the
                   seven original entries remain, nothing but the arc's three is added, and this task's entry is
                   there, so the worker's verify run judges the combined landing. Run it only after the attempts:
                   the context pack shows the model its check, and the live attempts keep round 2's.

Usage: python3 util/ad-hoc/2026-12-24_orch_o6_row22_dict_entry.py --step live|landing [--db PATH] [--dry-run]
"""

import argparse
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "util"))
from orchestrator import config, db, triage  # noqa: E402

CENSUS = "util/ad-hoc/2026-09-22_p04_log_marker_census.py"
ORIGINAL = ["util/experiment_stack.bash", "util/isolated_stack.bash", "tests/test_experiment_stack_script.py", "util/experiments/run_suite.py", "util/ad-hoc/2026-09-22_p01_logging_corpus_run.bash", CENSUS, "util/ad-hoc/2026-09-22_p04_log_shape_survey.py"]
ARC = {1: "util/ad-hoc/2026-09-22_p04_harness_mutation_check.py", 2: "util/ad-hoc/2026-09-22_p04_reference_capture_excerpt.py", 3: "util/ad-hoc/2026-09-23_logconfig_custom_level_binding_repro.py"}


def landing_check(seq: int) -> str:
    table = (
        f"python3 -c \"import importlib.util as u, sys; s = u.spec_from_file_location('c', '{CENSUS}'); m = sys.modules['c'] = u.module_from_spec(s); s.loader.exec_module(m); k = set(m.EXCLUDED_FILES); "
        f"base = {set(ORIGINAL)!r}; arc = {set(ARC.values())!r}; assert base <= k and k - base <= arc and '{ARC[seq]}' in k, sorted(k)\""
    )
    census = f"python3 {CENSUS} --rev e052ef8 > \"$TMPDIR/census.txt\"; rc=$?; [ \"$rc\" -le 1 ] && grep -q '^census: by class' \"$TMPDIR/census.txt\" && ! grep -q '^{ARC[seq]}:' \"$TMPDIR/census.txt\""
    return f"{census} && {table}"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--step", choices=("live", "landing"), required=True)
    parser.add_argument("--db")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    cfg = config.load()
    conn = db.connect(args.db)
    arc = db.get_arc(conn, "row22")
    rows = {r["seq"]: r for r in db.tasks(conn, arc["id"]) if r["seq"] in ARC}
    for seq, row in sorted(rows.items()):
        if args.step == "live":
            print(f"#{seq}: category {row['category']} -> dict-entry")
            if not args.dry_run:
                with conn:
                    conn.execute("UPDATE tasks SET category = 'dict-entry' WHERE id = ?", (row["id"],))
                new = conn.execute("SELECT * FROM tasks WHERE id = ?", (row["id"],)).fetchone()
                result = triage.triage(db.task_input(new), cfg, lambda m, c, s: db.live_record(conn, m, c, s))
                db.record_triage(conn, row["id"], result)
                print(f"    {result['tier']} -> {result['route_tier']} {result['model']} ({result['mode']})")
        else:
            check = landing_check(seq)
            print(f"#{seq}: check -> {check}")
            if not args.dry_run:
                with conn:
                    conn.execute("UPDATE tasks SET check_cmd = ? WHERE id = ?", (check, row["id"]))
    if not args.dry_run:
        text = {
            "live": "Row 22's tasks 1 to 3 recategorized test-tooling -> dict-entry (one EXCLUDED_FILES entry each), so they run live on the dict-entry certification (O6).",
            "landing": "Row 22's tasks 1 to 3 judged by an order-independent check after their live attempts, since the three land together and the census then excludes 10, not 8.",
        }[args.step]
        db.add_decision(conn, arc["id"], text, "granted", "util/ad-hoc/2026-12-24_orch_o6_row22_dict_entry.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
