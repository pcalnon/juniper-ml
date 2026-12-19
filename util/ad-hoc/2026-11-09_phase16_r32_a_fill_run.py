# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'fill_run.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run the archived fill tool in <fillroot> with the KEY=value argv saved by fill_check.py setup (Lane 16P-R32A).

Usage: python3 -B fill_run.py <fillroot>
"""

import json
import subprocess  # nosec B404 - runs a scratch copy of the archived fill tool with fixed argv
import sys
from pathlib import Path


def main():
    root = Path(sys.argv[1]).resolve()
    argv = json.loads((root / "argv.json").read_text(encoding="utf-8"))
    r = subprocess.run([sys.executable, "-B", "tmp/phase16-round31/o/r31_fill_facts.py", *argv], cwd=root, capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    print("exit", r.returncode)
    print(r.stdout.strip())
    print(r.stderr.strip())


if __name__ == "__main__":
    main()
