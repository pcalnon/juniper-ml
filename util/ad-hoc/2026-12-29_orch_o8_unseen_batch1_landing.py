#!/usr/bin/env python3
"""Sheet, landing checks and tally for arc unseen1's attempts: the first batch of units the line check has not seen.

Project:     juniper-ml
Sub-Project: orchestrator (phase O8e, unseen units)
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-29
Status:      ad-hoc, single use
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.21;
             conf/orchestrator/decompositions/2026-12-29_unseen-units-batch1.yaml;
             util/ad-hoc/2026-12-26_orch_live_le_landing.py, whose landing check this repeats

unseen1's tasks ran live on qwen2.5-coder:7b and in shadow on qwen3:8b from ec2431fb. Each task's check ends with a
test that `git diff -U0 HEAD` of its file is one hunk replacing its one line, which holds for an attempt judged in
its sandbox and never for a landed commit, where HEAD already has the change (plan §9.12). The landing check keeps
the task's own content tests and replaces that test with one against the attempts' base: the file's hunks since
ec2431fb include this task's line and no line but those of the tasks landed with it.

  --step sheet      print, for every round of every local attempt of the arc that applied a diff, the task's
                    reference line, the round's added and removed lines, its gates, and the line check's findings
                    on it. Reads only. The lead judges from this.
  --step landing    for the tasks --verdicts approves a live attempt of, write the landing checks to the database
                    and record the change as a decision. Run it only after every attempt: the context pack shows
                    a model its task's check.
  --step validate   run each such task's landing check in --cwd (a checkout with the approved diffs applied) and
                    print its exit; it builds the checks from the database's current ones and writes nothing.
  --step tally      print one line per local attempt of the arc with the lead's verdict, then the totals by model.

--verdicts is a TSV whose columns are attempt, model, task, shape, verdict (approve, rework, exclude or -), note.

Usage (the runner's interpreter, which has the deployed code's dependencies):
  env -u ANTHROPIC_API_KEY ~/.local/share/juniper/orchestrator/runner/bin/python \
      util/ad-hoc/2026-12-29_orch_o8_unseen_batch1_landing.py --step sheet|landing|validate|tally [--cwd DIR] [--verdicts TSV] [--db PATH] [--dry-run]
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import yaml

APP = Path.home() / ".local" / "share" / "juniper" / "orchestrator" / "app" / "current"
sys.path.insert(0, str(APP / "util"))
from orchestrator import db  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
ARC = "unseen1"
BASE = "ec2431fb"
PLAN = "2026-12-29_unseen-units-batch1.yaml"
REFS = ROOT / "util" / "ad-hoc" / "2026-12-29_orch_o8_unseen_batch1_references.yaml"
ATTEMPT_TEST = ' && git diff --no-ext-diff --no-color -U0 HEAD -- "$F" > "$TMPDIR/one-line.diff"'
SOURCE = "util/ad-hoc/2026-12-29_orch_o8_unseen_batch1_landing.py"
LOCAL = ("live", "shadow")


def read_verdicts(path: str | None) -> dict[int, str]:
    verdicts = {}
    if path:
        for line in Path(path).read_text(encoding="utf-8").splitlines()[1:]:
            cols = line.split("\t")
            verdicts[int(cols[0])] = cols[4]
    return verdicts


def attempts(conn, arc) -> list:
    marks = ",".join("?" * len(LOCAL))
    return conn.execute(f"SELECT a.id, a.kind, a.model, a.state, a.result, a.results_dir, t.seq, t.id AS task_id FROM attempts a JOIN tasks t ON t.id = a.task_id WHERE t.arc_id = ? AND a.kind IN ({marks}) ORDER BY a.id", (arc["id"], *LOCAL)).fetchall()  # nosec B608 -- placeholders only


def named(task_row) -> tuple[str, int]:
    """(file, line) the task's description names."""
    rel = json.loads(task_row["files"])[0]
    marker = f" of {rel}, which reads exactly:"
    head = task_row["description"].split(marker)[0]
    return rel, int(head.rsplit("line ", 1)[1])


def landing_check(check: str, path: str, line: int, batch: list[int]) -> str:
    """The task's own content tests, then the batch test against the attempts' base."""
    if ATTEMPT_TEST not in check:
        raise SystemExit(f"line {line} of {path}: its check does not end with the attempt's one-line test")
    lines = "|".join(f"{n} \\+{n}" for n in sorted(batch))
    return (
        check.split(ATTEMPT_TEST)[0]
        + f' && git diff --no-ext-diff --no-color -U0 {BASE} -- "$F" > "$TMPDIR/landing.diff"'
        + f" && grep -q '^@@ -{line} +{line} @@' \"$TMPDIR/landing.diff\""
        + f" && ! grep '^@@' \"$TMPDIR/landing.diff\" | grep -qvE '^@@ -({lines}) @@'"
    )


