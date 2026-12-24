#!/usr/bin/env python3
"""Validate phase O5's shadow-task checks: each must fail on its base and pass on the lead's reference answer.

Project:     juniper-ml
Sub-Project: orchestrator (phase O5, second half)
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-23
Status:      ad-hoc -- evidence for notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.6
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record

A check that passes on the base judges nothing, and one that fails on a correct answer fails every attempt (row 1's
task 8, §9.2 and §9.5 of the plan). For each reference in util/ad-hoc/2026-12-23_orch_o5_shadow_references.yaml this
creates a real sandbox (util/orchestrator/sandbox.py) at BASE, runs the task's check there untouched under bubblewrap
(want a non-zero exit), then applies the reference through local_attempt.apply_edits and runs every gate through
gates.run_gates, exactly as a worker judges an attempt (want passed). No model and no database are involved, and the
sandbox is removed afterwards.

Usage:
    python3 util/ad-hoc/2026-12-23_orch_o5_shadow_check_validation.py BASE [--only KEY ...] [--out FILE]
        [--references FILE] [--controls FILE]

--references names another answer file (round 2's: util/ad-hoc/2026-12-23_orch_o5_round2_references.yaml).
--controls also applies each recorded reply in FILE (round 2's: util/ad-hoc/2026-12-23_orch_o5_round2_controls.yaml)
and wants its gates to pass or fail as the lead judged it, so a tightened check is shown to reject the rework it was
tightened against and to keep an approved answer.

Exit 0 when every reference behaves as wanted, 1 otherwise.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "util"))

import yaml  # noqa: E402

from orchestrator import config, gates, local_attempt, sandbox  # noqa: E402

REFERENCES = ROOT / "util" / "ad-hoc" / "2026-12-23_orch_o5_shadow_references.yaml"
DECOMPOSITIONS = ROOT / "conf" / "orchestrator" / "decompositions"


def task_for(key: str) -> dict:
    name, seq = key.rsplit("#", 1)
    items = yaml.safe_load((DECOMPOSITIONS / name).read_text(encoding="utf-8"))["tasks"]
    return items[int(seq) - 1]


def validate(key: str, reply: str, base: str, repo: Path, cfg: dict, want: str = "reference") -> dict:
    task = task_for(key)
    spec = dict(task.get("gates") or {})
    row = {"key": key, "title": task["title"]}
    try:
        gates.check_spec(spec, key)
    except ValueError as exc:
        row["error"] = f"gate spec rejected by this checkout's gates.py: {exc}"
        return row
    task = {**task, "gates": spec}
    root = sandbox.default_root(repo)
    box = sandbox.create(repo, f"o5check-{key.split('#')[1]}", base, root)
    try:
        timeout = spec.get("timeout_seconds", 600)
        if want == "reference":
            on_base = sandbox.run(box, ["sh", "-c", task["check"]], timeout)
            row["base_check_exit"] = on_base.returncode
            if on_base.returncode == 0:
                row["base_check_log"] = (on_base.stdout + on_base.stderr)[-1500:]
        local_attempt.apply_edits(box, local_attempt.parse_edits(reply), task["files"])
        verdicts = gates.run_gates(box, base, task, cfg, sandbox.run)
        row["reference_passed"] = verdicts["passed"]
        row["gates"] = {name: v["status"] for name, v in verdicts["gates"].items()}
        if not verdicts["passed"]:
            row["failed"] = {name: {"reason": v["reason"], "log": v["log"][-2000:]} for name, v in verdicts["gates"].items() if v["status"] == "fail"}
            if verdicts.get("reason"):
                row["failed"]["run_gates"] = verdicts["reason"]
    finally:
        sandbox.remove(box, root)
    if want == "reference":
        row["ok"] = row.get("base_check_exit", 0) != 0 and row.get("reference_passed") is True
    else:
        row["ok"] = row.get("reference_passed") is (want == "pass")
    return row


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("base", help="the commit every shadow attempt starts from")
    ap.add_argument("--only", action="append", default=[], help="a reference key; repeatable")
    ap.add_argument("--out", help="write every row as JSON here")
    ap.add_argument("--repo", default=str(config.checkout()), help="the repository sandboxes clone (default: the primary checkout)")
    ap.add_argument("--references", default=str(REFERENCES), help="the reference answers (default: round 1's)")
    ap.add_argument("--controls", help="recorded replies, each with the verdict its gates must reach")
    args = ap.parse_args(argv)
    refs = yaml.safe_load(Path(args.references).read_text(encoding="utf-8"))
    cfg = config.load(ROOT / "conf" / "orchestrator")
    rows = []
    for key, reply in refs.items():
        if args.only and key not in args.only:
            continue
        row = validate(key, reply, args.base, Path(args.repo), cfg)
        rows.append(row)
        verdict = "OK  " if row.get("ok") else "FAIL"
        print(f"{verdict} {key}: base check exit {row.get('base_check_exit')}, reference {'passed' if row.get('reference_passed') else 'failed'} {row.get('gates', '')} {row.get('error', '')}", flush=True)
    for c in yaml.safe_load(Path(args.controls).read_text(encoding="utf-8")) if args.controls else []:
        if args.only and c["key"] not in args.only:
            continue
        row = validate(c["key"], c["reply"], args.base, Path(args.repo), cfg, want=c["want"])
        row["key"] = f"{c['key']} (attempt {c['attempt']}, want {c['want']})"
        rows.append(row)
        print(f"{'OK  ' if row.get('ok') else 'FAIL'} {row['key']}: gates {'passed' if row.get('reference_passed') else 'failed'} {row.get('gates', '')} {row.get('error', '')}", flush=True)
    if args.out:
        Path(args.out).write_text(json.dumps(rows, indent=2), encoding="utf-8")
    bad = [r["key"] for r in rows if not r.get("ok")]
    print(f"{len(rows) - len(bad)} of {len(rows)} references and controls behave as wanted" + (f"; not: {', '.join(bad)}" if bad else ""))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
