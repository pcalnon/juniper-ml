#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'cmp_build.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compare a scratch build's outputs with round 28's kept outputs and the frozen pass, byte for byte.

    python3 cmp_build.py <scratch build root> <its stdout file>
"""
import difflib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WT = HERE.parents[2]
root = Path(sys.argv[1]).resolve()
stdout = Path(sys.argv[2]).resolve()
ORCH = "tmp/phase16-round28/orch"
pairs = [(root / ORCH / n, WT / ORCH / n) for n in (
    "r28_spec_src.txt", "r28_spec.txt", "pass_r28_template.py.txt", "r28_record_src_filled.txt", "r28_record_wrapped.txt",
    "r28_archive_src_filled.txt", "r28_archive_wrapped.txt", "template_doc_filled.txt", "template_doc_wrapped.txt")]
pairs.append((stdout, WT / ORCH / "r28_build_stdout.txt"))
pairs.append((root / "util/ad-hoc/2026-11-06_phase16_ledger_round28_corrections.py", HERE / "pass_r28.py"))
for a, b in pairs:
    da, db = a.read_bytes(), b.read_bytes()
    print(f"{'IDENTICAL' if da == db else 'DIFFER   '} {len(da):>7} {len(db):>7} {b.name}")
    if da != db:
        la, lb = da.decode().splitlines(), db.decode().splitlines()
        for k, d in enumerate(difflib.unified_diff(lb, la, "kept", "scratch", n=0, lineterm="")):
            if k > 12:
                print("    ...")
                break
            print("    " + d[:220])
