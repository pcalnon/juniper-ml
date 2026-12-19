# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/gtmp_run.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33A (probes fork): run #2360's G-TMP checker as at 0b256139 (a copy in ``ext/tmp_check_0b25.py``, its
baseline ``ext/tmp_baseline_0b25.json``) with ``--root arch36`` on round 32's 77 archived lane probes and, separately,
on its 73 lane-``o`` scripts, as they are at the freeze. Usage, from this fork's scratch directory:
    TMPDIR=<repo tmp> python3 -B gtmp_run.py
"""

import subprocess  # nosec B404 - runs a copied repository script with fixed argv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE / "arch36"


def run(label, names):
    argv = [sys.executable, "-B", str(HERE / "ext/tmp_check_0b25.py"), "--root", str(ROOT), "--baseline", str(HERE / "ext/tmp_baseline_0b25.json")]
    argv += [str(ROOT / "util/ad-hoc" / n) for n in names]
    r = subprocess.run(argv, capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    print(f"== {label}: {len(names)} files, exit {r.returncode}")
    for ln in r.stdout.splitlines():
        if ln.strip().startswith(("fix:", "A line", "A moved")):
            continue
        print("  ", ln[:170])


def main():
    names = sorted(p.name for p in (ROOT / "util/ad-hoc").glob("*.py"))
    run("lane a and b", [n for n in names if "_r32_a_" in n or "_r32_b_" in n])
    run("lane o", [n for n in names if "_r32_o_" in n])


if __name__ == "__main__":
    main()
