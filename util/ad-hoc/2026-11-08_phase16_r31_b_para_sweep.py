#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31B (adversarial on round 30's changes: the G5 account, the G-TMP step and the count #2360 owes, the sweep's selection, item 29, the primaries since the freeze, the banners and r30f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'para_sweep.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Search joined paragraphs of the freeze's extracted files (x36/) for a regex, as round 30's para sweep does.

Lane 16P-R31B probe; reads only this directory's x36/ extraction (git archive of 36f40700) and r30f_copy.md.
Usage: para_sweep.py <regex> [<path-substring filter>] [--files]
Prints `path:first-last: …context…` per match; with --files, only the per-file counts.
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE / "x36"
ITEM = re.compile(r"^\s*(?:>\s*)*(?:[-*+]|\d+[.)])\s")


def paragraphs(lines):
    start, buf = None, []
    for k, ln in enumerate(lines, 1):
        body = re.sub(r"^\s*(?:>\s?)*", "", ln).strip()
        if not body or ITEM.match(ln):
            if buf:
                yield start, k - 1, " ".join(buf)
            start, buf = (k, [body]) if body else (None, [])
            continue
        if start is None:
            start = k
        buf.append(body)
    if buf:
        yield start, len(lines), " ".join(buf)


def files():
    out = [
        ROOT / "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
        ROOT / "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
        ROOT / "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    ]
    hp = ROOT / "prompts/thread-handoff_automated-prompts"
    for name in (
        "HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
        "HANDOFF_2026-10-03_canopy-consolidated.md",
        "HANDOFF_2026-10-03_INDEX_consolidated-development-paths.md",
        "HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md",
        "HANDOFF_2026-10-10_canopy-phase12-round11-next.md",
        "HANDOFF_2026-10-10_canopy-phase12-round8-next.md",
    ):
        out.append(hp / name)
    out += sorted(hp.glob("HANDOFF_2026-1[01]-*_canopy-phase16-round*.md"))
    out.append(HERE / "r30f_copy.md")
    return out


def main():
    pat = re.compile(sys.argv[1], re.I)
    filt = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else None
    only_counts = "--files" in sys.argv
    total = 0
    for p in files():
        rel = str(p.relative_to(ROOT)) if ROOT in p.parents else p.name
        if filt and filt not in rel:
            continue
        lines = p.read_text(encoding="utf-8").split("\n")
        n = 0
        for a, b, text in paragraphs(lines):
            for m in pat.finditer(text):
                n += 1
                if not only_counts:
                    lo, hi = max(0, m.start() - 110), min(len(text), m.end() + 110)
                    print(f"{rel}:{a}-{b}: …{text[lo:hi]}…")
        if only_counts and n:
            print(f"{rel}: {n}")
        total += n
    print(f"# {total} matches", file=sys.stderr)


if __name__ == "__main__":
    main()
