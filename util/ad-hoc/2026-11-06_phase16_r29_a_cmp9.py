#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'cmp9.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Re-check the nine unrecognised excluded files of round 28's lane archive byte for byte against their sources, and
the lane archive's two full outputs and printed summaries."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
WT = HERE.parents[2]
A = WT / "tmp/phase16-round28/lane16PR28A"
pairs = [
    ("build27/tmp/phase16-round19/o/r19_wrap_items.py", "tmp/phase16-round19/o/r19_wrap_items.py"),
    ("build27/tmp/phase16-round19/o/r19_wrap_spans.py", "tmp/phase16-round19/o/r19_wrap_spans.py"),
    ("testroot/tmp/phase16-round22/o/r22_spec_build.py", "tmp/phase16-round22/o/r22_spec_build.py"),
    ("testroot/tmp/phase16-round26/o/r26_spec_build.py", "tmp/phase16-round26/o/r26_spec_build.py"),
    ("testroot_mut/tmp/phase16-round22/o/r22_spec_build.py", "tmp/phase16-round22/o/r22_spec_build.py"),
    ("testroot_mut/tmp/phase16-round26/o/r26_spec_build.py", "tmp/phase16-round26/o/r26_spec_build.py"),
    ("preg5/util/ad-hoc/2026-11-04_phase16_r27_a_cites.py", "tmp/phase16-round27/orch/pre_codeql/2026-11-04_phase16_r27_a_cites.py"),
    ("preg5/util/ad-hoc/2026-11-04_phase16_r27_a_reflogs.py", "tmp/phase16-round27/orch/pre_codeql/2026-11-04_phase16_r27_a_reflogs.py"),
    ("preg5/util/ad-hoc/2026-11-04_phase16_r27_b_q01_reflogs.py", "tmp/phase16-round27/orch/pre_codeql/2026-11-04_phase16_r27_b_q01_reflogs.py"),
]
for a, b in pairs:
    print(("COPY " if (A / a).read_bytes() == (WT / b).read_bytes() else "DIFF ") + a)
r = WT / "tmp/phase16-round28"
print("lane archive full outputs identical:", (r / "r28_archive_dryrun.txt").read_bytes() == (r / "r28_archive_run.txt").read_bytes())
for n in ("r28_archive_dryrun_stdout.txt", "r28_archive_run_stdout.txt"):
    t = (r / "o" / n).read_text(encoding="utf-8").splitlines()
    print(n, "| first:", t[0][:100], "| last:", t[-1])
