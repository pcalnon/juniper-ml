# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/compile_and_prescreen.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33A (probes fork): compile each of round 32's 150 archived ``.py`` files in memory (``compile()``, no
``.pyc`` written) and run the archived CodeQL prescreen (a copy in ``ext/prescreen.py``) on all of them. Usage, from
this fork's scratch directory:
    TMPDIR=<repo tmp> python3 -B compile_and_prescreen.py
"""

import subprocess  # nosec B404 - runs a copied repository script with fixed argv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARCH = HERE / "arch36/util/ad-hoc"


def main():
    files = sorted(ARCH.glob("2026-11-09_phase16_r32_*.py"))
    bad = []
    for f in files:
        try:
            compile(f.read_text(encoding="utf-8"), str(f), "exec")
        except SyntaxError as e:
            bad.append((f.name, str(e)))
    print(f"compiled {len(files)} files; failures {len(bad)}: {bad}")
    r = subprocess.run([sys.executable, "-B", str(HERE / "ext/prescreen.py"), *map(str, files)], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    out = r.stdout.strip().splitlines()
    print(f"prescreen exit {r.returncode}; {len(out)} line(s); last: {out[-1] if out else '(none)'}")
    for ln in out[:-1]:
        print("  ", ln[:200])
    if r.stderr.strip():
        print("stderr:", r.stderr.strip()[:500])


if __name__ == "__main__":
    main()
