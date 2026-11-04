#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 25, Lane 16P-R25A (replay and re-derivation of round 24's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p03_windows.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R25A probe 03: check every block of round 24's spec independently of the builder.

For each GROW block of r24_spec_src.txt, with its EXACT block in r24_spec.txt and the file at da8a682d:
  - the old lines are the file's lines a..end verbatim (and the line range is reported);
  - why the window stopped where it did, re-derived from the file's next line;
  - the new text's words equal the old text's words with the block's phrase pairs applied (whitespace split);
  - every new line's prefix (first / rest) is exact, with no extra space after it;
  - no new line is over the width; no new line has an odd backtick count (a split code span);
  - no continuation line opens a block (list item, heading, table row, quote, fence, HTML);
  - window-start seam: the line before (same paragraph) could take the new first token;
  - window-end seam: the new last line could take the next line's first token (same paragraph);
  - inner short lines: a new line (not last) that could take the next new line's first token.
For SUBLINES blocks: the new lines equal the old lines with the pairs applied (\\n starting a line), and each
inserted line's indentation is reported against its neighbours.
Usage: python3 p03_windows.py <spec_src> <spec> <root_da8a> FILECONST=path ...
"""
import re
import sys
from pathlib import Path

OPENS = re.compile(r"([-*+] |#{1,6}(?: |$)|\d+[.)] |\||>|```|~~~|<[A-Za-z!/?])")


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


def parse(path):
    blocks, cur = [], None
    for line in Path(path).read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@ "):
            head, _, comment = line[3:].partition(" | ")
            cur = {"head": head.split(), "comment": comment.strip(), "body": []}
            blocks.append(cur)
        elif cur is not None:
            cur["body"].append(line)
    return blocks


def exact_parts(body):
    body = list(body)
    while body and not body[-1].strip():
        body.pop()
    i, j = body.index("<<<"), body.index(">>>")
    old, new = body[i + 1 : j], body[j + 1 :]
    tail = None
    if new and new[-1].startswith("{{+ "):
        tail = new.pop()
    return old, new, tail


src_blocks = parse(sys.argv[1])
spec_blocks = parse(sys.argv[2])
root = Path(sys.argv[3])
files = dict(a.split("=", 1) for a in sys.argv[4:])
texts = {c: (root / p).read_text(encoding="utf-8").split("\n") for c, p in files.items()}
assert len(src_blocks) == len(spec_blocks), (len(src_blocks), len(spec_blocks))

for n, (sb, eb) in enumerate(zip(src_blocks, spec_blocks)):
    kind, const = sb["head"][0], sb["head"][1]
    lines = texts[const]
    old, new, tail = exact_parts(eb["body"])
    joined_file = "\n".join(lines)
    pos = joined_file.find("\n".join(old))
    start_line = joined_file[:pos].count("\n") + 1
    end_line = start_line + len(old) - 1
    verbatim = lines[start_line - 1 : end_line] == old and joined_file.count("\n".join(old)) == 1
    pairs = []
    for line in sb["body"]:
        if line.startswith("<<< "):
            pairs.append([line[4:], None])
        elif line.startswith(">>> "):
            pairs[-1][1] = line[4:]
    print(f"== block {n}: {kind} {const} src {' '.join(sb['head'][2:])}; old = {const} :{start_line}-{end_line} verbatim+unique={verbatim}; {len(old)} -> {len(new)} lines{' + ' + tail if tail else ''}")
    if kind == "EXACT":
        print(f"   EXACT old==new prefix: {new[: len(old)] == old}")
        continue
    if kind == "SUBLINES":
        t = "\n".join(old)
        for po, pn in pairs:
            t = t.replace(po, pn.replace("\\n", "\n"), 1)
        print(f"   SUBLINES pairs applied reproduce new: {t.split(chr(10)) == new}")
        for k, ln in enumerate(new):
            ind = len(ln) - len(ln.lstrip(" "))
            if ln not in old:
                print(f"   new line {k} ind {ind} len {len(ln)} (old lines' inds: {sorted(set(len(o) - len(o.lstrip(' ')) for o in old))}): {ln[:80]!r}")
        continue
    a, b = int(sb["head"][2]), int(sb["head"][3])
    first, rest, width = prefix(sb["head"][4]), prefix(sb["head"][5]), int(sb["head"][6])
    print(f"   asked {a}-{b}, grown to {end_line}; starts at asked a: {start_line == a}")
    # words
    otext = " ".join([old[0][len(first):].strip()] + [ln[len(rest):].strip() for ln in old[1:]])
    for po, pn in pairs:
        if otext.count(po) != 1:
            print(f"   PHRASE COUNT {otext.count(po)}: {po[:60]!r}")
        otext = otext.replace(po, pn, 1)
    ntext = " ".join([new[0][len(first):].strip()] + [ln[len(rest):].strip() for ln in new[1:]])
    print(f"   words equal (pairs applied): {otext.split() == ntext.split()}; exact text equal: {otext == ntext}")
    # prefixes
    bad = []
    for k, ln in enumerate(new):
        want = first if k == 0 else rest
        if not ln.startswith(want) or (len(ln) > len(want) and ln[len(want)] == " " and want != "> ") or (want == "> " and ln[2:3] == " "):
            bad.append(k)
    print(f"   prefix errors: {bad}; old first-line prefix ok: {old[0].startswith(first)}")
    over = [(k, len(ln)) for k, ln in enumerate(new) if len(ln) > width]
    odd = [k for k, ln in enumerate(new) if ln.count("`") % 2]
    oddold = [k for k, ln in enumerate(old) if ln.count("`") % 2]
    print(f"   over width {width}: {over}; odd-backtick new lines: {odd} (old: {oddold})")
    opn = [k for k, ln in enumerate(new[1:], 1) if OPENS.match(ln[len(rest):]) or (not rest and ln.startswith("#"))]
    print(f"   continuation lines opening a block: {opn}")
    # start seam
    if start_line > 1:
        prev = lines[start_line - 2]
        tok0 = tokens(ntext)[0]
        same = prev.startswith(rest) and prev[len(rest):].strip() and not (first != rest)
        item = re.match(r"^ *(?:[-*+]|\d+[.)]) ", prev)
        same_item = bool(item) and len(item.group(0)) == len(rest)
        if first == rest and (same or same_item):
            fits = len(prev) + 1 + len(tok0) <= width
            print(f"   start: prev :{start_line - 1} len {len(prev)} same paragraph; first token {tok0!r} ({len(tok0)}) fits: {fits}")
        else:
            print(f"   start: prev :{start_line - 1} len {len(prev)} not a continuation (first {first!r} rest {rest!r}): {prev[:60]!r}")
    # end seam
    nxt = lines[end_line] if end_line < len(lines) else None
    if nxt is None:
        print("   end: end of file")
    else:
        body = nxt[len(rest):] if nxt.startswith(rest) else None
        cont = body is not None and body.strip() and body[0] != " " and not (OPENS.match(body) or (not rest and body.startswith("#")))
        if cont:
            t0 = tokens(body.strip())[0]
            fits = len(new[-1]) + 1 + len(t0) <= width
            print(f"   end: next :{end_line + 1} continues the paragraph; last new len {len(new[-1])} ({len(new[-1]) / width:.0%}); next token {t0!r} ({len(t0)}) fits: {fits}; next line len {len(nxt)}")
        else:
            print(f"   end: next :{end_line + 1} is not a continuation: {nxt[:70]!r}; last new len {len(new[-1])}")
    inner = []
    for k in range(len(new) - 1):
        t0 = tokens(new[k + 1][len(rest):])[0]
        if len(new[k]) + 1 + len(t0) <= width:
            inner.append((k, len(new[k]), t0))
    print(f"   inner short lines (next token would fit): {inner}")