def sheet(conn, arc) -> int:
    refs = yaml.safe_load(REFS.read_text(encoding="utf-8"))
    findings: dict = {}
    for row in conn.execute("SELECT id, state, result FROM attempts WHERE kind = 'role' ORDER BY id"):
        r = json.loads(row["result"] or "{}")
        if r.get("role") == "line-check" and r.get("shadow"):
            findings[(r["subject"]["attempt"], r["subject"]["round"])] = (row["id"], row["state"], r.get("findings") or [], r.get("error"))
    for a in attempts(conn, arc):
        result = json.loads(a["result"] or "{}")
        print(f"\n===== attempt {a['id']} [{a['kind']}] {a['model']} task {a['seq']}: {a['state']}" + (f" error={result.get('error')}" if result.get("error") else ""))
        want = refs[f"{PLAN}#{a['seq']}"].split("=======\n")[1].split("\n>>>>>>> REPLACE")[0]
        print(f"  reference  + {want}")
        for step in result.get("rounds") or []:
            head = f"  round {step['round']}: {step.get('state')}"
            if step.get("malformed"):
                print(f"{head}: malformed: {step['malformed'][:300]}")
                continue
            gates = {k: v["status"] for k, v in (step.get("gates") or {}).items()}
            failed = {k: (step["gates"][k].get("reason") or "")[:200] for k, v in gates.items() if v == "fail"}
            print(f"{head} diff {step.get('diff_sha')} gates {gates}" + (f" FAILED {failed}" if failed else ""))
            diff = Path(a["results_dir"]) / f"round-{step['round']}" / "attempt.diff"
            if diff.is_file():
                for line in diff.read_text(encoding="utf-8").splitlines():
                    if line[:1] in "+-" and not line.startswith(("+++", "---")):
                        print(f"             {line[0]} {line[1:]}" + ("   <== the reference" if line[0] == "+" and line[1:] == want else ""))
            role = findings.get((a["id"], step["round"]))
            if role is None:
                print("    line check: NO SHADOW RUN")
            else:
                print(f"    line check (role attempt {role[0]}): {role[1]}" + (f" error={role[3]}" if role[3] else ""))
                for f in role[2]:
                    print(f"      [{f.get('rule')}] {f.get('why')}")
    return 0


def tally(conn, arc, verdicts: dict[int, str]) -> int:
    by_model: dict = {}
    for a in attempts(conn, arc):
        result = json.loads(a["result"] or "{}")
        rounds = result.get("rounds") or []
        seconds = result.get("model_seconds") or 0.0
        print(f"{a['id']}\t{a['kind']}\t{a['model']}\t{ARC}#{a['seq']}\tline-edit\t{a['state']}\trounds={len(rounds)}\tverdict={verdicts.get(a['id'], '-')}\tmodel_s={seconds}")
        m = by_model.setdefault((a["model"], a["kind"]), {"n": 0, "passed": 0, "approve": 0, "malformed": 0, "failed": 0, "error": 0, "seconds": 0.0})
        m["n"] += 1
        m["seconds"] += seconds
        m["approve"] += verdicts.get(a["id"]) == "approve"
        if a["state"] in m:
            m[a["state"]] += 1
    print("model\tkind\tshape\tattempts\tpassed every gate\tlead approves without rework\tmalformed\tfailed a gate\terror\tmodel s per attempt")
    for (model, kind), m in by_model.items():
        print(f"{model}\t{kind}\tline-edit\t{m['n']}\t{m['passed']}\t{m['approve']}\t{m['malformed']}\t{m['failed']}\t{m['error']}\t{m['seconds'] / m['n']:.0f}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--step", choices=("sheet", "landing", "validate", "tally"), required=True)
    parser.add_argument("--cwd")
    parser.add_argument("--verdicts")
    parser.add_argument("--db")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    conn = db.connect(args.db)
    arc = db.get_arc(conn, ARC)
    verdicts = read_verdicts(args.verdicts)
    if args.step == "sheet":
        return sheet(conn, arc)
    if args.step == "tally":
        return tally(conn, arc, verdicts)
    approved = sorted({a["seq"] for a in attempts(conn, arc) if a["kind"] == "live" and a["state"] == "passed" and verdicts.get(a["id"]) == "approve"})
    rows = {r["seq"]: r for r in db.tasks(conn, arc["id"]) if r["seq"] in approved}
    where = {seq: named(row) for seq, row in rows.items()}
    failed = 0
    for seq, row in sorted(rows.items()):
        path, line = where[seq]
        batch = [n for p, n in where.values() if p == path]
        check = row["check_cmd"] if ATTEMPT_TEST not in row["check_cmd"] else landing_check(row["check_cmd"], path, line, batch)
        if args.step == "validate":
            cwd = Path(args.cwd).resolve()
            tmp = cwd / "tmp"
            tmp.mkdir(exist_ok=True)
            done = subprocess.run(["sh", "-c", check], cwd=cwd, env={**os.environ, "PWD": str(cwd), "TMPDIR": str(tmp)}, capture_output=True, text=True)
            print(f"#{seq}: exit {done.returncode}" + (f" {(done.stdout + done.stderr).strip()[-200:]}" if done.returncode else ""))
            failed += done.returncode != 0
            continue
        print(f"#{seq}: check -> {check}")
        if not args.dry_run:
            with conn:
                conn.execute("UPDATE tasks SET check_cmd = ? WHERE id = ?", (check, row["id"]))
    if args.step == "landing" and not args.dry_run and rows:
        text = f"{ARC}'s tasks {', '.join(map(str, sorted(rows)))} judged by a landing check after their live attempts: each task's content tests, then that its file's hunks since {BASE} include its line and no line outside the batch."
        db.add_decision(conn, arc["id"], text, "granted", SOURCE)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
