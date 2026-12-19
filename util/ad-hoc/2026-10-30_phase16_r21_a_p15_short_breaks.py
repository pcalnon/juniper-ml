# Archived 2026-10-30: Phase 16 review, round 21, Lane 16P-R21A (replay and re-derivation of round 20's generated pass, its spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p15_short_breaks.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R21A probe 15: added lines that break short without cause. For each line round 20 added (from a -U0
diff) in a wrapped file, outside fenced code and tables, whose next line continues the same paragraph (same
indentation, not blank, not opening a list item, heading, quote or table row), report it when the next line's first
span-safe token would still fit within the paragraph's width (118 for the ledger, h1025, the archive record and
the handoff banners counting their ``> ``; 135 for the parent, its wrap).

Usage: python3 p15_short_breaks.py <u0 diff> <frozen root>
"""

import importlib.util
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("p01", HERE / "p01_block_checks.py")
p01 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p01)
spec2 = importlib.util.spec_from_file_location("p12", HERE / "p12_shape.py")
p12 = importlib.util.module_from_spec(spec2)
spec2.loader.exec_module(p12)

WIDTH = {
    "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md": 118,
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md": 118,
    "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md": 118,
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md": 135,
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-27_canopy-phase16-round12-frozen-round13-next.md": 117,
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md": 117,
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-28_canopy-phase16-round13-frozen-round14-next.md": 117,
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-29_canopy-phase16-round18-frozen-round19-next.md": 117,
}
OPEN = re.compile(r"([-*+] |#{1,6} |\d+[.)] |\|)")


def indent_of(s):
    if s.startswith(">"):
        return "> "
    return " " * (len(s) - len(s.lstrip(" ")))


adds = p12.added(sys.argv[1])
root = Path(sys.argv[2])
for path, ls in adds.items():
    w = WIDTH.get(path)
    if not w:
        continue
    text = (root / path).read_text(encoding="utf-8").split("\n")
    fence = [False] * (len(text) + 1)
    inside = False
    for i, ln in enumerate(text, 1):
        if ln.lstrip().startswith("```"):
            inside = not inside
            fence[i] = True
        else:
            fence[i] = inside
    added_nums = {n for n, _t in ls}
    for n in sorted(added_nums):
        if n >= len(text) or fence[n] or fence[n + 1]:
            continue
        cur, nxt = text[n - 1], text[n]
        if not cur.strip() or not nxt.strip() or cur.lstrip().startswith("|"):
            continue
        ind = indent_of(cur)
        # the next line continues this paragraph if it has the continuation indentation: same as this line's, or
        # this line's list-item text indentation
        m = re.match(r"^(\s*)([-*+] |\d+[.)] )", cur)
        cont = (m.group(1) + " " * len(m.group(2))) if m else ind
        if indent_of(nxt) != cont and not (cur.startswith(">") and nxt.startswith("> ")):
            continue
        body = nxt[len(cont):] if not nxt.startswith(">") else nxt[2:]
        if not body or body[0] == " " or OPEN.match(body):
            continue
        toks = p01.tokens(body)
        if toks and len(cur) + 1 + len(toks[0]) <= w:
            print(f"{Path(path).name[:44]}:{n} ({len(cur)}) next token {toks[0][:50]!r} ({len(toks[0])}) fits within {w}")
