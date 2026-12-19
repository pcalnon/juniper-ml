# Archived 2026-10-29: Phase 16 review, round 17, Lane 16P-R17A (replay and re-derivation of round 16's generated pass, its template's assembly, records, probes and the CodeQL fixer's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p01_sub_checks.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R17A probe 01: per-substitution checks of round 16's pass (a2c5572e) against cb1186d2's six files.

For each of the 21 substitutions:
- where its old text sits in the base file (does it start at a line start and end at a line end);
- the word diff of old -> new (difflib on whitespace-split words, as the archived word_diff.py does);
- for a WIN block of the spec: the old window joined, the spec's phrase pairs applied, and its words compared with
  the new text's words (each line's own prefix -- spaces or '> ' -- removed first), so a rewrap that dropped, doubled,
  reordered or altered any word or punctuation other than the phrases shows up;
- for every block: each new line's indentation against the old text's first-line and continuation indentation,
  continuation lines that would open a block (list item, heading, quote, table row), and lines with an odd number of
  backticks (a broken code span).

Usage: python3 p01_sub_checks.py <pass.py> <spec.txt> <base_tree_root>
"""

import difflib
import importlib.util
import re
import sys
from pathlib import Path

pass_path, spec_path, base_root = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
spec_mod = importlib.util.spec_from_file_location("pass_r16", pass_path)
mod = importlib.util.module_from_spec(spec_mod)
spec_mod.loader.exec_module(mod)
SUBS = mod.SUBS


def parse(spec):
    blocks, cur = [], None
    for line in spec.read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@ "):
            head, _, comment = line[3:].partition(" | ")
            cur = {"head": head.split(), "comment": comment.strip(), "body": []}
            blocks.append(cur)
        elif cur is not None:
            cur["body"].append(line)
    return blocks


blocks = parse(spec_path)
assert len(blocks) == len(SUBS), (len(blocks), len(SUBS))


def prefix(tok):
    return "> " if tok == "q" else " " * int(tok)


def strip_prefix_words(text, first, rest):
    out = []
    for k, ln in enumerate(text.split("\n")):
        want = first if k == 0 else rest
        if ln.startswith(want):
            ln = ln[len(want):]
        elif want.strip() and ln.startswith(want.rstrip()):
            ln = ln[len(want.rstrip()):]
        out.extend(ln.split())
    return out


problems = 0
for idx, ((path, old, new), blk) in enumerate(zip(SUBS, blocks)):
    base = (base_root / path).read_text(encoding="utf-8")
    pos = base.find(old)
    at_start = pos == 0 or base[pos - 1] == "\n"
    end = pos + len(old)
    at_end = end == len(base) or base[end] == "\n"
    kind = blk["head"][0]
    print(f"[{idx:2d}] {kind:5s} {Path(path).name[:60]}  start@line={base[:pos].count(chr(10)) + 1}  line-aligned start={at_start} end={at_end}")
    if not (at_start and at_end):
        problems += 1
        print("     !! old text is not line-aligned")
    # word diff
    ow, nw = old.split(), new.split()
    sm = difflib.SequenceMatcher(None, ow, nw, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        a, b = " ".join(ow[i1:i2]), " ".join(nw[j1:j2])
        if len(b) > 300:
            b = f"<{len(b)} chars>"
        print(f"     {tag}: [{a[:300]}] -> [{b}]")
    if kind == "WIN":
        first, rest = prefix(blk["head"][4]), prefix(blk["head"][5])
        width = int(blk["head"][6])
        pairs = []
        for line in blk["body"]:
            if line.startswith("<<< "):
                pairs.append([line[4:], None])
            elif line.startswith(">>> "):
                pairs[-1][1] = line[4:]
        # joined as the generator joins
        lines = old.split("\n")
        parts = [lines[0][len(first):]] + [ln[len(rest):] for ln in lines[1:]]
        joined = " ".join(p.strip() for p in parts)
        for o, n in pairs:
            c = joined.count(o)
            if c != 1:
                print(f"     !! phrase occurs {c} times: {o[:80]!r}")
                problems += 1
            joined = joined.replace(o, n, 1)
        want_words = joined.split()
        got_words = strip_prefix_words(new, first, rest)
        if want_words != got_words:
            problems += 1
            print("     !! rewrapped words differ from old-with-phrases-applied:")
            sm2 = difflib.SequenceMatcher(None, want_words, got_words, autojunk=False)
            for tag, i1, i2, j1, j2 in sm2.get_opcodes():
                if tag != "equal":
                    print(f"        {tag}: [{' '.join(want_words[i1:i2])}] -> [{' '.join(got_words[j1:j2])}]")
        else:
            print(f"     words: rewrap == old with the {len(pairs)} phrase pair(s) applied ({len(got_words)} words)")
        # indentation of each new line
        nl = new.split("\n")
        for k, ln in enumerate(nl):
            want = first if k == 0 else rest
            if not ln.startswith(want) or (len(ln) > len(want) and ln[len(want)] == " "):
                problems += 1
                print(f"     !! new line {k} indentation not {want!r}: {ln[:60]!r}")
            if k > 0 and re.match(r"([-*+] |#|\d+[.)] |>|\|)", ln[len(rest):]):
                problems += 1
                print(f"     !! new continuation line {k} opens a block: {ln[:60]!r}")
            if len(ln) > width:
                print(f"     note: new line {k} is {len(ln)} > width {width}")
        old_odd = [k for k, ln in enumerate(lines) if ln.count("`") % 2]
        new_odd = [k for k, ln in enumerate(nl) if ln.count("`") % 2]
        if new_odd:
            print(f"     backticks: odd on new lines {new_odd} (old odd lines {old_odd})")
        widths = [len(x) for x in nl]
        print(f"     new: {len(nl)} lines, widths {widths}")
    else:
        nl = new.split("\n")
        for k, ln in enumerate(nl):
            if ln.count("`") % 2:
                print(f"     backticks: odd on new line {k}: {ln[:80]!r}")
print(f"problems: {problems}")
