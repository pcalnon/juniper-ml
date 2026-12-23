#!/usr/bin/env python3
"""Replay round 2's malformed shadow replies under a looser SEARCH match, and judge what each would have applied.

Project:     juniper-ml
Sub-Project: orchestrator (phase O5, shadow round 2)
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-23
Status:      ad-hoc -- evidence for notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.7
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record

Most of round 2's malformed attempts had the target line in their pack and still copied it wrong: excerpt line
numbers left in, a fragment of the line where the format wants whole lines, or the line re-spaced. This asks whether
a looser match would have rescued them, without a model: for every attempt on arc o5r2 whose rounds were all
malformed, it takes round 1's reply and resolves each block against the base file by four rules, in order, each
accepted only when it matches exactly one place:

  1. strict, after removing an excerpt's `N: ` prefix from every line that has one;
  2. a one-line SEARCH as a fragment of a line (its trailing newline dropped, and the REPLACE's with it);
  3. whole lines compared with runs of whitespace collapsed, replaced by the file's own lines;
  4. a one-line SEARCH that is a sentence the file wraps over two to five lines (whitespace collapsed), replaced by
     one line (a Markdown paragraph reflows, so the joined line renders the same).

A resolved reply is rewritten with the file's exact text as its SEARCH and run through the real sandbox and gates
(2026-12-23_orch_o5_shadow_check_validation.validate, want pass), so "rescued" means it would have passed every
gate. The lead still judges each rescued diff, as for any attempt.

Usage: python3 util/ad-hoc/2026-12-23_orch_o5_round2_loose_match_replay.py [--out FILE] [--only ATTEMPT ...]
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "util"))

from orchestrator import config, db, local_attempt  # noqa: E402

PLAN = "2026-12-23_o5-shadow-round2.yaml"
spec = importlib.util.spec_from_file_location("checkval", ROOT / "util" / "ad-hoc" / "2026-12-23_orch_o5_shadow_check_validation.py")
checkval = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checkval)


def resolve(text: str, search: str, replace: str) -> tuple[str, str, str] | None:
    """(rule, exact SEARCH, REPLACE) for one block against the file's text, or None."""
    lines = search.splitlines(keepends=True)
    s1 = "".join(local_attempt.NUMBERED.sub("", line, count=1) for line in lines)
    r1 = "".join(local_attempt.NUMBERED.sub("", line, count=1) for line in replace.splitlines(keepends=True))
    if text.count(s1) == 1:
        return ("numbers", s1, r1) if s1 != search else ("strict", s1, r1)
    if s1.count("\n") <= 1 and s1.strip() and text.count(s1.rstrip("\n")) == 1:
        return "fragment", s1.rstrip("\n"), r1.rstrip("\n")
    norm = [re.sub(r"\s+", " ", line).strip() for line in s1.splitlines()]
    rows = text.splitlines(keepends=True)
    flat = [re.sub(r"\s+", " ", row).strip() for row in rows]
    hits = [i for i in range(len(rows) - len(norm) + 1) if flat[i : i + len(norm)] == norm]
    if norm and len(hits) == 1:
        exact = "".join(rows[hits[0] : hits[0] + len(norm)])
        return "whitespace", exact, r1 if r1.endswith("\n") or not exact.endswith("\n") else r1 + "\n"
    # A one-line SEARCH that is a sentence the file wraps: the shortest run of up to five lines that holds it once.
    if len(norm) == 1 and len(norm[0]) >= 20:
        found = []
        for k in range(2, 6):
            for i in range(len(rows) - k + 1):
                joined = " ".join(flat[i : i + k])
                if norm[0] in joined and norm[0] not in " ".join(flat[i : i + k - 1]) and norm[0] not in " ".join(flat[i + 1 : i + k]):
                    found.append((i, k, joined))
            if found:
                break
        if len(found) == 1:
            i, k, joined = found[0]
            indent = re.match(r"[ \t>]*", rows[i]).group(0)
            new = re.sub(r"\s+", " ", r1).strip()
            return "unwrapped", "".join(rows[i : i + k]), indent + joined.replace(norm[0], new, 1) + "\n"
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    ap.add_argument("--only", type=int, action="append", default=[])
    args = ap.parse_args()
    primary = Path(subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--path-format=absolute", "--git-common-dir"], capture_output=True, text=True, check=True).stdout.strip()).parent
    conn = db.connect()
    cfg = config.load(ROOT / "conf" / "orchestrator")
    rows = conn.execute("SELECT a.id, a.model, a.base_sha, a.result, a.results_dir, t.seq, t.category, t.files FROM attempts a JOIN tasks t ON t.id = a.task_id JOIN arcs r ON r.id = t.arc_id WHERE r.slug = 'o5r2' AND a.state = 'malformed' ORDER BY a.id").fetchall()
    out = []
    for row in rows:
        if args.only and row["id"] not in args.only:
            continue
        result = json.loads(row["result"])
        if any(r.get("state") != "malformed" for r in result["rounds"]):
            continue
        reply = (Path(row["results_dir"]) / "round-1" / "reply.txt").read_text(encoding="utf-8")
        rec = {"attempt": row["id"], "task": row["seq"], "category": row["category"], "model": row["model"]}
        try:
            edits = local_attempt.parse_edits(reply)
        except local_attempt.AttemptError as exc:
            rec["outcome"] = f"unparsed: {exc}"
            out.append(rec)
            print(rec, flush=True)
            continue
        files = json.loads(row["files"])
        staged, fixed, rules = {}, [], []
        for e in edits:
            if e["file"] not in files:
                rec["outcome"] = f"out of scope: {e['file']}"
                break
            text = staged.get(e["file"])
            if text is None:
                text = subprocess.run(["git", "-C", str(primary), "show", f"{row['base_sha']}:{e['file']}"], capture_output=True, text=True, check=True).stdout
            got = resolve(text, e["search"], e["replace"])
            if got is None:
                rec["outcome"] = "unresolved"
                break
            rule, exact, repl = got
            rules.append(rule)
            if "\n" not in exact:
                # a fragment: rewrite as the whole line, so the strict applier takes it
                start = text.rfind("\n", 0, text.index(exact)) + 1
                end = text.index("\n", text.index(exact)) + 1
                line = text[start:end]
                exact, repl = line, line.replace(exact, repl, 1)
            staged[e["file"]] = text.replace(exact, repl, 1)
            fixed.append(f"FILE: {e['file']}\n<<<<<<< SEARCH\n{exact}=======\n{repl if repl.endswith(chr(10)) else repl + chr(10)}>>>>>>> REPLACE\n")
        else:
            rec["rules"] = rules
            v = checkval.validate(f"{PLAN}#{row['seq']}", "".join(fixed), row["base_sha"], primary, cfg, want="pass")
            rec["outcome"] = "rescued: gates pass" if v.get("ok") else f"resolved, gates fail: {v.get('gates')}"
            rec["reply"] = "".join(fixed)
        out.append(rec)
        print({k: v for k, v in rec.items() if k != "reply"}, flush=True)
    if args.out:
        Path(args.out).write_text(json.dumps(out, indent=2), encoding="utf-8")
    rescued = sum(r["outcome"].startswith("rescued") for r in out)
    print(f"{len(out)} all-malformed attempts; {rescued} would pass every gate under the looser match")
    return 0


if __name__ == "__main__":
    sys.exit(main())
