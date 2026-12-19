#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 5, Lane 16P-R5A (replay and re-derivation of round 4's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p14_fixrun.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Re-run the freeze's CodeQL fixer, --round r4, on round 4's probes as archived before the fixer ran, and compare.

Builds RUN/util/ad-hoc/ with the freeze's fixer and prescreen, the freeze's copies of the round-4 probes the fixer did
not touch (the hand-edited p10 among them, so no marker is ever whole here), and the two it did, rebuilt from their
lane sources under the archiver's header. Then runs the fixer (--check, then for real) with TMPDIR=RUN/tmp and
compares every round-4 file with the freeze byte for byte.

Usage: p14_fixrun.py FREEZE_ADHOC RUN_DIR LANE_B_DIR
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

FIXER = "2026-10-24_phase16_probes_codeql_fixes.py"
PRESCREEN = "2026-10-05_codeql_python_prescreen.py"
REBUILD = {"2026-10-25_phase16_r4_b_p01_cited_freezes.py": "p01_cited_freezes.py",
           "2026-10-25_phase16_r4_b_p16_g5_forms.py": "p16_g5_forms.py"}
LABEL_B = "Lane 16P-R4B (adversarial on round 3's changes, the provenance refs and the landing)"


def header(rel):
    return (f"# Archived 2026-10-25: Phase 16 review, round 4, {LABEL_B} (lane 'b').\n"
            f"# Its own probe, copied from the lane's tmpfs scratch path '{rel}'; content unchanged below this header.\n"
            "# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.\n")


def main():
    freeze, run, lane_b = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    ad = run / "util" / "ad-hoc"
    if ad.exists():
        shutil.rmtree(ad)
    ad.mkdir(parents=True)
    (run / "tmp").mkdir(exist_ok=True)
    for name in (FIXER, PRESCREEN):
        shutil.copy2(freeze / name, ad / name)
    r4 = sorted(p.name for p in freeze.glob("2026-10-25_phase16_r4_*.py"))
    for name in r4:
        if name in REBUILD:
            src = (lane_b / REBUILD[name]).read_text(encoding="utf-8")
            body, shebang = src, ""
            if body.startswith("#!"):
                first, _, body = body.partition("\n")
                shebang = first + "\n"
            (ad / name).write_text(shebang + header(REBUILD[name]) + body, encoding="utf-8")
        else:
            shutil.copy2(freeze / name, ad / name)
    env = dict(os.environ, TMPDIR=str(run / "tmp"))
    for extra in (["--check"], []):
        r = subprocess.run([sys.executable, "-I", "-B", str(ad / FIXER), "--round", "r4", *extra], capture_output=True, text=True, env=env, cwd=run)
        print(f"fixer --round r4 {' '.join(extra)} -> exit {r.returncode}: {r.stdout.strip()} {r.stderr.strip()[:300]}")
    same = diff = 0
    for name in r4:
        if (ad / name).read_bytes() == (freeze / name).read_bytes():
            same += 1
        else:
            diff += 1
            print("DIFFERS", name)
    print(f"round-4 files equal to the freeze: {same} of {len(r4)}; differing {diff}")


if __name__ == "__main__":
    main()
