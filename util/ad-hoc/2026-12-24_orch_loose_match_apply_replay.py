#!/usr/bin/env python3
"""Replay round 2's all-malformed shadow replies through the orchestrator's own apply_edits, with its loose match.

Project:     juniper-ml
Sub-Project: orchestrator (the looser SEARCH match after phase O6)
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-24
Status:      ad-hoc -- evidence for notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.7 (the shipped rules); output in reports/orchestrator-loose-match-2026-12-24/apply-replay.txt
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record

util/ad-hoc/2026-12-23_orch_o5_round2_loose_match_replay.py measured four candidate rules on the 26 attempts of arc
o5r2 whose every round was malformed. This runs the rules that shipped, local_attempt.loose_match() inside
apply_edits(), on the same first replies: each reply is applied to its base files in a scratch directory, and a reply
that applies is rewritten as strict blocks with the same result (strict_blocks) and run through the real
sandbox and gates (2026-12-23_orch_o5_shadow_check_validation.validate, want pass). It also checks each applied
file against the prototype's resolve(), so the shipped rules are known to do what the measured ones did.

Usage: python3 util/ad-hoc/2026-12-24_orch_loose_match_apply_replay.py [--out FILE]
"""

from __future__ import annotations

import argparse
import difflib
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "util"))

from orchestrator import config, db, local_attempt  # noqa: E402

PLAN = "2026-12-23_o5-shadow-round2.yaml"


def load(name: str):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), ROOT / "util" / "ad-hoc" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


checkval = load("2026-12-23_orch_o5_shadow_check_validation")
proto = load("2026-12-23_orch_o5_round2_loose_match_replay")


def strict_blocks(rel: str, old: str, new: str) -> str:
    """Strict edit blocks that turn old into new: one per changed run of lines, widened by a line of context on each
    side until its SEARCH matches once. (A whole-file block cannot carry a Markdown file: parse_edits drops fence
    lines.)"""
    a, b = old.splitlines(keepends=True), new.splitlines(keepends=True)
    blocks = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        lo, hi = i1, i2
        while "".join(a[lo:hi]) == "" or old.count("".join(a[lo:hi])) != 1:
            lo, hi = max(0, lo - 1), min(len(a), hi + 1)
        search, replace = "".join(a[lo:hi]), "".join(a[lo:i1] + b[j1:j2] + a[i2:hi])
        blocks.append(f"FILE: {rel}\n<<<<<<< SEARCH\n{search}=======\n{replace}>>>>>>> REPLACE\n")
    return "".join(reversed(blocks))  # bottom up, so each block's SEARCH is still the original text


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    args = ap.parse_args()
    primary = Path(subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--path-format=absolute", "--git-common-dir"], capture_output=True, text=True, check=True).stdout.strip()).parent
    conn = db.connect()
    cfg = config.load(ROOT / "conf" / "orchestrator")
    rows = conn.execute("SELECT a.id, a.model, a.base_sha, a.result, a.results_dir, t.seq, t.category, t.files FROM attempts a JOIN tasks t ON t.id = a.task_id JOIN arcs r ON r.id = t.arc_id WHERE r.slug = 'o5r2' AND a.state = 'malformed' ORDER BY a.id").fetchall()
    out = []
    scratch_root = primary / "tmp" / "orchestrator" / "loose-replay"
    scratch_root.mkdir(parents=True, exist_ok=True)
    for row in rows:
        if any(r.get("state") != "malformed" for r in json.loads(row["result"])["rounds"]):
            continue
        rec = {"attempt": row["id"], "task": row["seq"], "category": row["category"], "model": row["model"]}
        reply = (Path(row["results_dir"]) / "round-1" / "reply.txt").read_text(encoding="utf-8")
        files = json.loads(row["files"])
        base = {f: subprocess.run(["git", "-C", str(primary), "show", f"{row['base_sha']}:{f}"], capture_output=True, text=True, check=True).stdout for f in files}
        box = Path(tempfile.mkdtemp(dir=scratch_root))
        try:
            for f, text in base.items():
                (box / f).parent.mkdir(parents=True, exist_ok=True)
                (box / f).write_text(text, encoding="utf-8")
            try:
                edits = local_attempt.parse_edits(reply)
                changed = local_attempt.apply_edits(box, edits, files)
            except local_attempt.AttemptError as exc:
                rec["outcome"] = f"still malformed: {str(exc).splitlines()[0][:120]}"
                out.append(rec)
                print(rec, flush=True)
                continue
            rec["rules"] = [e.get("match", "exact") for e in edits]
            after = {f: (box / f).read_text(encoding="utf-8") for f in changed}
        finally:
            shutil.rmtree(box)
        # the prototype's result for the same reply, block by block
        staged = dict(base)
        for e in edits:
            got = proto.resolve(staged[e["file"]], e["search"], e["replace"])
            if got is None:
                staged = None
                break
            _, exact, repl = got
            staged[e["file"]] = staged[e["file"]].replace(exact, repl, 1)
        rec["same_as_prototype"] = staged is not None and all(staged[f] == after[f] for f in after)
        strict = "".join(strict_blocks(f, base[f], after[f]) for f in changed)
        try:
            v = checkval.validate(f"{PLAN}#{row['seq']}", strict, row["base_sha"], primary, cfg, want="pass")
        except local_attempt.AttemptError as exc:
            v = {"ok": False, "gates": f"strict rewrite did not apply: {str(exc).splitlines()[0][:120]}"}
        rec["outcome"] = "applies: gates pass" if v.get("ok") else f"applies, gates fail: {v.get('gates')}"
        out.append(rec)
        print(rec, flush=True)
    if args.out:
        Path(args.out).write_text(json.dumps(out, indent=2), encoding="utf-8")
    applied = sum(r["outcome"].startswith("applies") for r in out)
    passing = sum(r["outcome"] == "applies: gates pass" for r in out)
    print(f"{len(out)} all-malformed attempts; {applied} apply under the loose match; {passing} of those pass every gate")
    return 0


if __name__ == "__main__":
    sys.exit(main())
