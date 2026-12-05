#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkA2/a2_structure.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; dropped import(s): sys (from `import sys`).
"""Fork A2: did the pre-launch pass touch any heading, fence, table row or list-item opener, or change an indent?

Compares each of the four files at 4963cb52 (../ref_4963) and 1e5ac104 (../ref_1e5a) with difflib, and classifies
every changed line (removed or added): heading, fence, table row, list-item opener, or plain paragraph line, with its
indent. Then pairs the removed and the added list-item openers of each changed hunk (an opener removed with none
added, or the reverse, would be a merged or a split item), and compares the two files' sequences of headings, fence
lines and table rows outright.
"""
import difflib
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = "prompts/thread-handoff_automated-prompts"
FILES = {
    "LEDGER": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "H_1025": f"{D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "PR_DRAFT": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "H_PARENT": f"{D}/HANDOFF_2026-10-03_canopy-consolidated.md",
}
ITEM = re.compile(r"^( *)([-*+]|\d+[.)]) ")


def kind(line):
    body = line.lstrip(" ")
    if re.match(r"#{1,6}( |$)", body):
        return "heading"
    if body.startswith("```") or body.startswith("~~~"):
        return "fence"
    if body.startswith("|"):
        return "table"
    if ITEM.match(line):
        return "item"
    if not body:
        return "blank"
    return "text"


for const, rel in FILES.items():
    a = (HERE.parent / "ref_4963" / rel).read_text(encoding="utf-8").split("\n")
    b = (HERE.parent / "ref_1e5a" / rel).read_text(encoding="utf-8").split("\n")
    print(f"== {const}: {len(a)} -> {len(b)} lines ({len(b) - len(a):+d})")
    for name in ("heading", "fence", "table"):
        sa = [x for x in a if kind(x) == name]
        sb = [x for x in b if kind(x) == name]
        print(f"   {name} lines: {len(sa)} -> {len(sb)}; same sequence: {sa == sb}")
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    hunks = 0
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        hunks += 1
        rem, add = a[i1:i2], b[j1:j2]
        kr = [kind(x) for x in rem]
        ka = [kind(x) for x in add]
        items_r = [(len(ITEM.match(x).group(1)), x[:60]) for x in rem if kind(x) == "item"]
        items_a = [(len(ITEM.match(x).group(1)), x[:60]) for x in add if kind(x) == "item"]
        ind_r = sorted({len(x) - len(x.lstrip(" ")) for x in rem if x.strip()})
        ind_a = sorted({len(x) - len(x.lstrip(" ")) for x in add if x.strip()})
        special = sorted({k for k in kr + ka if k in ("heading", "fence", "table")})
        flag = ""
        if special:
            flag += f" SPECIAL {special}"
        if [i for i, _ in items_r] != [i for i, _ in items_a]:
            flag += f" ITEM-OPENERS {len(items_r)} -> {len(items_a)}"
        if ind_r != ind_a:
            flag += f" INDENTS {ind_r} -> {ind_a}"
        print(f"   hunk {hunks}: old {i1 + 1}-{i2} ({i2 - i1} lines) -> new {j1 + 1}-{j2} ({j2 - j1} lines); blank lines removed {kr.count('blank')}, added {ka.count('blank')}; item openers {len(items_r)} -> {len(items_a)}{flag}")
        if "ITEM-OPENERS" in flag:
            for it in items_r:
                print(f"        - old opener: {it}")
            for it in items_a:
                print(f"        + new opener: {it}")
    print(f"   hunks: {hunks}")
