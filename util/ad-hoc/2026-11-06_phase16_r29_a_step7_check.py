#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'step7_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Check h1025's step 7 chain: the archived wrap_q --paras of r28_step7_src.txt against r28_step7_wrapped.txt, the
joined form against r28_step7_joined.txt, and r28_src_h1025_pre.txt with @@STEP7@@ filled against r28_src_h1025.txt.
Also check greedy tightness at 118 with continuation indent 3.
"""
import difflib
import subprocess  # nosec B404
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WT = HERE.parents[2]
ORCH = WT / "tmp/phase16-round28/orch"
WRAPQ = HERE / "build/tmp/phase16-round28/o/r28_wrap_q.py"  # 2c433c1b's archived copy, beside the archived builder
r = subprocess.run([sys.executable, "-B", str(WRAPQ), "--paras", str(ORCH / "r28_step7_src.txt"), "118"],
                   capture_output=True, text=True, check=False)  # nosec B603
print("wrap_q exit", r.returncode, "stderr:", r.stderr.strip())
kept_wrapped = (ORCH / "r28_step7_wrapped.txt").read_text(encoding="utf-8")
print("wrapped equal:", r.stdout == kept_wrapped)
joined = kept_wrapped.rstrip("\n").replace("\n", "\\n")
kept_joined = (ORCH / "r28_step7_joined.txt").read_text(encoding="utf-8")
print("joined equal (no newline):", joined == kept_joined, "| with trailing newline:", joined + "\n" == kept_joined,
      "| kept ends with newline:", kept_joined.endswith("\n"))
pre = (ORCH / "r28_src_h1025_pre.txt").read_text(encoding="utf-8")
post = (ORCH / "r28_src_h1025.txt").read_text(encoding="utf-8")
print("@@STEP7@@ count in pre:", pre.count("@@STEP7@@"))
filled = pre.replace("@@STEP7@@", kept_joined.rstrip("\n"))
print("pre filled == r28_src_h1025.txt:", filled == post)
if filled != post:
    for d in difflib.unified_diff(post.split("\n"), filled.split("\n"), n=0, lineterm=""):
        print("   ", d[:200])
# Any other difference between pre and post outside the step-7 place?
a, b = pre.split("@@STEP7@@")
print("post starts with pre's head:", post.startswith(a), "| ends with pre's tail:", post.endswith(b))
# Greedy tightness: no line's successor's first token fits on it.
lines = kept_wrapped.rstrip("\n").split("\n")
for k in range(len(lines) - 1):
    nxt_tok = lines[k + 1].strip().split(" ")[0]
    if len(lines[k]) + 1 + len(nxt_tok) <= 118:
        print(f"NOT TIGHT: line {k + 1} ({len(lines[k])}) could take {nxt_tok!r}")
print("lengths:", [len(x) for x in lines], "indents:", [len(x) - len(x.lstrip(' ')) for x in lines])
