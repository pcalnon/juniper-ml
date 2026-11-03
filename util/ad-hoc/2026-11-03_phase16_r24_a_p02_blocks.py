# Archived 2026-11-03: Phase 16 review, round 24, Lane 16P-R24A (replay and re-derivation of round 23's generated pass, its builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p02_blocks.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: comment -> _comment.
"""Lane 16P-R24A probe: check every block of round 23's spec against 7be65215's files and the builder's rule.

For each GROW-built block: old text verbatim at its lines, old joined + phrase pairs == new joined (token lists),
prefixes kept, no continuation line opening a block (the builder's rule and a wider CommonMark one), widths,
odd backticks, window-start and window-end seams. For each SUBLINES block: only the phrases changed, and the
indentation of each inserted line against its neighbours. Prints a report; writes nothing else.

Usage (from the lane's build root, which holds 7be65215's 7 files):
    python3 ../p02_blocks.py <spec_src> <spec> <builder.py>
"""

import importlib.util
import re
import sys
from pathlib import Path

D = "prompts/thread-handoff_automated-prompts"
FILES = {
    "LEDGER": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "H_1025": f"{D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "H_PARENT": f"{D}/HANDOFF_2026-10-03_canopy-consolidated.md",
    "PR_DRAFT": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS": "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    "H_R21P": f"{D}/HANDOFF_2026-10-30_canopy-phase16-round21-reports-in-pass-next.md",
    "H_R22P": f"{D}/HANDOFF_2026-11-01_canopy-phase16-round22-reports-in-pass-next.md",
}
# A wider CommonMark/GFM block-start test for a paragraph continuation line (after its container prefix).
CM_OPEN = re.compile(r"^(?:[-*+](?: |$)|\d{1,9}[.)](?: |$)|#{1,6}(?: |$)|>|```|~~~|<|\||={2,}\s*$|-{2,}\s*$|\*{3,}\s*$|_{3,}\s*$)")


