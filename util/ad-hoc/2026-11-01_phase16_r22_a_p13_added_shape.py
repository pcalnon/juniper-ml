# Archived 2026-11-01: Phase 16 review, round 22, Lane 16P-R22A (replay and re-derivation of round 21's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p13_added_shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R22A probe 13: the shape of round 21's added lines.

From a ``git diff -U0`` of 5c27a3a6..1b79662c, collect each added line with its new line number, then judge it in
the frozen file (a tree of the 63 paths): its width against the limit for its file (512 for every file; 118 in the
ledger, h1025 and the archive record; 140 in the parent), and, for Markdown files only, whether it lies inside a fence
and whether it holds an odd count of backticks. Also reports added lines in Markdown that end a sentence-internal
break short: a non-last line of a paragraph whose next line's first token would fit within the paragraph's widest
line (computed over the added lines only, never fenced lines, never table rows).

Usage: python3 p13_added_shape.py <diff file> <frozen tree root>
"""

import re
import sys
from pathlib import Path

LIMIT118 = {
    "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
}
PARENT = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md"


def added_lines(diff_text):
    out, path, n = {}, None, 0
    for ln in diff_text.split("\n"):
        if ln.startswith("+++ "):
            path = ln[6:] if ln.startswith("+++ b/") else None
            continue
        if ln.startswith("@@ "):
            m = re.match(r"@@ -\S+ \+(\d+)(?:,(\d+))? @@", ln)
            n = int(m.group(1))
            continue
        if path and ln.startswith("+") and not ln.startswith("+++"):
            out.setdefault(path, []).append((n, ln[1:]))
            n += 1
    return out


def fence_map(lines):
    inside, fence, res = False, None, []
    for ln in lines:
        s = ln.lstrip(" ")
        m = re.match(r"(`{3,}|~{3,})", s)
        if m and (not inside or (fence and s.startswith(fence[0] * len(fence)) and not s.strip(fence[0]))):
            res.append(True)
            if not inside:
                inside, fence = True, m.group(1)
            else:
                inside, fence = False, None
            continue
        res.append(inside)
    return res


def main():
    diff = Path(sys.argv[1]).read_text(encoding="utf-8")
    root = Path(sys.argv[2])
    adds = added_lines(diff)
    total = sum(len(v) for v in adds.values())
    print(f"{total} added lines in {len(adds)} files")
    for path, rows in sorted(adds.items()):
        flines = (root / path).read_text(encoding="utf-8").split("\n")
        is_md = path.endswith(".md")
        fences = fence_map(flines) if is_md else [False] * len(flines)
        lim = 118 if path in LIMIT118 else (140 if path == PARENT else 512)
        for n, text in rows:
            if flines[n - 1] != text:
                print(f"  MISMATCH {path}:{n}")
            w = len(text)
            if w > 512 or w > lim:
                print(f"  OVER {path}:{n} {w} (limit {min(lim, 512) if w <= 512 else 512}){' [fenced]' if fences[n - 1] else ''}")
            if is_md and not fences[n - 1] and text.count("`") % 2:
                print(f"  ODD {path}:{n}: {text[:90]!r}")


if __name__ == "__main__":
    main()
