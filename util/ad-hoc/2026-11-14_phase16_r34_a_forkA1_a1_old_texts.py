#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkA1/a1_old_texts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork A1 of Lane 16P-R34A: every block's old text against 4963cb52's files (lane brief, item 2, "The old texts").

usage: a1_old_texts.py   (from forkA1/; reads the kept spec and spec source in the worktree's tmp/, read-only, and
                          the lane's ref_4963/)

1. Parses tmp/phase16-round34/orch/r34_pre_spec.txt (22 EXACT blocks) as round 15's generator reads it, and for each
   block: counts its old text in 4963cb52's file (must be 1), gives the lines it covers there (whole lines, first to
   last), and compares them with the window the build printed (orch/r34_pre_build_stdout.txt).
2. For each GROW / SUBLINES block of the spec source (r34_pre_spec_src.txt): every ``<<<`` phrase must occur exactly
   once in the window's joined text (GROW) or in the window's lines as they are (SUBLINES) of 4963cb52's file; prints
   each phrase's length and the lines of the file its first and last characters fall on.
3. The long phrase: where "Read its state" begins and "Lane 16P-R17B)." ends in 4963cb52's h1025.
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
LANE = HERE.parent
WT = LANE.parent.parent.parent
ORCH = WT / "tmp/phase16-round34/orch"
D = "prompts/thread-handoff_automated-prompts"
FILES = {
    "LEDGER": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "H_1025": f"{D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "PR_DRAFT": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "H_PARENT": f"{D}/HANDOFF_2026-10-03_canopy-consolidated.md",
}
texts = {c: (LANE / "ref_4963" / p).read_text(encoding="utf-8") for c, p in FILES.items()}
lines = {c: t.split("\n") for c, t in texts.items()}


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


# 1. the built spec's blocks
spec = (ORCH / "r34_pre_spec.txt").read_text(encoding="utf-8").split("\n")
blocks, cur, mode = [], None, None
for ln in spec:
    if ln.startswith("@@ EXACT "):
        cur = {"const": ln[3:].split()[1], "old": [], "new": [], "tail": None}
        blocks.append(cur)
        mode = None
    elif cur is not None and ln == "<<<" and mode is None:
        mode = "old"
    elif cur is not None and ln == ">>>" and mode == "old":
        mode = "new"
    elif cur is not None and mode == "new" and ln.startswith("{{+ ") and ln.endswith("}}"):
        cur["tail"] = ln
    elif cur is not None and mode in ("old", "new"):
        cur[mode].append(ln)
if blocks and blocks[-1]["new"] and blocks[-1]["new"][-1] == "":
    blocks[-1]["new"].pop()
printed = re.findall(r"^(\w+)\s+(GROW|SUBLINES) (\d+)-(\d+)", (ORCH / "r34_pre_build_stdout.txt").read_text(encoding="utf-8"), re.MULTILINE)
windows = {}
for const, kind, a, b in printed:
    windows.setdefault(const, []).append((kind, int(a), int(b)))
print(f"1. {len(blocks)} EXACT blocks in the built spec")
bad = 0
for k, blk in enumerate(blocks, 1):
    old = "\n".join(blk["old"])
    t = texts[blk["const"]]
    n = t.count(old)
    pos = t.find(old)
    first = line_of(t, pos) if pos >= 0 else None
    last = first + len(blk["old"]) - 1 if first else None
    whole = pos >= 0 and (pos == 0 or t[pos - 1] == "\n") and (pos + len(old) == len(t) or t[pos + len(old)] == "\n")
    verbatim = first is not None and lines[blk["const"]][first - 1:last] == blk["old"]
    match = [w for w in windows.get(blk["const"], []) if (w[1], w[2]) == (first, last)]
    note = f"build window {match[0][0]} {match[0][1]}-{match[0][2]}" if match else "no GROW/SUBLINES window printed (the EXACT block)"
    ok = n == 1 and whole and verbatim
    bad += not ok
    print(f"   {k:2d} {blk['const']:9s} old occurs {n}x, lines {first}-{last} of 4963cb52's file, whole lines {whole}, verbatim {verbatim}; {note}{'; ' + blk['tail'] if blk['tail'] else ''}")
print(f"   blocks whose old text is not one verbatim whole-line run of 4963cb52's file: {bad}")

# 2. the spec source's phrases
src = (ORCH / "r34_pre_spec_src.txt").read_text(encoding="utf-8").split("\n")
cur = None
nphr = nbad = 0
print("2. the spec source's <<< phrases")
for ln in src + ["@@ END X"]:
    if ln.startswith("@@ "):
        if cur and cur["kind"] in ("GROW", "SUBLINES"):
            const, a, b = cur["const"], cur["a"], cur["b"]
            L = lines[const]
            if cur["kind"] == "GROW":
                # the builder joins asked lines a..b, then grows; a phrase may reach into grown lines, so join to the printed end
                end = next(w[2] for w in windows[const] if w[1] == a)
                first_p = " " * int(cur["indent"]) if cur["indent"] != "q" else "> "
                rest_p = " " * int(cur["rest"]) if cur["rest"] != "q" else "> "
                joined = " ".join([L[a - 1][len(first_p):].strip()] + [x[len(rest_p):].strip() for x in L[a:end]])
                asked = " ".join([L[a - 1][len(first_p):].strip()] + [x[len(rest_p):].strip() for x in L[a:b]])
            else:
                end = b
                joined = asked = "\n".join(L[a - 1:b])
            for ph in cur["phr"]:
                nphr += 1
                n_asked, n_grown = asked.count(ph), joined.count(ph)
                ok = n_asked == 1
                nbad += not ok
                print(f"   {const:9s} {cur['kind']:8s} {a}-{b} (window to {end}): phrase of {len(ph):5d} chars: {n_asked}x in the asked lines, {n_grown}x in the grown window{'' if ok else '  <-- NOT ONCE'}")
        if ln == "@@ END X":
            break
        head = ln[3:].partition(" | ")[0].split()
        cur = {"kind": head[0], "const": head[1], "phr": []}
        if head[0] in ("GROW", "SUBLINES"):
            cur["a"], cur["b"] = int(head[2]), int(head[3])
        if head[0] == "GROW":
            cur["indent"], cur["rest"] = head[4], head[5]
    elif cur is not None and ln.startswith("<<< "):
        cur["phr"].append(ln[4:])
print(f"   {nphr} phrases; not exactly once in their asked lines: {nbad}")

# 3. the long phrase's place
t = texts["H_1025"]
a1, a2 = "Read its state", "Lane 16P-R17B)."
print(f"3. 'Read its state' occurs {t.count(a1)}x in the whole file, first on line {line_of(t, t.find(a1))}")
# the phrase's end may be split over lines, so search the join of 161-275
L = lines["H_1025"]
for k in range(161, 276):
    if a1 in L[k - 1]:
        print(f"   in :161-275 it is on line {k}, at column {L[k - 1].index(a1) + 1}: {L[k - 1][:60]!r}")
    if "16P-R17B)." in L[k - 1]:
        print(f"   '16P-R17B).' in :161-275 is on line {k}: ends at column {L[k - 1].index('16P-R17B).') + len('16P-R17B).')} of {len(L[k - 1])}: {L[k - 1][-70:]!r}")
