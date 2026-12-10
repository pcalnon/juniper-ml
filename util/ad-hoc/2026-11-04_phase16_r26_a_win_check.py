# Archived 2026-11-04: Phase 16 review, round 26, Lane 16P-R26A (replay and re-derivation of round 25's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'win_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: body -> _body, comment -> _comment.
"""Lane 16P-R26A: check every window of round 25's spec against c356c26c's files, independently of the builder.

For each GROW block of the spec source, take the built EXACT block's old and new lines and check:
- the old lines are the file's lines a..end, verbatim, and each carries its prefix;
- no old continuation line opens a block (a list item, heading, table row, quote, fence, HTML start);
- the old words with the block's phrase pairs applied are exactly the new words (whitespace-joined);
- each new line carries its prefix (no extra space), fits the width, has an even count of backticks, and no
  continuation line opens a block;
- the stop: the line after the window, whether it continues the paragraph, and whether its first token would fit on
  the last new line (an end seam); and whether the line before the window could take the new first token (a start
  seam).
For SUBLINES blocks, print the old and new lines with their indentation.

Usage: python3 win_check.py <build root> <spec source> <built spec>
"""

import re
import sys
from pathlib import Path

OPENS = re.compile(r"([-*+] |#{1,6}(?: |$)|\d+[.)] |\||>|```|~~~|<[A-Za-z!/?])")
FILES = {
    "LEDGER": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "H_1025": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "H_PARENT": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md",
    "PR_DRAFT": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS": "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    "H_R23RP": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-01_canopy-phase16-round23-reports-in-pass-next.md",
    "H_1103": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-03_canopy-phase16-round23-sources-written-build-next.md",
    "H_R24RP": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-03_canopy-phase16-round24-reports-in-pass-next.md",
}


def prefix(tok):
    return "> " if tok == "q" else " " * int(tok)


def tokens(text):
    out, cur, in_span = [], "", False
    for ch in text:
        if ch == "`":
            in_span = not in_span
        if ch == " " and not in_span:
            if cur:
                out.append(cur)
            cur = ""
        else:
            cur += ch
    if cur:
        out.append(cur)
    return out


def src_blocks(path):
    out, cur = [], None
    for line in Path(path).read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@ "):
            head, _, _comment = line[3:].partition(" | ")
            cur = {"head": head.split(), "pairs": [], "body": []}
            out.append(cur)
        elif cur is not None:
            if line.startswith("<<< "):
                cur["pairs"].append([line[4:], None])
            elif line.startswith(">>> "):
                cur["pairs"][-1][1] = line[4:]
            cur["body"].append(line)
    return out


def built_blocks(path):
    out, cur = [], None
    for line in Path(path).read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@ "):
            cur = {"head": line, "old": [], "new": [], "side": None}
            out.append(cur)
        elif cur is not None:
            if line == "<<<" and cur["side"] is None:
                cur["side"] = "old"
            elif line == ">>>" and cur["side"] == "old":
                cur["side"] = "new"
            elif cur["side"]:
                cur[cur["side"]].append(line)
    for b in out:
        while b["new"] and not b["new"][-1].strip():
            b["new"].pop()
    return out


def joined(lines, first, rest):
    return " ".join([lines[0][len(first):].strip()] + [ln[len(rest):].strip() for ln in lines[1:]])


