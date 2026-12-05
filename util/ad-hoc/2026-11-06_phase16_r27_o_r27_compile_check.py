# Archived 2026-11-06: Phase 16 review, round 27, The orchestrator of round 27 (its round-27 common brief and lane launches, its report and lane archives with their excludes, its re-derivation of round 27's findings, of the owner's answers in other sessions, of the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its word diff of the spec's blocks, its width gate and compile check, its building of the round-27 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r27_compile_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compile each named Python file with ``py_compile``, writing every ``.pyc`` under ``tmp/phase16-round27/pyc/`` by
``cfile=`` so that nothing lands in ``util/ad-hoc/__pycache__/`` (the round-22 handoff's trap), and print how many
compiled and any that did not. Usage, from the juniper-ml worktree root:
    python3 tmp/phase16-round27/o/r27_compile_check.py <glob> [<glob> ...]
"""

import py_compile
import sys
from pathlib import Path

OUT = Path("tmp/phase16-round27/pyc")


def main():
    files = sorted({p for g in sys.argv[1:] for p in Path(".").glob(g)})
    OUT.mkdir(parents=True, exist_ok=True)
    bad = []
    for p in files:
        try:
            py_compile.compile(str(p), cfile=str(OUT / (p.stem + ".pyc")), doraise=True)
        except py_compile.PyCompileError as exc:
            bad.append(f"{p}: {exc.msg.strip()[:160]}")
    print(f"{len(files) - len(bad)} of {len(files)} compiled")
    for line in bad:
        print("  FAIL", line)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
