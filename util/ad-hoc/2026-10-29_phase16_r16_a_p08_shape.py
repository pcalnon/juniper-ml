# Archived 2026-10-29: Phase 16 review, round 16, Lane 16P-R16A (replay and re-derivation of round 15's generated pass, records, probes, the CodeQL fixer's empty-except rule and the G5 tool's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p08_shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R16A p08: shape of the six files the round-15 pass touches.

For each pair (orig, frozen): lines added by the pass (difflib on lines); added lines over 512, over the file's
wrap width; added lines markedly shorter than their paragraph's wrap (under 75% of width) that are not a
paragraph's last line; every table row's cell count against its header's (whole file, flagged only where a row
differs); odd-backtick lines among the added ones.

Usage: python3 p08_shape.py <orig dir> <frozen dir>   (files named as in orig/: LEDGER.md etc.)
"""

import difflib
import re
import sys
from pathlib import Path

orig, frozen = Path(sys.argv[1]), Path(sys.argv[2])
MAP = {
    "LEDGER.md": ("notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md", 120),
    "H_1025.md": ("prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md", 120),
    "H_PARENT.md": ("prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md", 140),
    "H_R13.md": ("prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-28_canopy-phase16-round13-frozen-round14-next.md", 120),
    "PR_DRAFT.md": ("reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md", 512),
    "ARCHIVE_RUNS.md": ("reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md", 120),
}


def cells(row):
    s = row.strip()
    s = re.sub(r"`[^`]*`", lambda m: m.group(0).replace("|", "x"), s)
    s = s.replace("\\|", "x")
    return len(s.strip("|").split("|"))


for k, (rel, width) in MAP.items():
    a = (orig / k).read_text(encoding="utf-8").split("\n")
    b = (frozen / rel).read_text(encoding="utf-8").split("\n")
    added = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag in ("replace", "insert"):
            added.extend(range(j1, j2))
    print(f"== {k}: {len(added)} added lines (width {width})")
    for j in added:
        ln = b[j]
        nxt = b[j + 1] if j + 1 < len(b) else ""
        if len(ln) > 512:
            print(f"   OVER512 :{j + 1} ({len(ln)})")
        elif len(ln) > width:
            print(f"   OVERWIDTH :{j + 1} ({len(ln)})")
        if ln.count("`") % 2:
            print(f"   ODDTICK :{j + 1}: {ln.strip()[:90]}")
        # a short line that is not a paragraph's last line: next line continues at the same indent and does not open
        ind = len(ln) - len(ln.lstrip(" "))
        nind = len(nxt) - len(nxt.lstrip(" "))
        cont = nxt.strip() and nind == ind and not re.match(r"\s*([-*+] |\d+[.)] |#|\||>|```)", nxt) and not re.match(r"\s*([-*+] |\d+[.)] )", ln[: ind + 2] if False else "")
        if ln.strip() and cont and len(ln) < 0.75 * min(width, 120) and not ln.strip().startswith(("|", "```", "#")):
            print(f"   SHORT :{j + 1} ({len(ln)}): {ln.strip()[:100]}")
    # tables, whole file
    i = 0
    while i < len(b):
        if b[i].lstrip().startswith("|") and i + 1 < len(b) and re.match(r"^\s*\|[\s:|-]+\|\s*$", b[i + 1]):
            hdr = cells(b[i])
            j = i + 1
            while j < len(b) and b[j].lstrip().startswith("|"):
                if cells(b[j]) != hdr:
                    print(f"   TABLE :{j + 1} cells {cells(b[j])} vs header {hdr} (header :{i + 1}){' ADDED' if j in added else ''}")
                j += 1
            i = j
        else:
            i += 1