def main():
    root, src, built = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    texts = {c: (root / p).read_text(encoding="utf-8").split("\n") for c, p in FILES.items()}
    sb, bb = src_blocks(src), built_blocks(built)
    assert len(sb) == len(bb), (len(sb), len(bb))
    problems = 0
    for k, (s, b) in enumerate(zip(sb, bb), 1):
        kind, const = s["head"][0], s["head"][1]
        lines = texts[const]
        print(f"[{k}] {kind} {const} {' '.join(s['head'][2:])}")
        if kind == "SUBLINES":
            a, z = int(s["head"][2]), int(s["head"][3])
            same = lines[a - 1:z] == b["old"]
            print(f"    old == file {a}-{z}: {same}")
            for ln in b["old"]:
                print(f"    - [{len(ln) - len(ln.lstrip(' ')):2d}] ({len(ln):3d}) {ln.lstrip(' ')[:150]!r}")
            for ln in b["new"]:
                print(f"    + [{len(ln) - len(ln.lstrip(' ')):2d}] ({len(ln):3d}) {ln.lstrip(' ')[:150]!r}")
            problems += not same
            continue
        if kind != "GROW":
            print(f"    (EXACT, {len(b['old'])} -> {len(b['new'])} lines)")
            continue
        a, asked = int(s["head"][2]), int(s["head"][3])
        first, rest, width = prefix(s["head"][4]), prefix(s["head"][5]), int(s["head"][6])
        maxend = int(s["head"][7]) if len(s["head"]) > 7 else None
        old, new = b["old"], b["new"]
        end = a + len(old) - 1
        verbatim = lines[a - 1:end] == old
        bad_prefix_old = [a + i for i, ln in enumerate(old) if not ln.startswith(first if i == 0 else rest) or (len(ln) > len(first if i == 0 else rest) and ln[len(first if i == 0 else rest)] == " " and rest != "> ")]
        opens_old = [a + i for i, ln in enumerate(old) if i > 0 and OPENS.match(ln[len(rest):])]
        t_old = joined(old, first, rest)
        for p_old, p_new in s["pairs"]:
            if t_old.count(p_old) != 1:
                print(f"    PAIR not once: {p_old[:80]!r}")
                problems += 1
            t_old = t_old.replace(p_old, p_new, 1)
        t_new = joined(new, first, rest)
        words_ok = t_old.split() == t_new.split()
        exact_ok = t_old == t_new
        bad_prefix_new = [i + 1 for i, ln in enumerate(new) if not ln.startswith(first if i == 0 else rest) or (len(ln) > len(first if i == 0 else rest) and ln[len(first if i == 0 else rest)] == " ")]
        over = [(i + 1, len(ln)) for i, ln in enumerate(new) if len(ln) > width]
        odd = [i + 1 for i, ln in enumerate(new) if ln.count("`") % 2]
        odd_old = [a + i for i, ln in enumerate(old) if ln.count("`") % 2]
        opens_new = [i + 1 for i, ln in enumerate(new) if i > 0 and OPENS.match(ln[len(rest):])]
        col0_hash = [i + 1 for i, ln in enumerate(new) if i > 0 and not rest and ln.startswith("#")]
        print(f"    asked {a}-{asked}, grown to {end} ({len(old)} -> {len(new)} lines), width {width}, maxend {maxend}")
        print(f"    old verbatim: {verbatim}; old prefix bad: {bad_prefix_old}; old continuation opens a block: {opens_old}; old odd-backtick lines: {odd_old}")
        print(f"    words equal after pairs: {words_ok}; exact join equal: {exact_ok}")
        print(f"    new prefix bad: {bad_prefix_new}; over width: {over}; odd backticks: {odd}; continuation opens: {opens_new}; col0 #: {col0_hash}")
        widths = [len(ln) for ln in new]
        print(f"    new widths: {widths}")
        # the line after the window
        nxt = end + 1
        if nxt <= len(lines):
            ln = lines[nxt - 1]
            _body = ln[len(rest):] if ln.startswith(rest) else None
            cont = ln.startswith(rest) and bool(ln[len(rest):].strip()) and ln[len(rest):][:1] != " " and not OPENS.match(ln[len(rest):]) and not (not rest and ln.startswith("#"))
            tok0 = tokens(ln.strip())[0] if ln.strip() else ""
            fits = len(new[-1]) + 1 + len(tok0) <= width if tok0 else False
            print(f"    next line {nxt}: [{len(ln) - len(ln.lstrip(' ')):2d}] ({len(ln):3d}) {ln.lstrip(' ')[:100]!r}")
            print(f"    next continues paragraph: {cont}; its first token {tok0[:40]!r} fits on last new line ({len(new[-1])}): {fits}; last >= 80%: {len(new[-1]) >= 0.8 * width}")
            if cont and fits:
                print("    *** END SEAM: the next line's first token fits on the window's last line")
                problems += 1
        if a > 1:
            prev = lines[a - 2]
            tok0 = tokens(t_new)[0]
            same_para = first == rest and prev.startswith(rest) and prev[len(rest):].strip() != ""
            item = re.match(r"^ *(?:[-*+]|\d+[.)]) ", prev)
            if first == rest and item and len(item.group(0)) == len(rest):
                same_para = True
            fits = len(prev) + 1 + len(tok0) <= width
            print(f"    prev line {a - 1}: [{len(prev) - len(prev.lstrip(' ')):2d}] ({len(prev):3d}) {prev.lstrip(' ')[:100]!r}; same paragraph: {same_para}; new first token fits on it: {fits}")
            if same_para and fits:
                print("    *** START SEAM")
                problems += 1
        if not (verbatim and words_ok and exact_ok and not bad_prefix_old and not opens_old and not bad_prefix_new and not over and not odd and not opens_new and not col0_hash):
            problems += 1
            print("    *** PROBLEM in this block")
    print(f"problems: {problems}")


if __name__ == "__main__":
    main()
