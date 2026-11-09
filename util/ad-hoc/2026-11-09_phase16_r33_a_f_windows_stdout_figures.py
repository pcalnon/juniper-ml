# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_windows/stdout_figures.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33A windows fork: do r32_build_stdout.txt's per-block figures match the built spec?

For each GROW / SUBLINES line the builder printed ("N -> M lines, widest W, last X"), compares N, M, W and X with the
spec block's old and new lines (scratch copy of r32_spec.txt), in block order.

Usage (from the lane's f_windows directory): python3 -B stdout_figures.py
"""

import importlib.util
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("cw", HERE / "check_windows.py")
cw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cw)


def main():
    blocks = [b for b in cw.parse_spec()]
    rows = []
    for line in cw.STDOUT.read_text(encoding="utf-8").split("\n"):
        m = re.match(r"(\S+)\s+GROW (\d+)-(\d+) \(asked \d+\): (\d+) -> (\d+) lines, widest (\d+), last (\d+)", line)
        if m:
            rows.append(("GROW", m[1], int(m[4]), int(m[5]), int(m[6]), int(m[7])))
            continue
        m = re.match(r"(\S+)\s+SUBLINES (\d+)-(\d+): (\d+) -> (\d+) lines, widest (\d+)", line)
        if m:
            rows.append(("SUBLINES", m[1], int(m[4]), int(m[5]), int(m[6]), None))
            continue
        m = re.match(r"(\S+)\s+EXACT \(copied\)", line)
        if m:
            rows.append(("EXACT", m[1], None, None, None, None))
    bad = 0
    for (kind, const, n, mm, w, x), b in zip(rows, blocks):
        if kind == "EXACT":
            continue
        got = (len(b["old"]), len(b["new"]), max(map(len, b["new"])), len(b["new"][-1]))
        want = (n, mm, w, x if x is not None else got[3])
        if got != want:
            bad += 1
            print(f"MISMATCH {kind} {const}: printed {want}, spec {got}")
    print(f"{len(rows)} printed rows, {len(blocks)} spec blocks, mismatches {bad}")


if __name__ == "__main__":
    main()
