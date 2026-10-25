#!/usr/bin/env python3
# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-C (records, consistency, conventions and hygiene) (lane 'c').
# Its own probe, copied from the lane's tmpfs scratch path 'check6_home_path.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 3 open() closed, 0 unused import(s), 0 unread global(s) renamed.
"""Lane 16P-C item 6 (CI hygiene): apply G-PATH's rule (util/home_path_literal_check.py at 3050eaec) to the
changed files: a literal line contains the needle and not the pragma; a file the baseline does not list
allows none. Reads the extracted files under ./changed and the baseline JSON. Prints file names and counts.
The needle is assembled at runtime so this script itself carries no literal."""
import json
import os


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()

def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


D = os.path.dirname(os.path.abspath(__file__))
NEEDLE = "/home/" + "pcalnon"
PRAGMA = "home-path-literal: allow"
base = json.loads(_p16_read(os.path.join(D, "home_path_literal_baseline.json")))["files"]
over = []
scoped = 0
for line in _p16_lines(os.path.join(D, "freeze_namestatus.txt")):
    st, p = line.rstrip("\n").split("\t", 1)
    parts = p.split("/")
    if not (len(parts) > 1 and parts[0] in ("util", "scripts", ".github") and p.endswith((".bash", ".sh", ".py", ".yml"))):
        continue
    scoped += 1
    s = _p16_read(os.path.join(D, "changed", p), encoding="utf-8", errors="replace").split("\n")
    n = sum(1 for l in s if NEEDLE in l and PRAGMA not in l)
    allowed = base.get(p, 0)
    if n > allowed:
        over.append((p, n, allowed, st))
print("changed files in G-PATH scope:", scoped)
print("over their baseline:", len(over))
tot = 0
for p, n, a, st in sorted(over):
    tot += n
    print(f"  {st} {p}: {n} literal lines; baseline allows {a}")
print("total literal lines over baseline:", tot)
