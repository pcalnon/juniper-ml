#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkA1/a1_cmp_build.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork A1 of Lane 16P-R34A: compare a scratch build of round 34's pre-launch pass with the kept outputs.

usage: a1_cmp_build.py <build root> <captured stdout of the build>

Compares, byte for byte, each file the build writes under <build root>/tmp/phase16-round34/orch/ with the worktree's
kept copy in tmp/phase16-round34/orch/ (the last gate run's), the captured stdout with the kept
r34_pre_build_stdout.txt, and the pass the build wrote with 1e5ac104's (the lane's ref_1e5a/). For a file that
differs, prints a unified diff's changed lines, each cut to 300 characters.
"""
import difflib
import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LANE = HERE.parent
WT = LANE.parent.parent.parent
ORCH = "tmp/phase16-round34/orch"
PASS = "util/ad-hoc/2026-11-13_phase16_ledger_round34_prelaunch_corrections.py"
OUTPUTS = [
    "r34_pre_src_h1025_filled.txt",
    "r34_pre_src_ledger_filled.txt",
    "r34_pre_src_rest_filled.txt",
    "r34_pre_spec_src.txt",
    "r34_pre_spec.txt",
    "r34_pre_record_src_tmpl.txt",
    "r34_pre_record_src_filled.txt",
    "r34_pre_record_wrapped.txt",
    "r34_pre_doc_src_filled.txt",
    "r34_pre_doc_wrapped.txt",
    "pass_r34_pre_template.py.txt",
]


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()[:16]


def show_diff(a: bytes, b: bytes, la: str, lb: str, limit: int = 60) -> None:
    al = a.decode("utf-8").split("\n")
    bl = b.decode("utf-8").split("\n")
    n = 0
    for ln in difflib.unified_diff(al, bl, la, lb, lineterm="", n=0):
        print("    " + ln[:300])
        n += 1
        if n >= limit:
            print("    … (cut)")
            break


def cmp(mine: Path, kept: Path, label: str) -> bool:
    a, b = mine.read_bytes(), kept.read_bytes()
    same = a == b
    print(f"{'EQUAL ' if same else 'DIFFER'} {label}: mine {len(a)} {sha(a)} kept {len(b)} {sha(b)}")
    if not same:
        show_diff(b, a, "kept", "mine")
    return same


def main() -> int:
    root = Path(sys.argv[1]).resolve()
    out = Path(sys.argv[2]).resolve()
    ok = True
    for name in OUTPUTS:
        ok &= cmp(root / ORCH / name, WT / ORCH / name, name)
    ok &= cmp(out, WT / ORCH / "r34_pre_build_stdout.txt", "build stdout vs r34_pre_build_stdout.txt")
    ok &= cmp(root / PASS, LANE / "ref_1e5a" / PASS, "the pass vs 1e5ac104's")
    print("ALL EQUAL" if ok else "SOME DIFFER")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
