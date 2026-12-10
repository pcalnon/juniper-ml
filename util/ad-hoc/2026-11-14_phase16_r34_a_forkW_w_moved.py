#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkW/w_moved.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork W of Lane 16P-R34A: where each of round 33's 31 blocks stands at 1e5ac104.

For each block of round 33's built spec: its new text's line range at 4963cb52, and at 1e5ac104 either the range
where the whole new text still stands (unchanged, moved by so many lines) or, if the pre-launch pass rewrote part of
it, how many of its lines survive verbatim and the first and last surviving line's new place.
usage: w_moved.py <lane scratch>
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LANE = Path(sys.argv[1])
D = "prompts/thread-handoff_automated-prompts"
FILES = {
    "LEDGER": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "H_1025": f"{D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "PR_DRAFT": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS": "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    "H_PARENT": f"{D}/HANDOFF_2026-10-03_canopy-consolidated.md",
    "H_R30RP": f"{D}/HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md",
    "H_R30F": f"{D}/HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md",
    "H_R31RP": f"{D}/HANDOFF_2026-11-08_canopy-phase16-round31-reports-in-pass-next.md",
    "H_R31F": f"{D}/HANDOFF_2026-11-08_canopy-phase16-round31-frozen-round32-next.md",
    "H_R32RP": f"{D}/HANDOFF_2026-11-09_canopy-phase16-round32-reports-in-pass-next.md",
}


def blocks(path):
    out, cur = [], None
    for line in Path(path).read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@ "):
            cur = {"head": line, "old": [], "new": [], "side": None}
            out.append(cur)
        elif cur is not None:
            if line == "<<<":
                cur["side"] = "old"
            elif line == ">>>":
                cur["side"] = "new"
            elif cur["side"]:
                cur[cur["side"]].append(line)
    if out and out[-1]["new"] and out[-1]["new"][-1] == "":
        out[-1]["new"].pop()
    return out


def where(text, sub):
    return text[: text.index(sub)].count("\n") + 1 if text.count(sub) == 1 else None


for k, b in enumerate(blocks(HERE / "in" / "r33_spec.txt"), 1):
    const = b["head"].split()[2]
    new = [ln for ln in b["new"] if not ln.startswith("{{+ ")]
    t49 = (LANE / "ref_4963" / FILES[const]).read_text(encoding="utf-8")
    t1e = (LANE / "ref_1e5a" / FILES[const]).read_text(encoding="utf-8")
    s49 = where(t49, "\n".join(new))
    s1e = where(t1e, "\n".join(new))
    if s1e:
        print(f"[{k:2d}] {const:12s} 4963 :{s49}-{s49 + len(new) - 1} -> 1e5a :{s1e}-{s1e + len(new) - 1} unchanged ({s1e - s49:+d})")
    else:
        l1e = t1e.split("\n")
        idx = {}
        for i, ln in enumerate(l1e, 1):
            idx.setdefault(ln, []).append(i)
        kept = [(j, idx[ln][0]) for j, ln in enumerate(new) if len(idx.get(ln, [])) == 1]
        gone = [s49 + j for j, ln in enumerate(new) if ln not in idx]
        first = f"4963 :{s49 + kept[0][0]} -> 1e5a :{kept[0][1]}" if kept else "-"
        last = f"4963 :{s49 + kept[-1][0]} -> 1e5a :{kept[-1][1]}" if kept else "-"
        print(f"[{k:2d}] {const:12s} 4963 :{s49}-{s49 + len(new) - 1} REWRITTEN IN PART: {len(kept)} of {len(new)} lines stand verbatim (first {first}; last {last}); 4963 lines gone: {gone[0] if gone else ''}..{gone[-1] if gone else ''} ({len(gone)})")
