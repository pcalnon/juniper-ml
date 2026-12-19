#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'win_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: ind -> _ind.
"""Check every block of round 28's spec against c5e1a1bb's files and 2c433c1b's files.

For each GROW window: its old text is lines a..end of the c5e1a1bb file (a as asked); its new text's words are the old
words with only the block's phrase pairs applied (joined as the builder joins); every new line carries the window's
prefix (first / rest) and no more; no new line has an odd count of backticks (a split code span); no old line after
the first opens a list item, heading, table row, fence or quote; and in 2c433c1b's file, whether the line before the
window could take its first token (a start seam) and whether its last line could take the next line's first token (an
end seam). Windows that touch (one ends on the line before the next begins) are listed. SUBLINES blocks: the words
outside the phrase pairs are unchanged, and each inserted line break starts a line indented as its neighbours.

    python3 win_check.py <c5e1 tree> <2c43 tree> <spec src> <spec> <builder copy>
"""
import importlib.util
import re
import sys
from pathlib import Path

c5e1, ref, src_path, spec_path, builder = map(Path, sys.argv[1:6])
spec = importlib.util.spec_from_file_location("b28", builder)
b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)
FILES = {
    "LEDGER": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "H_1025": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "H_PARENT": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md",
    "PR_DRAFT": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS": "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    "H_R25RP": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-04_canopy-phase16-round25-reports-in-pass-next.md",
    "H_R25F": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md",
    "H_R26RP": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-04_canopy-phase16-round26-reports-in-pass-next.md",
    "H_R27RP": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-04_canopy-phase16-round27-reports-in-pass-next.md",
}
old_files = {k: (c5e1 / v).read_text(encoding="utf-8").split("\n") for k, v in FILES.items()}
new_files = {k: (ref / v).read_text(encoding="utf-8").split("\n") for k, v in FILES.items()}
OPENER = re.compile(r"^\s*([-*+] |\d+[.)] |#{1,6}( |$)|\||>|```|~~~)")

# source blocks
src_blocks = []
cur = None
for line in src_path.read_text(encoding="utf-8").split("\n"):
    if line.startswith("@@ "):
        head = line[3:].split(" | ")[0].split()
        cur = {"head": head, "pairs": []}
        src_blocks.append(cur)
    elif cur is not None and line.startswith("<<< "):
        cur["pairs"].append([line[4:], None])
    elif cur is not None and line.startswith(">>> "):
        cur["pairs"][-1][1] = line[4:]
# spec blocks
spec_blocks = []
mode = None
for line in spec_path.read_text(encoding="utf-8").split("\n"):
    if line.startswith("@@ EXACT "):
        cur = {"const": line.split()[2], "old": [], "new": [], "tail": None}
        spec_blocks.append(cur)
        mode = None
    elif line == "<<<":
        mode = "old"
    elif line == ">>>":
        mode = "new"
    elif line.startswith("{{+ "):
        cur["tail"] = line
    elif mode:
        cur[mode].append(line)
for blk in spec_blocks:  # trailing empty line of the file
    while blk["new"] and blk["new"][-1] == "" and blk is spec_blocks[-1]:
        blk["new"].pop()
assert len(src_blocks) == len(spec_blocks), (len(src_blocks), len(spec_blocks))


def find(lines, chunk, start_hint=None):
    hits = [i for i in range(len(lines) - len(chunk) + 1) if lines[i:i + len(chunk)] == chunk]
    return hits