def load(path):
    spec = importlib.util.spec_from_file_location("bld", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def parse_src(path):
    blocks, cur = [], None
    for line in Path(path).read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@ "):
            head, _, comment = line[3:].partition(" | ")
            cur = {"head": head.split(), "comment": comment, "pairs": [], "tail": None, "raw": []}
            blocks.append(cur)
        elif cur is not None:
            cur["raw"].append(line)
            if line.startswith("<<< "):
                cur["pairs"].append([line[4:], None])
            elif line.startswith(">>> "):
                cur["pairs"][-1][1] = line[4:]
            elif line.startswith("{{+ "):
                cur["tail"] = line
    return blocks


def parse_spec(path):
    blocks, cur, mode = [], None, None
    for line in Path(path).read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@ "):
            head, _, _comment = line[3:].partition(" | ")
            cur = {"head": head.split(), "old": [], "new": [], "tail": None}
            blocks.append(cur)
            mode = None
        elif cur is None:
            continue
        elif line == "<<<" and mode is None:
            mode = "old"
        elif line == ">>>" and mode == "old":
            mode = "new"
        elif mode == "new" and line.startswith("{{+ "):
            cur["tail"] = line
        elif mode:
            cur[mode].append(line)
    for b in blocks:
        while b["new"] and b["new"][-1] == "":
            b["new"].pop()
    return blocks


def main():
    src_blocks = parse_src(sys.argv[1])
    spec_blocks = parse_spec(sys.argv[2])
    bld = load(sys.argv[3])
    texts = {c: Path(p).read_text(encoding="utf-8").split("\n") for c, p in FILES.items()}
    print(f"source blocks {len(src_blocks)}, spec blocks {len(spec_blocks)}")
    for i, (sb, xb) in enumerate(zip(src_blocks, spec_blocks)):
        kind, const = sb["head"][0], sb["head"][1]
        lines = texts[const]
        old, new = xb["old"], xb["new"]
        tag = f"[{i:2d}] {const} {kind} {' '.join(sb['head'][2:])}"
        if kind == "EXACT":
            print(f"{tag}: EXACT copied; old {len(old)} lines, new {len(new)}, tail {xb['tail']}")
            joined_file = "\n".join(lines)
            print(f"      old occurs {joined_file.count(chr(10).join(old))} time(s) in file")
            continue
        a = int(sb["head"][2])
        end = a + len(old) - 1
        verbatim = lines[a - 1:end] == old
        unique = "\n".join(lines).count("\n".join(old))
        issues = []
        if not verbatim:
            issues.append("OLD NOT VERBATIM AT ITS LINES")
        if unique != 1:
            issues.append(f"old occurs {unique} times")
        if kind == "SUBLINES":
            t = "\n".join(old)
            for p_old, p_new in sb["pairs"]:
                if t.count(p_old) != 1:
                    issues.append(f"phrase count {t.count(p_old)}: {p_old[:60]!r}")
                t = t.replace(p_old, p_new.replace("\\n", "\n"), 1)
            if t.split("\n") != new:
                issues.append("NEW != old with pairs applied")
            # indentation of inserted lines vs their neighbours
            for j, ln in enumerate(new):
                ind = len(ln) - len(ln.lstrip(" "))
                if j and ln not in old:
                    pind = len(new[j - 1]) - len(new[j - 1].lstrip(" "))
                    print(f"      new line {j} indent {ind} (previous {pind}), width {len(ln)}: {ln[:90]!r}")
                if ln.count("`") % 2:
                    issues.append(f"odd backticks new line {j}")
            print(f"{tag}: lines {a}-{end}, {len(old)} -> {len(new)}; {'; '.join(issues) or 'ok'}")
            continue
        # GROW
        first, rest, width = bld.prefix(sb["head"][4]), bld.prefix(sb["head"][5]), int(sb["head"][6])
        joined = " ".join([old[0][len(first):].strip()] + [ln[len(rest):].strip() for ln in old[1:]])
        for p_old, p_new in sb["pairs"]:
            if joined.count(p_old) != 1:
                issues.append(f"phrase count {joined.count(p_old)}: {p_old[:60]!r}")
            joined = joined.replace(p_old, p_new, 1)
        new_joined = " ".join([new[0][len(first):].strip()] + [ln[len(rest):].strip() for ln in new[1:]])
        if bld.tokens(joined) != bld.tokens(new_joined):
            issues.append("NEW TOKENS != OLD TOKENS WITH PAIRS")
        if joined != new_joined:
            issues.append("new joined text differs from old+pairs in spacing")
        # prefixes
        if not new[0].startswith(first) or (first != "> " and new[0][len(first):len(first) + 1] == " "):
            issues.append("first line prefix changed")
        for j, ln in enumerate(new[1:], 1):
            if not ln.startswith(rest) or (rest != "> " and ln[len(rest):len(rest) + 1] == " "):
                issues.append(f"line {j} prefix changed")
            body = ln[len(rest):]
            if bld.opens(body, rest):
                issues.append(f"line {j} opens a block (builder): {body[:30]!r}")
            if CM_OPEN.match(body):
                issues.append(f"line {j} may open a block (CommonMark): {body[:30]!r}")
        over = [j for j, ln in enumerate(new) if len(ln) > width]
        if over:
            issues.append(f"over width {width}: lines {over} ({[len(new[j]) for j in over]})")
        odd = [j for j, ln in enumerate(new) if ln.count("`") % 2]
        if odd:
            issues.append(f"odd backticks: {odd}")
        old_odd = [j for j, ln in enumerate(old) if ln.count("`") % 2]
        if old_odd:
            issues.append(f"(old had odd-backtick lines {old_odd})")
        # window-end seam: the next file line continues the paragraph and its first token would fit
        nxt = lines[end] if end < len(lines) else None
        if nxt is not None and nxt.startswith(rest) and nxt[len(rest):].strip() and nxt[len(rest):][0] != " " and not bld.opens(nxt[len(rest):], rest):
            tok0 = bld.tokens(nxt[len(rest):].strip())[0]
            fits = len(new[-1]) + 1 + len(tok0) <= width
            short = len(new[-1]) < 0.8 * width
            if fits or short:
                issues.append(f"END SEAM: last {len(new[-1])}, next line {end + 1} first token {tok0[:40]!r} ({len(tok0)}) fits={fits} short={short}")
        # window-start seam
        if a > 1:
            prev = lines[a - 2]
            tok0 = bld.tokens(new[0][len(first):].strip())[0]
            item = bld.ITEM.match(prev)
            same = (prev.startswith(rest) and prev[len(rest):].strip() and first == rest) or (first == rest and item and len(item.group(0)) == len(rest))
            if same and len(prev) + 1 + len(tok0) <= width:
                issues.append(f"START SEAM: line {a - 1} ({len(prev)}) could take {tok0[:40]!r}")
        # old-widest and old over
        old_over = [j for j, ln in enumerate(old) if len(ln) > width]
        if old_over:
            issues.append(f"(old over width at {old_over})")
        print(f"{tag}: lines {a}-{end} ({len(old)} -> {len(new)}), widest {max(map(len, new))}, last {len(new[-1])}; {'; '.join(issues) or 'ok'}")


if __name__ == "__main__":
    main()
