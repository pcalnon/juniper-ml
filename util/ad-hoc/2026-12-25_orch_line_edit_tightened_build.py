#!/usr/bin/env python3
"""Write the tightened line-edit tasks: round 2's twelve, each naming its one line and checking that nothing else moved.

Project:     juniper-ml
Sub-Project: orchestrator (line edits after the Overtoad's no-go of 2026-12-25)
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-25
Status:      ad-hoc -- evidence for notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.12
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record

The Overtoad ruled no-go on qwen2.5-coder:7b's line edits and asked for tighter task descriptions and checks before any
new round. Rounds 3 and 4 (plan §9.10, §9.11) missed on targeting: a model quoted a row other than the one the task
named, or a near copy of it, and every task said "Change nothing else" while no check tested it. For each of arc o5r2's
line-edit tasks 11 to 22 this:

  1. applies the lead's reference answer (util/ad-hoc/2026-12-23_orch_o5_round2_references.yaml; for task 17, attempt 226's approved reply) to the file at round
     1's base a3a34f0b6, and requires that it changes exactly one line;
  2. appends to the description that line's number and its exact text, and that no other line may change;
  3. appends to the check a test that the file's diff against HEAD (the attempt's base, in a sandbox) is one hunk
     replacing exactly that line with exactly one line. The test is inline shell, because the base holds no helper.

It writes conf/orchestrator/decompositions/2026-12-25_line-edit-tightened.yaml (tasks 1 to 12 = o5r2's 11 to 22),
util/ad-hoc/2026-12-25_orch_line_edit_tightened_references.yaml, and the controls
util/ad-hoc/2026-12-25_orch_line_edit_tightened_controls.yaml: every passing line-edit reply of rounds 2 to 4 with the
lead's verdict (want pass when approved), and for each task its reference plus another task's reference on the same
file, a two-line change that holds every fact the old check tests (want fail). util/ad-hoc/2026-12-23_orch_o5_shadow_check_validation.py
runs both against the base. The tightened checks hold for a base-relative attempt only: a landed task's verify run
needs a landing check, as O6 did for row 22 (plan §9.8).

Usage: python3 util/ad-hoc/2026-12-25_orch_line_edit_tightened_build.py   (rewrites the three files; idempotent)
"""

from __future__ import annotations

import difflib
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "util"))

from orchestrator import local_attempt  # noqa: E402

BASE = "a3a34f0b6"
D = ROOT / "conf" / "orchestrator" / "decompositions"
OLD = "2026-12-23_o5-shadow-round2.yaml"
NEW = "2026-12-25_line-edit-tightened.yaml"
REFS = ROOT / "util" / "ad-hoc" / "2026-12-23_orch_o5_round2_references.yaml"
REFS_OUT = ROOT / "util" / "ad-hoc" / "2026-12-25_orch_line_edit_tightened_references.yaml"
CONTROLS_OUT = ROOT / "util" / "ad-hoc" / "2026-12-25_orch_line_edit_tightened_controls.yaml"
VERDICTS = [ROOT / "reports" / p / "lead-verdicts.tsv" for p in ("orchestrator-o5-shadow-round2-2026-12-23", "orchestrator-loose-match-2026-12-24", "orchestrator-line-edit-round4-2026-12-25")]
SEQS = range(11, 23)
# Round 2's reference for task 17 rewraps the sentence onto two lines; the approved round-4 attempt 226 wrote the same
# change as one line, which keeps every task a one-line-for-one-line replacement.
REF_FROM_ATTEMPT = {17: 226}


def base_file(rel: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT), "show", f"{BASE}:{rel}"], capture_output=True, text=True, check=True).stdout


def changed_line(rel: str, reply: str) -> tuple[int, str]:
    """(1-based line number, old text) of the one line the reply changes in the base file; raise unless exactly one."""
    old = base_file(rel)
    with tempfile.TemporaryDirectory(dir=ROOT / "tmp") as d:
        (Path(d) / rel).parent.mkdir(parents=True, exist_ok=True)
        (Path(d) / rel).write_text(old, encoding="utf-8")
        local_attempt.apply_edits(Path(d), local_attempt.parse_edits(reply), [rel])
        new = (Path(d) / rel).read_text(encoding="utf-8")
    ops = [op for op in difflib.SequenceMatcher(a=old.splitlines(), b=new.splitlines(), autojunk=False).get_opcodes() if op[0] != "equal"]
    if len(ops) != 1 or ops[0][0] != "replace" or ops[0][2] - ops[0][1] != 1 or ops[0][4] - ops[0][3] != 1:
        raise SystemExit(f"{rel}: the reference does not replace exactly one line: {ops}")
    return ops[0][1] + 1, old.splitlines()[ops[0][1]]


def one_line_test(n: int) -> str:
    return f'git diff --no-ext-diff --no-color -U0 HEAD -- "$F" > "$TMPDIR/one-line.diff" && [ "$(grep -c \'^@@\' "$TMPDIR/one-line.diff")" = 1 ] && grep -q \'^@@ -{n} +{n} @@\' "$TMPDIR/one-line.diff"'


def attempt_reply(aid: int) -> str:
    conn = sqlite3.connect(os.path.expanduser("~/.local/state/juniper/orchestrator/state.db"))
    result, results_dir = conn.execute("SELECT result, results_dir FROM attempts WHERE id = ?", (aid,)).fetchone()
    return (Path(results_dir) / f"round-{len(json.loads(result)['rounds'])}" / "reply.txt").read_text(encoding="utf-8")


