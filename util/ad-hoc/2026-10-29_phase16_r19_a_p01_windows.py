# Archived 2026-10-29: Phase 16 review, round 19, Lane 16P-R19A (replay and re-derivation of round 18's generated pass, its template's assembly, records, probes and its two hand edits) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p01_windows.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 19, lane A, probe 01: check each generated window of round 18's pass against its spec.

For every spec block (in order) and the frozen pass's matching SUBS entry:
- WIN: locate the old text in the 8471c092 file, re-join it exactly as round 15's generator does, apply ONLY the
  spec's phrase pairs, and compare the resulting word sequence with the new text's word sequence. Then check each
  new line's indentation, width, backtick parity and whether a continuation line opens a block. Report the window's
  asked and grown range, its last line's width, and whether the file's next line continues the same paragraph.
- EXACT: print old/new line widths and backtick parity, for judgement by hand.

Usage: python3 p01_windows.py <gen_tree root (8471c092 files)> <spec> <pass.py>
"""

import importlib.util
import re
import sys
from pathlib import Path

root, spec_path, pass_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])

spec_mod = importlib.util.spec_from_file_location("pass_r18_mod", pass_path)
mod = importlib.util.module_from_spec(spec_mod)
spec_mod.loader.exec_module(mod)
SUBS = mod.SUBS
CONST = {
    "LEDGER": mod.LEDGER,
    "H_1025": mod.H_1025,
    "H_PARENT": mod.H_PARENT,
    "PR_DRAFT": mod.PR_DRAFT,
    "ARCHIVE_RUNS": mod.ARCHIVE_RUNS,
    "H_R16": mod.H_R16,
}


def prefix(tok):
    return "> " if tok == "q" else " " * int(tok)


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


def pairs_of(body):
    out = []
    for line in body:
        if line.startswith("<<< "):
            out.append([line[4:], None])
        elif line.startswith(">>> "):
            out[-1][1] = line[4:]
    return out


blocks = parse(spec_path)
print(f"spec blocks: {len(blocks)}; pass SUBS: {len(SUBS)}")
assert len(blocks) == len(SUBS)
texts = {c: (root / p).read_text(encoding="utf-8") for c, p in CONST.items()}
problems = 0
for k, (blk, sub) in enumerate(zip(blocks, SUBS)):
    kind, const = blk["head"][0], blk["head"][1]
    path, old, new = sub
    if path != CONST[const]:
        print(f"[{k}] PATH MISMATCH {const} vs {path}")
        problems += 1
    text = texts[const]
    lines = text.split("\n")
    pos = text.find(old)
    if pos < 0 or text.count(old) != 1:
        print(f"[{k}] OLD NOT UNIQUE/FOUND in 8471c092 {const}: count={text.count(old)}")
        problems += 1
        continue
    start = text[:pos].count("\n") + 1
    end = start + old.count("\n")
    if kind == "WIN":
        a, b, first, rest, width = int(blk["head"][2]), int(blk["head"][3]), prefix(blk["head"][4]), prefix(blk["head"][5]), int(blk["head"][6])
        # old text must start at the start of line a (a whole-line window)
        whole = pos == 0 or text[pos - 1] == "\n"
        tail_ok = (pos + len(old) == len(text)) or text[pos + len(old)] == "\n"
        print(f"[{k}] WIN {const} asked {a}-{b}, old text at {start}-{end} (whole lines: {whole and tail_ok}), width {width}, first {first!r} rest {rest!r}")
        if start != a:
            print(f"    START MISMATCH: spec {a}, found {start}")
            problems += 1
        # re-join exactly as the generator does
        parts = [lines[start - 1][len(first):]] + [ln[len(rest):] for ln in lines[start:end]]
        joined = " ".join(p.strip() for p in parts)
        for o, n in pairs_of(blk["body"]):
            c = joined.count(o)
            if c != 1:
                print(f"    PHRASE COUNT {c}: {o[:80]!r}")
                problems += 1
            joined = joined.replace(o, n, 1)
        exp_words = joined.split()
        nls = new.split("\n")
        got_words = " ".join([nls[0][len(first):]] + [ln[len(rest):] for ln in nls[1:]]).split()
        if exp_words != got_words:
            problems += 1
            print("    WORDS DIFFER from old+phrases")
            import difflib

            sm = difflib.SequenceMatcher(None, exp_words, got_words, autojunk=False)
            for tag, i1, i2, j1, j2 in sm.get_opcodes():
                if tag != "equal":
                    print(f"      {tag}: {' '.join(exp_words[i1:i2])!r} -> {' '.join(got_words[j1:j2])!r}")
        else:
            print(f"    words: old+phrases == new ({len(got_words)} words)")
        # old lines' backtick parity
        old_odd = [start + i for i, ln in enumerate(old.split("\n")) if ln.count("`") % 2]
        if old_odd:
            print(f"    old lines with odd backticks: {old_odd}")
        nl = new.split("\n")
        for i, ln in enumerate(nl):
            want = first if i == 0 else rest
            bad_ind = not ln.startswith(want) or (len(ln) > len(want) and ln[len(want)] == " ")
            if bad_ind:
                print(f"    new line {i + 1}: BAD INDENT {ln[:60]!r}")
                problems += 1
            if len(ln) > width:
                print(f"    new line {i + 1}: WIDTH {len(ln)} > {width}")
                problems += 1
            if ln.count("`") % 2:
                print(f"    new line {i + 1}: ODD BACKTICKS ({ln.count('`')}) {ln[:100]!r}")
            if i > 0 and re.match(r"([-*+] |#|\d+[.)] |>|\|)", ln[len(rest):]):
                print(f"    new line {i + 1}: CONTINUATION OPENS A BLOCK {ln[:80]!r}")
                problems += 1
        # paragraph continuation after the window
        nxt = lines[end] if end < len(lines) else ""
        cont = bool(nxt.strip()) and nxt.startswith(rest) and (len(nxt) <= len(rest) or nxt[len(rest)] != " ") and not re.match(r"(- |\d+\. |#|\||> )", nxt[len(rest):])
        print(f"    new: {len(nl)} lines, widest {max(len(x) for x in nl)}, last {len(nl[-1])} ({len(nl[-1]) / width:.0%}); next file line {end + 1} continues paragraph: {cont}")
    else:
        print(f"[{k}] EXACT {const} old at {start}-{end} ({old.count(chr(10)) + 1} lines) -> new {new.count(chr(10)) + 1} lines")
        for i, ln in enumerate(new.split("\n")):
            ind = len(ln) - len(ln.lstrip(" "))
            odd = " ODD-BACKTICKS" if ln.count("`") % 2 else ""
            print(f"    new {i + 1:3d} [{ind:2d}] ({len(ln):3d}){odd} {ln[ind:ind + 70]!r}")
print(f"problems: {problems}")
