#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'h1025_cites_mine.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34A: an independent sweep of cites of h1025's lines, by a rule other than the fork's forward-160 one.

For each document: flatten it (line breaks and indentation to one space), find every backticked line cite `:N` or
`:N-M` (also a path cite ending `items-35-37-next.md:N`), and look BACK up to <reach> characters for the nearest
"name": one of h1025's names (h1025, this file [in h1025 itself only], its file name) or any other name (a backticked
path with an extension, the ledger, the parent, the archive record, a `#NNN` PR is not a name). A cite whose nearest
name is h1025's is printed with its line, whether an `at <sha>` pin (or "<sha>'s") lies between the name and 60
characters past the cite, and 110 characters of context each side.

usage: h1025_cites_mine.py <root> <reach> <doc> [<doc> ...]
"""
import re
import sys
from pathlib import Path

H = r"h1025|items-35-37-next\.md"
OTHER = r"`[^`\s]+\.(?:py|bash|sh|md|yml|yaml|json|txt|toml|js|cfg|log|service|timer)`|the ledger|[Tt]he parent|the archive record|this ledger|`cli\.py`|`ci\.yml`|the reaper|the stack script|the leg launcher|the launcher|the builder|the generator|the checker|the fixer|the script|the pass|the probe|the tool|the test|the hook"
CITE = re.compile(r"`:(\d+)(?:-(\d+))?`")
PIN = re.compile(r"at `[0-9a-f]{8}`|`[0-9a-f]{8}`'s|at `[0-9a-f]{8}`'s")


def main():
    root, reach = sys.argv[1], int(sys.argv[2])
    for doc in sys.argv[3:]:
        raw = Path(root, doc).read_text(encoding="utf-8")
        is_h = doc.endswith("items-35-37-next.md")
        names = re.compile(f"(?P<h>{H}{'|[Tt]his file' if is_h else ''})|(?P<o>{OTHER})")
        starts, flat, pos = [], [], 0
        for n, ln in enumerate(raw.split("\n"), 1):
            body = ln.strip()
            starts.append((pos, n))
            flat.append(body)
            pos += len(body) + 1
        text = " ".join(flat)

        def line_of(off):
            lo = 1
            for p, n in starts:
                if p > off:
                    break
                lo = n
            return lo

        found = []
        name_hits = [(m.start(), m.end(), bool(m.group("h"))) for m in names.finditer(text)]
        idx = 0
        for c in CITE.finditer(text):
            # nearest name before the cite
            while idx + 1 < len(name_hits) and name_hits[idx + 1][0] < c.start():
                idx += 1
            if not name_hits or name_hits[idx][0] >= c.start():
                continue
            s, e, ish = name_hits[idx]
            if not ish or c.start() - e > reach:
                continue
            seg = text[s:c.end() + 60]
            pinned = bool(PIN.search(seg))
            found.append((line_of(c.start()), c.group(0), pinned, text[max(0, s - 30):c.end() + 110]))
        print(f"== {doc}: {len(found)} cites whose nearest preceding name is h1025's (reach {reach}); unpinned {sum(1 for f in found if not f[2])}")
        for ln, cite, pinned, ctx in found:
            print(f"  :{ln} {cite} {'PINNED' if pinned else 'UNPINNED'} | {ctx}")


if __name__ == "__main__":
    main()
