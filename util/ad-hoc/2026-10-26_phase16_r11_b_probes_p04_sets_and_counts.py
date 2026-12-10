#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 11, Lane 16P-R11B (adversarial on round 10's changes: the removals under the retention ruling, the TMPDIR bound, the leg restart's command, the reaper check, O13 and the G-TMP step) (lane 'b').
# Its own probe, copied from the lane's scratch path 'probes/p04_sets_and_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R11B probe p04: set intersections of path lists, and G-TMP counts of two downloaded files.

Inputs (plain files written by earlier commands): pr2360_names.txt, gh_main_files.txt, branch_names.txt,
dl2360/main_test_claude_agent_guard.py.txt, dl2360/head2360_test_claude_agent_guard.py.txt.
Also prints the one G-TMP line of the 2026-10-10 Phase 12 round-4 pass and where it sits.
"""
import importlib.machinery
import importlib.util
import sys
import tarfile
from pathlib import Path

SCR = Path(__file__).resolve().parent.parent
DL = SCR / "dl2360"
loader = importlib.machinery.SourceFileLoader("gtmp2360", str(DL / "tmp_path_literal_check.py.txt"))
spec = importlib.util.spec_from_loader("gtmp2360", loader)
gtmp = importlib.util.module_from_spec(spec)
sys.modules["gtmp2360"] = gtmp
loader.exec_module(gtmp)


def lines(name):
    return {ln.strip() for ln in (SCR / name).read_text().splitlines() if ln.strip()}


pr = lines("pr2360_names.txt")
main = lines("gh_main_files.txt")
br = lines("branch_names.txt")
print("#2360 files:", len(pr), " main-since-f694a450 files:", len(main), " branch files:", len(br))
print("#2360 & main:", sorted(pr & main))
print("#2360 & branch:", sorted(pr & br))
print("main & branch:", sorted(main & br))
for nm in ("main_test_claude_agent_guard.py.txt", "head2360_test_claude_agent_guard.py.txt"):
    print(nm, "G-TMP lines:", len(gtmp.literal_lines((DL / nm).read_bytes())))
with tarfile.open(SCR / "t6a_scope.tar") as tf:
    data = tf.extractfile("util/ad-hoc/2026-10-10_phase12_ledger_round4_corrections.py").read()
    agd = tf.extractfile("tests/test_claude_agent_guard.py").read()
print("f694a450/6a098df8 tests/test_claude_agent_guard.py G-TMP lines:", len(gtmp.literal_lines(agd)))
src = data.decode("utf-8", "replace").split("\n")
for n, t in gtmp.literal_lines(data):
    print("phase12 round4 pass literal line", n, ":", t[:160])
    lo = max(0, n - 6)
    for i in range(lo, n + 1):
        print(f"   {i + 1}: {src[i][:140]}")
# top-level assignment names in that pass
import ast
tree = ast.parse("\n".join(src))
for node in tree.body:
    if isinstance(node, ast.Assign):
        print("  assign", [getattr(t, 'id', '?') for t in node.targets], node.lineno, node.end_lineno)