ranges = []
for sb, xb in zip(src_blocks, spec_blocks):
    kind, const = sb["head"][0], sb["head"][1]
    assert const == xb["const"], (const, xb["const"])
    old, new = xb["old"], xb["new"]
    ol, nl = old_files[const], new_files[const]
    hits_old = find(ol, old)
    hits_new = find(nl, new)
    tag = f"{const:12s} {kind:8s}"
    if kind == "EXACT":
        print(f"{tag} old at {[h + 1 for h in hits_old]}, new at {[h + 1 for h in hits_new]}, tail {xb['tail']}")
        continue
    a = int(sb["head"][2])
    if len(hits_old) != 1:
        print(f"{tag} OLD NOT UNIQUE/ABSENT: {hits_old}")
        continue
    s_old = hits_old[0] + 1
    end_old = s_old + len(old) - 1
    s_new = hits_new[0] + 1 if len(hits_new) == 1 else None
    end_new = s_new + len(new) - 1 if s_new else None
    msgs = []
    if s_old != a:
        msgs.append(f"OLD STARTS AT {s_old}, ASKED {a}")
    if kind == "SUBLINES":
        ot = "\n".join(old)
        for p_old, p_new in sb["pairs"]:
            if ot.count(p_old) != 1:
                msgs.append(f"PHRASE x{ot.count(p_old)}")
            ot = ot.replace(p_old, p_new.replace("\\n", "\n"), 1)
        if ot != "\n".join(new):
            msgs.append("NEW != OLD + PAIRS")
        # indentation of inserted lines
        for k, ln in enumerate(new):
            _ind = len(ln) - len(ln.lstrip(" "))
            # Disabled by round 29's orchestrator, a CodeQL no-effect statement the fixer does not handle: msgs.append(f"line{k + 1}:ind{ind}:len{len(ln)}") if False else None
        inds_old = sorted(set(len(x) - len(x.lstrip(" ")) for x in old))
        inds_new = [len(x) - len(x.lstrip(" ")) for x in new]
        print(f"{tag} {s_old}-{end_old} -> {s_new}-{end_new}: {'OK' if not msgs else '; '.join(msgs)}; old indents {inds_old}, new indents {inds_new}")
        ranges.append((const, s_new, end_new, kind, None, None))
        continue
    first, rest, width = b.prefix(sb["head"][4]), b.prefix(sb["head"][5]), int(sb["head"][6])
    # joined old as the builder joins
    jo = " ".join([old[0][len(first):].strip()] + [ln[len(rest):].strip() for ln in old[1:]])
    for p_old, p_new in sb["pairs"]:
        if jo.count(p_old) != 1:
            msgs.append(f"PHRASE x{jo.count(p_old)}: {p_old[:50]!r}")
        jo = jo.replace(p_old, p_new, 1)
    jn = " ".join([new[0][len(first):].strip()] + [ln[len(rest):].strip() for ln in new[1:]])
    if jo != jn:
        msgs.append("NEW WORDS != OLD WORDS + PAIRS")
    if b.tokens(jo) != b.tokens(jn):
        msgs.append("TOKENS DIFFER")
    # prefixes
    for k, ln in enumerate(new):
        want = first if k == 0 else rest
        if not ln.startswith(want) or (len(ln) > len(want) and ln[len(want)] == " "):
            msgs.append(f"NEW LINE {k + 1} PREFIX")
        if len(ln) > width:
            msgs.append(f"NEW LINE {k + 1} OVER {len(ln)}")
        if ln.count("`") % 2:
            msgs.append(f"NEW LINE {k + 1} ODD BACKTICKS")
        if k and OPENER.match(ln[len(rest):] if rest != "> " else ln[2:]):
            msgs.append(f"NEW LINE {k + 1} OPENS A BLOCK")
    for k, ln in enumerate(old[1:], 2):
        body = ln[len(rest):] if rest != "> " else ln[2:]
        if OPENER.match(body):
            msgs.append(f"OLD LINE {k} OPENS A BLOCK")
        if ln.count("`") % 2:
            msgs.append(f"(old line {k} odd backticks)")
    for k, ln in enumerate(old, 1):
        if ln.count("`") % 2:
            pass
    # seams in the final file
    seam = []
    if s_new:
        if first == rest and s_new > 1:
            prev = nl[s_new - 2]
            item = b.ITEM.match(prev)
            same_para = (prev.startswith(rest) and prev[len(rest):].strip()) or (item and len(item.group(0)) == len(rest))
            tok0 = b.tokens(jn)[0]
            if same_para and len(prev) + 1 + len(tok0) <= width:
                seam.append(f"START SEAM: line {s_new - 1} ({len(prev)}) could take {tok0!r}")
        nxt = nl[end_new] if end_new < len(nl) else ""
        body = nxt[len(rest):] if nxt.startswith(rest) else None
        if body and body.strip() and body[0] != " " and not b.opens(body, rest):
            t = b.tokens(body.strip())[0]
            if len(new[-1]) + 1 + len(t) <= width:
                seam.append(f"END SEAM: last line ({len(new[-1])}) could take {t!r} from line {end_new + 1}")
    print(f"{tag} {s_old}-{end_old} -> {s_new}-{end_new} (w{width} first{len(first)} rest{len(rest)}): "
          f"{'OK' if not msgs else '; '.join(msgs)}{'; ' + '; '.join(seam) if seam else ''}")
    ranges.append((const, s_new, end_new, kind, first, rest))

print("\ntouching or overlapping windows (in 2c433c1b's files):")
by = {}
for r in ranges:
    by.setdefault(r[0], []).append(r)
for const, rs in by.items():
    rs.sort(key=lambda r: r[1])
    for x, y in zip(rs, rs[1:]):
        if y[1] <= x[2] + 1:
            print(f"  {const}: {x[1]}-{x[2]} and {y[1]}-{y[2]}")