def recorded_replies() -> list[dict]:
    """Every passing line-edit attempt of rounds 2 to 4 on tasks 11 to 22, its last round's reply and the lead's verdict."""
    verdicts = {}
    for path in VERDICTS:
        for line in path.read_text(encoding="utf-8").splitlines()[1:]:
            cols = line.split("\t")
            verdicts[int(cols[0])] = cols[4]
    conn = sqlite3.connect(os.path.expanduser("~/.local/state/juniper/orchestrator/state.db"))
    rows = conn.execute("SELECT a.id, t.seq, a.result, a.results_dir FROM attempts a JOIN tasks t ON t.id = a.task_id JOIN arcs r ON r.id = t.arc_id WHERE r.slug = 'o5r2' AND t.category = 'line-edit' AND a.state = 'passed' ORDER BY a.id").fetchall()
    out = []
    for aid, seq, result, results_dir in rows:
        out.append({"attempt": aid, "seq": seq, "verdict": verdicts.get(aid, "-"), "reply": attempt_reply(aid)})
    return out


def main() -> int:
    tasks = yaml.safe_load((D / OLD).read_text(encoding="utf-8"))["tasks"]
    refs = yaml.safe_load(REFS.read_text(encoding="utf-8"))
    new_tasks, new_refs, lines = [], {}, {}
    for k, seq in enumerate(SEQS, 1):
        t = dict(tasks[seq - 1])
        assert t["category"] == "line-edit", (seq, t["category"])
        rel = t["files"][0]
        ref = attempt_reply(REF_FROM_ATTEMPT[seq]) if seq in REF_FROM_ATTEMPT else refs[f"{OLD}#{seq}"]
        refs[f"{OLD}#{seq}"] = ref
        n, text = changed_line(rel, ref)
        lines[seq] = (rel, n)
        t["description"] = f"{t['description'].rstrip()}\n\nThe one line to change is line {n} of {rel}, which reads exactly:\n\n{text}\n\nCopy that whole line, without its line number, as your SEARCH. The check fails any change to another line of the file."
        t["check"] = f"{t['check']} && {one_line_test(n)}"
        new_tasks.append(t)
        new_refs[f"{NEW}#{k}"] = ref
    header = ("# Arc o5r2's line-edit tasks 11 to 22, tightened after the Overtoad's no-go of 2026-12-25: each description names its\n"
              "# one line and quotes it, and each check also requires that the diff against HEAD replaces exactly that line.\n"
              "#\n# GENERATED by util/ad-hoc/2026-12-25_orch_line_edit_tightened_build.py; edit that script, not this file. Task k is\n"
              "# o5r2's task k + 10. Every task runs from round 1's base a3a34f0b6. notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_\n"
              "# ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.12 describes it.\n")
    (D / NEW).write_text(header + yaml.safe_dump({"tasks": new_tasks}, sort_keys=False, allow_unicode=True, width=120), encoding="utf-8")
    REFS_OUT.write_text("# The lead's reference answers for the tightened line-edit tasks, keyed \"<decomposition>#<task number>\": round 2's for\n# o5r2's tasks 11 to 22. GENERATED by util/ad-hoc/2026-12-25_orch_line_edit_tightened_build.py.\n" + yaml.safe_dump(new_refs, sort_keys=False, allow_unicode=True, width=120, default_style="|"), encoding="utf-8")
    controls = []
    for r in recorded_replies():
        # Attempt 182's one rework reason, excerpt line numbers in its REPLACE, is what juniper-ml#3114's parser now strips.
        if r["verdict"] in ("approve", "rework") and r["attempt"] != 182:
            controls.append({"key": f"{NEW}#{r['seq'] - 10}", "attempt": r["attempt"], "want": "pass" if r["verdict"] == "approve" else "fail", "reply": r["reply"]})
    # A two-line change holding every fact the old check tests: each task's reference plus the next task's on the same file.
    by_file: dict[str, list[int]] = {}
    for seq, (rel, _) in lines.items():
        by_file.setdefault(rel, []).append(seq)
    for seqs in by_file.values():
        for i, seq in enumerate(seqs):
            other = seqs[(i + 1) % len(seqs)]
            reply = refs[f"{OLD}#{seq}"].rstrip("\n") + "\n" + refs[f"{OLD}#{other}"]
            controls.append({"key": f"{NEW}#{seq - 10}", "attempt": f"reference {seq} + reference {other}", "want": "fail", "reply": reply})
    CONTROLS_OUT.write_text("# Replies the tightened line-edit checks must judge as wanted: the lead's verdicts on rounds 2 to 4, and two-line changes\n# that hold every fact round 2's checks test (want fail). GENERATED by\n# util/ad-hoc/2026-12-25_orch_line_edit_tightened_build.py; run by util/ad-hoc/2026-12-23_orch_o5_shadow_check_validation.py --controls.\n" + yaml.safe_dump(controls, sort_keys=False, allow_unicode=True, width=120), encoding="utf-8")
    print(f"{len(new_tasks)} tasks, {len(new_refs)} references, {len(controls)} controls; lines: {dict(sorted((s, n) for s, (_, n) in lines.items()))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
