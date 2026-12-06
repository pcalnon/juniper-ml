#!/usr/bin/env python3
# Archived 2026-10-30: Phase 16 review, round 20, Lane 16P-R20B (adversarial on round 19's changes, and on what the trio's stop and main's move make of the artifact: the f039 relaunch's bar, revert with apply, the census's screenshots and TMPDIR, the reads of #2360's request and the re-arm, option 3's precondition, the G5 account, the banners and the citations by section) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p04_self_citations.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R20B probe p04: line citations into files round 19 changed.

Usage: p04_self_citations.py FREEZE_DIR
FREEZE_DIR holds the freeze's extracted files: ledger.md, h1025.md, h1003.md, prbody.md,
archive_runs.md and rh/*.md. For each file it finds references that name one of those
files (by filename, short name or "this ledger's"/"h1025's"/"the parent's") followed
by one or more `:N` or `:N-M` citations in the same sentence fragment, and prints the
citing file, its line, the target, and the target's cited line(s) at the freeze.
"""
import os
import re
import sys

TARGETS = {
    "ledger": ["EVIDENCE.md", "this ledger's", "the ledger's", "ledger `", "ledger's `"],
    "h1025": ["items-35-37-next.md", "h1025's `", "h1025 `"],
    "h1003": ["canopy-consolidated.md", "the parent's `", "parent `"],
    "prbody": ["phase16_pr_body_draft.md", "PR body `", "PR body draft's `"],
    "archive_runs": ["probe_archive_runs.md", "archive record's `"],
    "r16f": ["round16-frozen-round17-next.md", "round-16 handoff's `"],
    "r12f": ["round12-frozen-round13-next.md"],
    "r12rp": ["round12-reports-in-pass-next.md"],
    "r13f": ["round13-frozen-round14-next.md"],
    "r18f": ["round18-frozen-round19-next.md"],
}
FILES = {
    "ledger": "ledger.md", "h1025": "h1025.md", "h1003": "h1003.md", "prbody": "prbody.md",
    "archive_runs": "archive_runs.md", "r16f": "rh/r16f.md", "r12f": "rh/r12f.md",
    "r12rp": "rh/r12rp.md", "r13f": "rh/r13f.md", "r18f": "rh/r18f.md",
}
CITE = re.compile(r"`:(\d+)(?:-(\d+))?`")


def load(d, key):
    with open(os.path.join(d, FILES[key]), encoding="utf-8") as fh:
        return fh.read().split("\n")


def main():
    d = sys.argv[1]
    texts = {k: load(d, k) for k in FILES}
    for src, lines in texts.items():
        joined = "\n".join(lines)
        for tkey, needles in TARGETS.items():
            for needle in needles:
                for m in re.finditer(re.escape(needle), joined):
                    # the window after the needle, up to 160 characters or a sentence end
                    tail = joined[m.end(): m.end() + 160]
                    cut = re.search(r"[.;)]\s", tail)
                    window = tail[: cut.start()] if cut else tail
                    cites = CITE.findall(window)
                    if not cites:
                        continue
                    line_no = joined.count("\n", 0, m.start()) + 1
                    for a, b in cites:
                        a = int(a)
                        b = int(b) if b else a
                        tl = texts[tkey]
                        shown = " | ".join(tl[i - 1].strip()[:90] for i in range(a, min(b, a + 2) + 1) if 0 < i <= len(tl))
                        print(f"{src}:{line_no} -> {tkey} :{a}{'-' + str(b) if b != a else ''} [{needle}] => {shown}")


if __name__ == "__main__":
    main()
