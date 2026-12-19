#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkN/banner_words.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork N (Lane 16P-R34A): the word-level change round 33's pass made in each of the five banners, and the whole
of the file outside the banner (must be unchanged).

For each handoff: the banner at <old root> and at <new root> (the run of ">" lines from line 3), joined as the
builder joins a window; a token diff (difflib over whitespace-split tokens), printing each replaced, deleted or
inserted run with eight tokens of context before and after; and whether the rest of the file (lines outside the
banner) is byte-identical between the two roots.

usage: banner_words.py <old root> <new root> [key ...]
"""
import difflib
import sys
from pathlib import Path

D = "prompts/thread-handoff_automated-prompts"
HANDOFFS = {
    "r30rp": "HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md",
    "r30f": "HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md",
    "r31rp": "HANDOFF_2026-11-08_canopy-phase16-round31-reports-in-pass-next.md",
    "r31f": "HANDOFF_2026-11-08_canopy-phase16-round31-frozen-round32-next.md",
    "r32rp": "HANDOFF_2026-11-09_canopy-phase16-round32-reports-in-pass-next.md",
}


def split(rows):
    end = 2
    while end < len(rows) and rows[end].startswith(">"):
        end += 1
    return rows[2:end], rows[:2] + rows[end:]


def main():
    old_root, new_root = Path(sys.argv[1]), Path(sys.argv[2])
    keys = sys.argv[3:] or list(HANDOFFS)
    for key in keys:
        name = HANDOFFS[key]
        o_rows = (old_root / D / name).read_text(encoding="utf-8").split("\n")
        n_rows = (new_root / D / name).read_text(encoding="utf-8").split("\n")
        o_ban, o_rest = split(o_rows)
        n_ban, n_rest = split(n_rows)
        o_tok = " ".join(ln[2:].strip() for ln in o_ban).split(" ")
        n_tok = " ".join(ln[2:].strip() for ln in n_ban).split(" ")
        print(f"==== {key}: banner {len(o_ban)} -> {len(n_ban)} lines, {len(o_tok)} -> {len(n_tok)} tokens; rest of file identical: {o_rest == n_rest}")
        sm = difflib.SequenceMatcher(a=o_tok, b=n_tok, autojunk=False)
        k = 0
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal":
                continue
            k += 1
            print(f"  -- change {k} ({tag}):")
            print(f"     before: … {' '.join(o_tok[max(0, i1 - 8):i1])}")
            print(f"     OLD: {' '.join(o_tok[i1:i2])}")
            print(f"     NEW: {' '.join(n_tok[j1:j2])}")
            print(f"     after: {' '.join(o_tok[i2:i2 + 8])} …")


if __name__ == "__main__":
    main()
