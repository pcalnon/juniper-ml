#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 26, Lane 16P-R26B (adversarial on round 25's changes: O13's ruling, a restarted leg's start and copy, the restart recipe, the classes and their greps, #2360's step, item 35, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p14_g5_markers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R26B probe p14: count G5 marker lines in the archived util/ad-hoc .py files at 1956d8d9.

Reads adhoc_py_specs.txt and adhoc_py_batch.bin (`git cat-file --batch` of every util/ad-hoc/*.py at 1956d8d9).
A tool marker is the rewrite tool's MARKER line as the file's first line, or its second after a shebang (the tool
inserts it there), optionally after the archiver's header lines; a hand marker is a comment line in the file's first
eight lines that starts "# Edited " and contains "by hand for gate G5". Also lists files that hold the tool's marker
text elsewhere (quoted, not as a marker), and the home-directory literal lines left (G5's needle) in archived probes."""
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
TOOL = "# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py:"
NEEDLE = "/home/" + "pcalnon"


def files():
    specs = [ln.strip() for ln in (D / "adhoc_py_specs.txt").read_text(encoding="utf-8").splitlines() if ln.strip()]
    data = (D / "adhoc_py_batch.bin").read_bytes()
    pos = 0
    for spec in specs:
        nl = data.index(b"\n", pos)
        size = int(data[pos:nl].split()[2])
        body = data[nl + 1: nl + 1 + size]
        pos = nl + 1 + size + 1
        yield spec.split(":", 1)[1], body.decode("utf-8", "replace")


def main():
    tool, hand, quoted, both = [], [], [], []
    for path, text in files():
        lines = text.split("\n")
        head = lines[:8]
        is_tool = any(ln.startswith(TOOL) for ln in head)
        is_hand = any(ln.startswith("# Edited ") and "by hand for gate G5" in ln for ln in head)
        if is_tool and is_hand:
            both.append(path)
        elif is_tool:
            tool.append(path)
        elif is_hand:
            hand.append(path)
        elif TOOL in text:
            quoted.append(path)
    print(f"tool-marker files: {len(tool)}; hand-marker files: {len(hand)}; both: {len(both)}; tool text quoted elsewhere: {len(quoted)}")
    for p in hand:
        print(f"  hand: {p}")
    for p in both:
        print(f"  both: {p}")
    for p in quoted:
        print(f"  quoted: {p}")
    by_round = {}
    for p in tool:
        name = p.rsplit("/", 1)[-1]
        key = name[:10] + (" " + name.split("_")[2] if "_phase16_r" in name else " 2026-10-10" if "phase12" in name else "")
        by_round[key] = by_round.get(key, 0) + 1
    for k in sorted(by_round):
        print(f"  tool {k}: {by_round[k]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
