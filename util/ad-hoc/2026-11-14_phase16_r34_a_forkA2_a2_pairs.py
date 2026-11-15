#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkA2/a2_pairs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork A2: list the phrase pairs of chosen blocks of the spec's source, with lengths and, for long phrases, their
ends; and for each pair of a GROW block the old lines (at 4963cb52) its old phrase stands on.

usage: a2_pairs.py <block number> [<block number> ...] [--full]
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = "prompts/thread-handoff_automated-prompts"
FILES = {
    "LEDGER": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "H_1025": f"{D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "PR_DRAFT": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "H_PARENT": f"{D}/HANDOFF_2026-10-03_canopy-consolidated.md",
}
full = "--full" in sys.argv
want = [int(x) for x in sys.argv[1:] if x.isdigit()]
blocks, cur = [], None
for line in (HERE / "in" / "r34_pre_spec_src.txt").read_text(encoding="utf-8").split("\n"):
    if line.startswith("@@ "):
        cur = {"head": line, "pairs": []}
        blocks.append(cur)
    elif cur is not None and line.startswith("<<< "):
        cur["pairs"].append([line[4:], None])
    elif cur is not None and line.startswith(">>> "):
        cur["pairs"][-1][1] = line[4:]


def show(s):
    if full or len(s) <= 420:
        return s
    return s[:200] + f" …[{len(s) - 400} chars]… " + s[-200:]


for k in want:
    b = blocks[k - 1]
    head = b["head"].split(" | ")[0].split()
    print(f"[{k}] {b['head'][:160]}")
    kind, const = head[1], head[2]
    lines = (HERE.parent / "ref_4963" / FILES[const]).read_text(encoding="utf-8").split("\n")
    pos = None
    if kind == "GROW":
        a, e = int(head[3]), int(head[4])
        first, rest = int(head[5]), int(head[6])
        # the joined asked text, with each line's start offset, to map a phrase back to its lines
        parts, offs, off = [], [], 0
        for n in range(a, e + 1):
            t = lines[n - 1][(first if n == a else rest):].strip()
            offs.append((off, n))
            parts.append(t)
            off += len(t) + 1
        text = " ".join(parts)

        def pos(phrase):
            i = text.find(phrase)
            if i < 0:
                return "?"
            j = i + len(phrase) - 1
            la = max(n for o, n in offs if o <= i)
            lb = max(n for o, n in offs if o <= j)
            return f"{la}-{lb}"
    for i, (o, n) in enumerate(b["pairs"], 1):
        where = f" at old lines {pos(o)}" if pos else ""
        print(f"  pair {i}{where}: old {len(o)} chars, new {len(n)} chars")
        print(f"    <<< {show(o)}")
        print(f"    >>> {show(n)}")
    print()
