# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/g5_reverse_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33A (probes fork): run the archived G5 tool's ``--reverse`` (a copy in ``ext/g5_rewrite.py``) on each of
the eight G5-rewritten round-32 probes as they are at the freeze (``arch36/``), compare its stdout byte for byte with
round 32's before copy (``tmp/phase16-round32/g5_before/``), and run the tool's ``--self-test``. Writes nothing but
stdout. Usage, from this fork's scratch directory:
    python3 -B g5_reverse_check.py
"""

import subprocess  # nosec B404 - runs a copied repository script with fixed argv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE / "ext/g5_rewrite.py"
ARCH = HERE / "arch36/util/ad-hoc"
BEFORE = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round32/g5_before"


def main():
    same = 0
    names = sorted(p.name for p in BEFORE.glob("*.py"))
    for name in names:
        r = subprocess.run([sys.executable, "-B", str(TOOL), "--reverse", str(ARCH / name)], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
        ok = r.returncode == 0 and r.stdout == (BEFORE / name).read_text(encoding="utf-8")
        same += ok
        print(f"{'SAME' if ok else 'DIFF'}  {name}  exit={r.returncode}")
    print(f"TOTAL {same} of {len(names)} reverse to their pre-rewrite copies")
    r = subprocess.run([sys.executable, "-B", str(TOOL), "--self-test"], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    print("self-test:", (r.stdout.strip().splitlines() or ["(no output)"])[-1], "exit", r.returncode)


if __name__ == "__main__":
    main()
