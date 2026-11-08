# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30A (replay and re-derivation of round 29's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and one-off, and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f7/added_widths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Over a `git diff -U0` file: list every ADDED line over 512 characters (any file), over 118 in the ledger, h1025 or
the archive record, over 140 in the parent; and every added Markdown line (fences aside, tracked through each file's
post-image) with an odd count of backticks. Fence state is computed on the whole post-image of each .md file given in
<post-image dir> (paths relative to it), so a hunk inside a fence is judged correctly.

Usage: python3 -I added_widths.py <diff -U0 file> <post-image dir>
"""

import re
import sys
from pathlib import Path

LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
H1025 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md"
ARCH = "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md"
PARENT = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md"
LIMIT = {LEDGER: 118, H1025: 118, ARCH: 118, PARENT: 140}


def added(diff_path):
    path = None
    newno = 0
    for line in Path(diff_path).read_text(encoding="utf-8").split("\n"):
        if line.startswith("+++ "):
            path = line[6:] if line.startswith("+++ b/") else None
            continue
        if line.startswith("--- ") or line.startswith("diff --git"):
            continue
        m = re.match(r"@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", line)
        if m:
            newno = int(m.group(1))
            continue
        if line.startswith("+") and path:
            yield path, newno, line[1:]
            newno += 1


def fence_lines(text):
    """Return the set of 1-based line numbers inside (or on) a fence."""
    inside = set()
    fence = False
    for k, ln in enumerate(text.split("\n"), 1):
        if ln.lstrip().startswith("```"):
            inside.add(k)
            fence = not fence
            continue
        if fence:
            inside.add(k)
    return inside


def main():
    diff_path, post = sys.argv[1], Path(sys.argv[2])
    fences = {}
    n_added = 0
    over, odd = [], []
    for path, no, text in added(diff_path):
        n_added += 1
        lim = LIMIT.get(path, 512)
        if len(text) > 512 or len(text) > lim:
            over.append((path, no, len(text), lim))
        if path.endswith(".md"):
            if path not in fences:
                p = post / path
                fences[path] = fence_lines(p.read_text(encoding="utf-8")) if p.exists() else None
            fl = fences[path]
            if fl is None:
                print(f"NOTE no post-image for {path}")
                fl = set()
            if no not in fl and text.count("`") % 2:
                odd.append((path, no, text[:90]))
    print(f"added lines: {n_added}; over: {len(over)}; odd: {len(odd)}")
    for path, no, n, lim in over:
        print(f"OVER {path}:{no} {n} (limit {min(lim, 512) if n > 512 else lim})")
    for path, no, t in odd:
        print(f"ODD {path}:{no}: {t}")


if __name__ == "__main__":
    main()
