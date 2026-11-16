#!/usr/bin/env python3
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36B (adversarial on round 36's pre-launch pass and round 35's changes where they stand at b35c3e5e: the slip's paragraph, the gates clause, what was recorded and dropped, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing resume, the precedent and the budget, the recipe, the G5 account, C6 and O13, what lands next, whether round 35 got answered, and its record) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p01_fc_archive_verify.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R36B probe 01: verify the check fork's eleven probes' by-hand archive at round 35.

For each tmp/phase16-round35/orch/fork_check/fc_*.py source, compare:
  - its body sha256 with the pre-fix archived copy's body (pre_codeql_fc/, below the first three lines);
  - the pre-fix archived copy with the blob at f89a60a2 and b35c3e5e (read from files extracted by git show
    into this scratch's x_fc_f89a/ directory beforehand);
and report which differ, and the header lines' lengths.  Prints names, lengths, short hashes only.
"""
import hashlib
import sys
from pathlib import Path

WT = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
R35 = WT / "tmp/phase16-round35/orch"
SCR = WT / "tmp/phase16-round36/lane16PR36B"


def sha(b):
    return hashlib.sha256(b).hexdigest()[:16]


def main():
    srcs = sorted((R35 / "fork_check").glob("fc_*.py"))
    print(f"sources: {len(srcs)}")
    for s in srcs:
        name = f"2026-11-15_phase16_r35_o_r35_{s.name}"
        pre = R35 / "pre_codeql_fc" / name
        frz = SCR / "x_fc_f89a" / name
        sb = s.read_bytes()
        pb = pre.read_bytes()
        plines = pb.split(b"\n")
        body = b"\n".join(plines[3:])
        hdr = [len(x) for x in plines[:3]]
        fb = frz.read_bytes() if frz.exists() else None
        same_frz = (fb == pb) if fb is not None else None
        print(f"{s.name}: hdr {hdr}; src {sha(sb)} body {sha(body)} eq={sha(sb) == sha(body)}; frozen==prefix copy: {same_frz}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
