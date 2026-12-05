# Archived 2026-11-01: Phase 16 review, round 23, Lane 16P-R23A (replay and re-derivation of round 22's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p20b_shape_gfm.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R23A probe 20: shape of round 22's changes.

1. Table rows in the 12 files at 7be65215 (frozen7/) and 1b79662c (pristine1b79/): each row's cell count against its
   table's header (cells split on '|' outside code spans and not escaped).
2. Lines round 22 added (difflib of the 12 files, plus every line of the new Markdown files): over 512 anywhere; over
   118 in the ledger, h1025 or the archive record; over 140 in the parent; and, in Markdown outside fences, an odd
   number of backticks.
    python3 p20_shape.py
"""

import difflib
from pathlib import Path

HERE = Path(__file__).resolve().parent
import sys
GFM = "--gfm" in sys.argv
D = "prompts/thread-handoff_automated-prompts/"
TWELVE = {
    "LEDGER": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "H_1025": D + "HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "H_PARENT": D + "HANDOFF_2026-10-03_canopy-consolidated.md",
    "PR_DRAFT": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS": "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    "H_R13F": D + "HANDOFF_2026-10-28_canopy-phase16-round13-frozen-round14-next.md",
    "H_R14F": D + "HANDOFF_2026-10-28_canopy-phase16-round14-frozen-round15-next.md",
    "H_R15F": D + "HANDOFF_2026-10-28_canopy-phase16-round15-frozen-round16-next.md",
    "H_R16F": D + "HANDOFF_2026-10-29_canopy-phase16-round16-frozen-round17-next.md",
    "H_R18F": D + "HANDOFF_2026-10-29_canopy-phase16-round18-frozen-round19-next.md",
    "H_R19F": D + "HANDOFF_2026-10-29_canopy-phase16-round19-frozen-round20-next.md",
    "H_R21P": D + "HANDOFF_2026-10-30_canopy-phase16-round21-reports-in-pass-next.md",
}
LIMIT = {"LEDGER": 118, "H_1025": 118, "ARCHIVE_RUNS": 118, "H_PARENT": 140}
NEW_MD = {
    "R22_HANDOFF": HERE / "r22h_frozen.md",
    "R22_REPORTS": HERE / "x68/reports/e2e-canopy-2026-09-02/consensus/2026-11-01_validator_reports_phase16_port_round22.md",
    "R22_BRIEF_A": HERE / "x68/reports/e2e-canopy-2026-09-02/drafts/lane16PR22A_phase16_port_brief.md",
    "R22_BRIEF_B": HERE / "x68/reports/e2e-canopy-2026-09-02/drafts/lane16PR22B_phase16_port_brief.md",
    "R22_COMMON": HERE / "x68/reports/e2e-canopy-2026-09-02/drafts/lane16PR22_common_brief.md",
}


def cells(row):
    out, cur, span, k = [], "", False, 0
    while k < len(row):
        ch = row[k]
        if ch == "`":
            span = not span
        if ch == "\\" and k + 1 < len(row):
            cur += row[k:k + 2]
            k += 2
            continue
        if ch == "|" and (GFM or not span):
            out.append(cur)
            cur = ""
        else:
            cur += ch
        k += 1
    out.append(cur)
    # strip the leading and trailing empty cell of a |-bounded row
    if out and not out[0].strip():
        out = out[1:]
    if out and not out[-1].strip():
        out = out[:-1]
    return len(out)


def tables(lines):
    res, k = [], 0
    while k < len(lines):
        if lines[k].lstrip().startswith("|"):
            j = k
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                j += 1
            res.append((k, j))
            k = j
        else:
            k += 1
    return res


def fenced_mask(lines):
    mask, inside = [], False
    for ln in lines:
        s = ln.lstrip()
        if s.startswith("```") or s.startswith("~~~"):
            mask.append(True)
            inside = not inside
            continue
        mask.append(inside)
    return mask


print("== 1. table rows")
for key, rel in TWELVE.items():
    for label, root in (("7be6", HERE / "frozen7"), ("1b79", HERE / "pristine1b79")):
        lines = (root / rel).read_text(encoding="utf-8").split("\n")
        rows, bad = 0, []
        for a, b in tables(lines):
            head = cells(lines[a])
            for k in range(a, b):
                rows += 1
                n = cells(lines[k])
                if n != head:
                    bad.append((k + 1, n, head))
        if label == "7be6" or bad:
            print(f"   {key:12s} {label}: {rows} table rows; mismatches {bad[:6]}")

print("== 2. lines round 22 added")
added_total = 0
for key, rel in TWELVE.items():
    old = (HERE / "pristine1b79" / rel).read_text(encoding="utf-8").split("\n")
    new = (HERE / "frozen7" / rel).read_text(encoding="utf-8").split("\n")
    mask = fenced_mask(new)
    sm = difflib.SequenceMatcher(a=old, b=new, autojunk=False)
    added = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op in ("replace", "insert"):
            added.extend(range(j1, j2))
    added_total += len(added)
    over512 = [(k + 1, len(new[k])) for k in added if len(new[k]) > 512]
    lim = LIMIT.get(key)
    overlim = [(k + 1, len(new[k])) for k in added if lim and len(new[k]) > lim]
    odd = [(k + 1, new[k].count("`")) for k in added if not mask[k] and new[k].count("`") % 2]
    print(f"   {key:12s} added {len(added):4d}; >512 {over512}; >{lim} {overlim}; odd backticks {odd}")
for key, path in NEW_MD.items():
    lines = path.read_text(encoding="utf-8").split("\n")
    mask = fenced_mask(lines)
    added_total += len(lines)
    over512 = [(k + 1, len(ln)) for k, ln in enumerate(lines) if len(ln) > 512]
    odd = [(k + 1, ln.count("`")) for k, ln in enumerate(lines) if not mask[k] and ln.count("`") % 2]
    print(f"   {key:12s} lines {len(lines):4d}; >512 {over512[:8]}{' ...' if len(over512) > 8 else ''} ({len(over512)}); odd backticks {odd[:12]} ({len(odd)})")
print(f"   lines examined: {added_total}")
