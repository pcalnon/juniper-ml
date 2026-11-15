#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p_gtmp_count.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: kind -> _kind.
"""Lane 16P-R34B probe: gate G-TMP's count on a tree, by main's checker's own functions, without a checkout.

Usage: p_gtmp_count.py <ls-tree listing> <cat-file --batch dump> <checker.py> <baseline.json> [--branch-paths FILE] [--list-over] [--write-baseline OUT]

Reads the tree's listing (`git ls-tree -r <tree>`), the blobs (`git cat-file --batch < ids`), main's
checker (for `in_scope`, `literal_lines`, `render_baseline`) and a baseline. Prints:
  - the whole-scope count (files with a literal line, literal lines);
  - the check's verdict: files over their baseline, with their counts;
  - what `--update-baseline` would change against that baseline (added, raised, lowered, dropped);
  - with --branch-paths (the output of `git diff --name-only f694a450 <commit>`), the branch's own files' count,
    classed as h1025 classes them: round passes, Phase 16's archived review scripts, other files.
With --write-baseline, writes the regenerated baseline (the checker's rendered form) to OUT (in scratch).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path


def load(path: str):
    spec = importlib.util.spec_from_file_location("gtmp_checker", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["gtmp_checker"] = mod
    spec.loader.exec_module(mod)
    return mod


def rows(listing: str):
    for line in Path(listing).read_text(encoding="utf-8", errors="surrogateescape").splitlines():
        meta, _, rel = line.partition("\t")
        mode, kind, sha = meta.split()[:3]
        yield mode, kind, sha, rel


def parse_batch(path: str) -> dict[str, bytes]:
    data = Path(path).read_bytes()
    out = {}
    pos = 0
    while pos < len(data):
        nl = data.index(b"\n", pos)
        head = data[pos:nl].decode("ascii").split()
        if len(head) == 2 and head[1] == "missing":
            pos = nl + 1
            continue
        sha, _kind, size = head[0], head[1], int(head[2])
        body = data[nl + 1 : nl + 1 + size]
        out[sha] = body
        pos = nl + 1 + size + 1
    return out


PASS_RE = re.compile(r"^util/ad-hoc/\d{4}-\d{2}-\d{2}_(phase16_ledger_round\d+[a-z_]*corrections|phase12_ledger_round\d+_corrections|.*ledger.*corrections).*\.py$")
P16_RE = re.compile(r"^util/ad-hoc/\d{4}-\d{2}-\d{2}_phase16_")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("listing")
    ap.add_argument("dump")
    ap.add_argument("checker")
    ap.add_argument("baseline")
    ap.add_argument("--branch-paths")
    ap.add_argument("--list-over", action="store_true")
    ap.add_argument("--list-branch", action="store_true")
    ap.add_argument("--write-baseline")
    args = ap.parse_args()
    mod = load(args.checker)
    blobs = parse_batch(args.dump)
    allowed = json.loads(Path(args.baseline).read_text(encoding="utf-8"))["files"]
    counts = {}
    scope = 0
    for mode, kind, sha, rel in rows(args.listing):
        if kind != "blob" or mode == "120000" or not mod.in_scope(rel):
            continue
        scope += 1
        hits = mod.literal_lines(blobs[sha])
        if hits:
            counts[rel] = len(hits)
    print(f"scope: {scope} files; with a literal line: {len(counts)} files, {sum(counts.values())} lines")
    print(f"baseline given: {len(allowed)} files, {sum(allowed.values())} lines")
    over = {r: n for r, n in counts.items() if n > allowed.get(r, 0)}
    print(f"check: {'FAIL' if over else 'PASS'} -- {len(over)} files over their baseline, {sum(over.values())} lines in them; unlisted among them: {sum(1 for r in over if r not in allowed)} files, {sum(n for r, n in over.items() if r not in allowed)} lines")
    if args.list_over:
        for r in sorted(over):
            print(f"  OVER {r}: {over[r]} (baseline {allowed.get(r, 0)})")
    added = {r: n for r, n in counts.items() if r not in allowed}
    raised = {r: (allowed[r], n) for r, n in counts.items() if r in allowed and n > allowed[r]}
    lowered = {r: (allowed[r], n) for r, n in counts.items() if r in allowed and n < allowed[r]}
    dropped = {r: n for r, n in allowed.items() if r not in counts}
    print(f"--update-baseline would: add {len(added)} files / {sum(added.values())} lines; raise {len(raised)}; lower {len(lowered)}; drop {len(dropped)} -> {len(counts)} files, {sum(counts.values())} lines")
    for r, (a, b) in sorted(raised.items()):
        print(f"  RAISE {r}: {a} -> {b}")
    for r, (a, b) in sorted(lowered.items()):
        print(f"  LOWER {r}: {a} -> {b}")
    for r, n in sorted(dropped.items()):
        print(f"  DROP  {r}: {n} -> 0")
    if args.branch_paths:
        bp = set(Path(args.branch_paths).read_text(encoding="utf-8").splitlines())
        mine = {r: n for r, n in counts.items() if r in bp}
        notmine_added = {r: n for r, n in added.items() if r not in bp}
        print(f"branch's files with a literal line: {len(mine)} files, {sum(mine.values())} lines; of the added, not the branch's: {len(notmine_added)}")
        cls = {"pass": [0, 0], "p16": [0, 0], "other": [0, 0]}
        outside_adhoc = []
        for r, n in sorted(mine.items()):
            if not r.startswith("util/ad-hoc/"):
                outside_adhoc.append(r)
            if PASS_RE.match(r):
                k = "pass"
            elif P16_RE.match(r):
                k = "p16"
            else:
                k = "other"
            cls[k][0] += 1
            cls[k][1] += n
            if args.list_branch:
                print(f"  {k:5s} {n:4d} {r}")
        print(f"  round passes: {cls['pass'][1]} lines in {cls['pass'][0]} files; Phase 16's other archived scripts: {cls['p16'][1]} in {cls['p16'][0]}; other files: {cls['other'][1]} in {cls['other'][0]}")
        print(f"  branch's counted files outside util/ad-hoc/: {len(outside_adhoc)} {outside_adhoc[:10]}")
    if args.write_baseline:
        Path(args.write_baseline).write_text(mod.render_baseline(counts), encoding="utf-8")
        print(f"wrote {args.write_baseline}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
