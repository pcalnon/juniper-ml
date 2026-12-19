# Archived 2026-10-30: Phase 16 review, round 20, Lane 16P-R20A (replay and re-derivation of round 19's generated pass, its template's assembly, its wrapped texts, records, probes and its archive redo) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p14_old_openers_and_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R20A probe p14: (1) for each WIN block of round 19's spec, whether any OLD line after the window's first
opens a Markdown block (list item, heading, quote, table row) at the window's continuation indent, which the
generator's indentation check does not catch and a rewrap would merge; (2) every line citation (`:N` or `:N-M`)
in the lines round 19 added to the nine files, with the words before it, so each can be checked against its target.

Usage: python3 p14_old_openers_and_cites.py <archived generator> <spec> <base tree> <diff -U0>
"""

import importlib.util
import re
import sys
from pathlib import Path

gen_path, spec_path, base, diff_path = (Path(a) for a in sys.argv[1:5])
gs = importlib.util.spec_from_file_location("gen15", gen_path)
gen = importlib.util.module_from_spec(gs)
gs.loader.exec_module(gen)
FILES = {
    "LEDGER": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "H_1025": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "H_PARENT": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md",
    "H_R16": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-29_canopy-phase16-round16-frozen-round17-next.md",
}
OPEN = re.compile(r"([-*+] |\d+[.)] |#{1,6} |>|\|)")
blocks = gen.parse(spec_path)
starts = {}
for b in blocks:
    if b["head"][0] == "WIN":
        starts.setdefault(b["head"][1], []).append(int(b["head"][2]))
print("== 1. old window lines that open a block")
for b in blocks:
    if b["head"][0] != "WIN":
        continue
    const, a, last = b["head"][1], int(b["head"][2]), int(b["head"][3])
    first, rest, width = gen.prefix(b["head"][4]), gen.prefix(b["head"][5]), int(b["head"][6])
    lines = (base / FILES[const]).read_text(encoding="utf-8").split("\n")
    nexts = [s for s in starts[const] if s > a]
    limit = min(nexts) - 1 if nexts else len(lines)
    _o, _n, b2 = gen.window(lines, a, last, first, rest, width, gen.win_pairs(b["body"]), limit)
    hits = [(k, lines[k - 1][len(rest):][:40]) for k in range(a + 1, b2 + 1) if OPEN.match(lines[k - 1][len(rest):])]
    print(f"  {const} {a}-{b2}: {hits if hits else 'none'}")
print("== 2. line citations in the added lines")
cur = None
for ln in diff_path.read_text(encoding="utf-8").split("\n"):
    if ln.startswith("+++ b/"):
        cur = ln[6:].split("/")[-1][:40]
        continue
    if ln.startswith("+") and not ln.startswith("+++"):
        for m in re.finditer(r"`:(\d+(?:-\d+)?)`", ln):
            ctx = ln[max(0, m.start() - 70):m.start()].replace("`", "")
            print(f"  {cur}: :{m.group(1)}  <- ...{ctx[-70:]}")
