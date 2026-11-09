#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'pack_sim36.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Lane 16P-R33B probe: simulate util/ad-hoc/2026-09-24_push_phase9_signed_groups.py's pack() at a tree, from
`git diff --name-status <base> <tip>` and `git ls-tree -r -l <tip>`, and count the REST calls a full push makes
(push_signed_commit.main's default-branch read, branch-head read, read_back's ref, commit and one contents read per
added path; the push script's branch_head and parents_of per group; its final contents read per path).

Usage: python3 pack_sim36.py <name_status.txt> <lstree.txt> [max_bytes]
"""
import math
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
ns, lst = sys.argv[1:3]
max_bytes = int(sys.argv[3]) if len(sys.argv) > 3 else 250_000
files = [ln.rstrip("\n").split("\t")[1] for ln in _p16_lines(ns, encoding="utf-8") if ln.strip()]
size = {}
for ln in _p16_lines(lst, encoding="utf-8"):
    meta, path = ln.rstrip("\n").split("\t", 1)
    parts = meta.split()
    size[path] = int(parts[3])
rest = sorted(f for f in files if f != LEDGER)
groups, cur, s = [], [], 0
for f in rest:
    n = size[f]
    if cur and s + n > max_bytes:
        groups.append((cur, s))
        cur, s = [], 0
    cur.append(f)
    s += n
if cur:
    groups.append((cur, s))
if LEDGER in files:
    groups.append(([LEDGER], size[LEDGER]))
print("paths", len(files), "groups", len(groups))
print("largest non-ledger group bytes", max(g[1] for g in groups[:-1]))
print("ledger bytes", size[LEDGER], "base64", 4 * math.ceil(size[LEDGER] / 3))
over = [(i + 1, len(g), b) for i, (g, b) in enumerate(groups[:-1]) if b > max_bytes]
print("non-ledger groups over max (single big files)", over)
per_group_rest = 2 + 2 + 2  # psc default+head, read_back ref+commit, push branch_head+parents_of
rest_calls = len(groups) * per_group_rest + len(files) + 1  # + contents per path + initial branch_head
print("REST calls through the last group", rest_calls)
print("REST calls with the final blob check", rest_calls + len(files))
print("REST calls when the ledger group fails 5 times (no final check)",
      (len(groups) - 1) * per_group_rest + (len(files) - 1) + 1 + 5 * 3)
