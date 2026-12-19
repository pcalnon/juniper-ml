# Archived 2026-11-06: Phase 16 review, round 28, Lane 16P-R28A (replay and re-derivation of round 27's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o archived twice, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'show_new.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R28A: locate each EXACT block's new lines in the frozen (c5e1a1bb) files and print them, with one line of
context on each side, as the archived show tool does (leading spaces as a count, widths).
Usage: python3 show_new.py <spec> <c5e1 dir> [block numbers...]
"""

import sys
from pathlib import Path

NAMES = {
    "LEDGER": "ledger.md", "H_1025": "h1025.md", "H_PARENT": "parent.md", "PR_DRAFT": "prbody.md",
    "ARCHIVE_RUNS": "archive.md", "H_R25RP": "r25rp.md", "H_R25F": "r25f.md", "H_R26RP": "r26rp.md",
}


def parse(path):
    blocks, cur = [], None
    for line in Path(path).read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@ "):
            cur = {"head": line[3:].split(), "body": []}
            blocks.append(cur)
        elif cur is not None:
            cur["body"].append(line)
    return blocks


def main():
    blocks = parse(sys.argv[1])
    d = Path(sys.argv[2])
    want = {int(x) for x in sys.argv[3:]}
    for k, blk in enumerate(blocks, 1):
        if want and k not in want:
            continue
        const = blk["head"][1]
        new, side = [], None
        for ln in blk["body"]:
            if ln == ">>>":
                side = "n"
            elif ln == "<<<":
                side = "o"
            elif side == "n" and not ln.startswith("{{+ "):
                new.append(ln)
        while new and new[-1] == "":
            new.pop()
        lines = (d / NAMES[const]).read_text(encoding="utf-8").split("\n")
        hits = [i for i in range(len(lines) - len(new) + 1) if lines[i:i + len(new)] == new]
        print(f"[{k}] {const}: new lines found at {[h + 1 for h in hits]} ({len(new)} lines)")
        if len(hits) != 1:
            continue
        a = hits[0] + 1
        b = a + len(new) - 1
        for n in range(max(1, a - 1), min(len(lines), b + 1) + 1):
            s = lines[n - 1]
            ind = len(s) - len(s.lstrip(" "))
            mark = " " if a <= n <= b else "."
            print(f"{mark}{n:6d} [{ind:2d}] ({len(s):3d}) {s.lstrip(' ')}")
        print("------")


if __name__ == "__main__":
    main()
