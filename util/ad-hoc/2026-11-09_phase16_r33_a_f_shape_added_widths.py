# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_shape/added_widths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Widths and backtick parity of every line round 32 added (Lane 16P-R33A, shape fork, item 7).

Reads ``git diff 1067347f 36ef1019`` (saved to a file) and, for each added line with its line number in the new
file, reports:
- OVER512: any added line over 512 characters, in any path;
- OVER118: an added line over 118 in the ledger, h1025 or the archive record;
- ODD: an added Markdown line, fences aside, with an odd count of backticks (fence state is tracked over the new
  file's text, read from the extracted copy at 36ef1019 when given, else over the hunks only).
Also prints a per-path count of added lines and the widest.

Usage: python3 -B added_widths.py <diff file> <dir holding 36ef1019's files at their paths>
"""

import re
import sys
from pathlib import Path

HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")
W118 = (
    "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
)


def parse(diff_text):
    added, path, n = {}, None, 0
    for line in diff_text.split("\n"):
        if line.startswith("diff --git "):
            path = None
            continue
        if line.startswith("+++ "):
            path = line[6:] if line.startswith("+++ b/") else None
            if path:
                added.setdefault(path, [])
            continue
        if line.startswith("--- "):
            continue
        m = HUNK.match(line)
        if m:
            n = int(m.group(1))
            continue
        if path is None:
            continue
        if line.startswith("+"):
            added[path].append((n, line[1:]))
            n += 1
        elif line.startswith(" "):
            n += 1
        elif line.startswith("-") or line.startswith("\\"):
            pass
    return added


def fenced_lines(text):
    """Line numbers (1-based) that are fences or inside fences."""
    out, fence = set(), False
    for i, ln in enumerate(text.split("\n"), 1):
        b = ln.lstrip(" ")
        while b.startswith(">"):
            b = b[1:].lstrip(" ")
        if b.startswith("```") or b.startswith("~~~"):
            out.add(i)
            fence = not fence
            continue
        if fence:
            out.add(i)
    return out


def main():
    diff = Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace")
    root = Path(sys.argv[2])
    added = parse(diff)
    tot = 0
    for path in sorted(added):
        rows = added[path]
        tot += len(rows)
        widest = max((len(t) for _n, t in rows), default=0)
        print(f"PATH {len(rows):6d} added, widest {widest:5d}  {path}")
    for path in sorted(added):
        rows = added[path]
        fenced = set()
        if path.endswith(".md"):
            f = root / path
            if f.exists():
                fenced = fenced_lines(f.read_text(encoding="utf-8"))
            else:
                print(f"NOCOPY {path}")
        for n, t in rows:
            if len(t) > 512:
                print(f"OVER512 {path}:{n} {len(t)}")
            if path in W118 and len(t) > 118:
                print(f"OVER118 {path}:{n} {len(t)}")
            if path.endswith(".md") and n not in fenced and t.count("`") % 2:
                print(f"ODD {path}:{n} {t.count('`')} backticks: {t[:100]!r}")
    print(f"TOTAL added lines {tot} in {len(added)} paths")


if __name__ == "__main__":
    main()
