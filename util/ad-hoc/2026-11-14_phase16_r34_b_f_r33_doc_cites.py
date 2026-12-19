#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_r33/doc_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34B, fork f_r33: list backticked line cites (`:N`, `:N-M`) in the artifact's texts whose nearby words name a
document that either pass changed (h1025, the parent, the ledger, the PR body draft, the archive record, a round handoff
or its banner), so that each can be read against the cited file at 1e5ac104.

Usage: doc_cites.py <label> <file> [<first line> <last line>]   (reads a scratch copy of a file at 1e5ac104)
A cite is kept when one of the naming words stands in the 150 characters before it (joined across line breaks) and no
script-like name (`.py`, `.bash`, `.yml`, `.yaml`, `.toml`, `.json`, `.h5`) stands between that word and the cite.
"""
import re
import sys
from pathlib import Path

NAMES = ["h1025", "this file", "this handoff", "the parent", "parent's", "this ledger", "the ledger", "ledger's", "archive record",
         "probe_archive_runs", "PR body", "the draft", "draft's", "handoff's", "banner", "reports-in", "frozen handoff", "report archive",
         "consolidated", "its own rule"]
SCRIPTY = re.compile(r"\.(py|bash|sh|yml|yaml|toml|json|h5|md:)\b|cli\.py|`ci\.yml")
CITE = re.compile(r"`:(\d+)(?:-(\d+))?`")


def main():
    label, path = sys.argv[1], sys.argv[2]
    lines = Path(path).read_text(encoding="utf-8").split("\n")
    lo = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    hi = int(sys.argv[4]) if len(sys.argv) > 4 else len(lines)
    # one string with line starts recorded
    starts, buf, pos = [], [], 0
    for i in range(lo, hi + 1):
        starts.append((pos, i))
        s = lines[i - 1].strip() + " "
        buf.append(s)
        pos += len(s)
    text = "".join(buf)

    def line_of(off):
        last = lo
        for p, i in starts:
            if p > off:
                break
            last = i
        return last

    n = 0
    for m in CITE.finditer(text):
        ctx = text[max(0, m.start() - 150):m.start()]
        best = None
        for name in NAMES:
            k = ctx.rfind(name)
            if k >= 0 and (best is None or k > best[0]):
                best = (k, name)
        if best is None:
            continue
        between = ctx[best[0]:]
        if SCRIPTY.search(between):
            continue
        n += 1
        tail = text[m.end():m.end() + 60]
        print(f"{label}:{line_of(m.start())}  [{best[1]}]  ...{ctx[-110:]}{m.group(0)}{tail}")
    print(f"# {label}: {n} cites kept, lines {lo}-{hi}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
