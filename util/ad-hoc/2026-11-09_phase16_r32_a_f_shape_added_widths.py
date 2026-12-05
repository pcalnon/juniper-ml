# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_shape/added_widths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Widths and backtick parity of the lines round 31 added (Lane 16P-R32A fork, item 7 (2)).

Usage: python3 -B added_widths.py <git diff -U0 file> <frozen tree root>

Parses a zero-context unified diff, maps each '+' line to its line number in the new file, and reports:
  OVER512   every added line over 512 characters (any file);
  OVER118   every added line over 118 characters in the ledger, h1025 and the archive record;
  ODD       every added Markdown line, outside fenced code blocks (judged on the new file), with an odd count of
            backticks;
plus, per file, the count of added lines and the widest. Character counts are Python str lengths (code points).
"""

import re
import sys
from collections import defaultdict
from pathlib import Path

W118 = {
    "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
}
HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")
FENCE = re.compile(r"^\s*(```|~~~)")


def fenced_lines(path):
    """Return the set of 1-based line numbers inside (or on) a fence in the new file."""
    inside = set()
    state = False
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if FENCE.match(line):
            inside.add(i)
            state = not state
            continue
        if state:
            inside.add(i)
    return inside


def main():
    diff = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
    root = Path(sys.argv[2])
    added = defaultdict(list)
    cur = None
    ln = None
    for line in diff:
        if line.startswith("+++ "):
            cur = line[4:]
            cur = None if cur == "/dev/null" else cur[2:]
            continue
        if line.startswith("--- "):
            continue
        m = HUNK.match(line)
        if m:
            ln = int(m.group(1))
            continue
        if cur is None or ln is None:
            continue
        if line.startswith("+"):
            added[cur].append((ln, line[1:]))
            ln += 1
        elif line.startswith("-") or line.startswith("\\"):
            pass
    tot = 0
    for f in sorted(added):
        rows = added[f]
        tot += len(rows)
        widest = max(len(t) for _, t in rows)
        print(f"FILE {f}: {len(rows)} added, widest {widest}")
        for n, t in rows:
            if len(t) > 512:
                print(f"OVER512 {f}:{n}: {len(t)}")
        if f in W118:
            for n, t in rows:
                if len(t) > 118:
                    print(f"OVER118 {f}:{n}: {len(t)}")
        if f.endswith(".md"):
            p = root / f
            fen = fenced_lines(p) if p.exists() else set()
            for n, t in rows:
                if n in fen:
                    continue
                if t.count("`") % 2:
                    print(f"ODD {f}:{n}: {t.count('`')} backticks")
    print(f"TOTAL added lines {tot} in {len(added)} files")


if __name__ == "__main__":
    main()
