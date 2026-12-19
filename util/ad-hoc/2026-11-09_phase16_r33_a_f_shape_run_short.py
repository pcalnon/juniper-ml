# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_shape/run_short.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run short_lines.py over each Markdown file round 32 changed, limited to its added lines and the line before each
added range (a seam), with the file's own default width (Lane 16P-R33A, shape fork, item 7).

Usage: python3 -B run_short.py <added_ranges_md.txt> <root of 36ef1019's copies>
"""

import subprocess  # nosec B404 - runs this directory's own script with fixed argv
import sys
from pathlib import Path

HERE = Path(__file__).parent
WIDTH = {"HANDOFF_2026-10-03_canopy-consolidated.md": 135}


def main():
    root = Path(sys.argv[2])
    for row in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
        path, ranges = row.split("\t")
        widened = []
        for r in ranges.split(","):
            a, _, b = r.partition("-")
            widened.append(f"{max(1, int(a) - 1)}-{b or a}")
        w = WIDTH.get(Path(path).name, 118)
        argv = [sys.executable, "-B", str(HERE / "short_lines.py"), "--width", str(w), "--only", ",".join(widened), str(root / path)]
        r = subprocess.run(argv, capture_output=True, text=True, check=False)  # nosec B603 - fixed argv, no shell
        print(r.stdout.replace(str(root) + "/", ""), end="")
        if r.stderr:
            print("STDERR", r.stderr)


if __name__ == "__main__":
    main()
