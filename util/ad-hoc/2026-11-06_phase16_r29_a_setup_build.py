#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'setup_build.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lay out a scratch build root for round 28's build: c5e1a1bb's nine files (from my pristine c5e1/ copies), round 28's
orch inputs and round 19's two wrap tools, copied (never linked) from the worktree's tmp/ (read-only there).

    python3 setup_build.py <scratch root> [<tools root>]

The archived generator, builder, wrap_q and build_pass are extracted by `git show` separately into <scratch root>.
"""
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WT = HERE.parents[2]  # .../distributed-giggling-clarke
root = Path(sys.argv[1]).resolve()
src9 = HERE / "c5e1"
for p in sorted(src9.rglob("*")):
    if p.is_file():
        q = root / p.relative_to(src9)
        q.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, q)
        print("c5e1", p.relative_to(src9))
orch_in = ["r28_src_h1025.txt", "r28_src_ledger.txt", "r28_src_parent.txt", "r28_src_rest.txt", "r28_record_src.txt",
           "r28_archive_src.txt", "template_head.txt", "template_tail.txt", "template_doc_src.txt", "template_mid_consts.txt"]
for name in orch_in:
    s = WT / "tmp/phase16-round28/orch" / name
    d = root / "tmp/phase16-round28/orch" / name
    d.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(s, d)
    print("orch", name)
for name in ("r19_wrap_items.py", "r19_wrap_spans.py"):
    s = WT / "tmp/phase16-round19/o" / name
    d = root / "tmp/phase16-round19/o" / name
    d.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(s, d)
    print("r19", name)
