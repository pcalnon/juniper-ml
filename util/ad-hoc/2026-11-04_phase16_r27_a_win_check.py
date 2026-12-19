# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27A (replay and re-derivation of round 26's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o, its two hand-archived gate scripts and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'win_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R27A: check round 26's spec windows independently of the builder.

For every GROW block of r26_spec_src.txt, take the matching EXACT block of r26_spec.txt and check, against the
file as it was at 1956d8d9 (x1956/):
  - the old text is the file's lines a..end verbatim, and unique;
  - every asked line a..b has the window's prefix, and no line after the first opens a list item, heading,
    table row, quote, fence or HTML block (a merged item);
  - the new text holds the old words with only the block's phrase pairs applied (token lists equal);
  - every new line has its prefix (first / rest), no extra space after it, is within the width, holds an even
    number of backticks where the old lines did (no split code span), and no continuation line opens a block;
  - the window's stop: the next line's kind (blank, other prefix, block opener) or, for a 'full' stop, the last
    line at >= 80% of the width with the next line's first token not fitting;
  - a window-start seam: the line before the window, if in the same paragraph, could take the first new token;
  - a window-end seam: the last new line could take the next line's first token.
Also checks SUBLINES blocks: only the named phrases changed, and each inserted line starts with the indentation
of the line it continues.
Usage: python3 win_check.py <spec_src> <spec> <tree> FILECONST=path ...
"""
import re
import sys
from pathlib import Path

OPEN = re.compile(r"([-*+] |#{1,6}(?: |$)|\d+[.)] |\||>|```|~~~|<[A-Za-z!/?])")


def toks(text):
    out, cur, span = [], "", False
    for ch in text:
        if ch == "`":
            span = not span
        if ch == " " and not span:
            if cur:
                out.append(cur)
            cur = ""
        else:
            cur += ch
    if cur:
        out.append(cur)
    return out


def pre(t):
    return "> " if t == "q" else " " * int(t)


def parse(path):
    blocks, cur = [], None
    for line in Path(path).read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@ "):
            head, _, comment = line[3:].partition(" | ")
            cur = {"head": head.split(), "comment": comment, "body": []}
            blocks.append(cur)
        elif cur is not None:
            cur["body"].append(line)
    return blocks


def exact_parts(body):
    while body and not body[-1].strip():
        body = body[:-1]
    i, j = body.index("<<<"), body.index(">>>")
    new = body[j + 1:]
    tail = None
    if new and new[-1].startswith("{{+ "):
        tail = new[-1]
        new = new[:-1]
    return body[i + 1:j], new, tail


def main():
    src, spec, tree = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    files = dict(a.split("=", 1) for a in sys.argv[4:])
    texts = {c: (tree / p).read_text(encoding="utf-8").split("\n") for c, p in files.items()}
    sblocks = parse(src)
    eblocks = parse(spec)
    assert len(sblocks) == len(eblocks), (len(sblocks), len(eblocks))
    for sb, eb in zip(sblocks, eblocks):
        kind, const = sb["head"][0], sb["head"][1]
        lines = texts[const]
        whole = "\n".join(lines)
        old, new, tail = exact_parts(eb["body"])
        probs = []
        if whole.count("\n".join(old)) != 1:
            probs.append(f"old text occurs {whole.count(chr(10).join(old))} times")
        pairs = []
        for ln in sb["body"]:
            if ln.startswith("<<< "):
                pairs.append([ln[4:], None])
            elif ln.startswith(">>> "):
                pairs[-1][1] = ln[4:]
        if kind == "EXACT":
            print(f"{const:12s} EXACT: old {len(old)} new {len(new)} tail {tail}; old==new: {old == new}")
            continue
        a, b = int(sb["head"][2]), int(sb["head"][3])
        if old != lines[a - 1:a - 1 + len(old)]:
            probs.append("old text is not the file's lines from a")
        end = a - 1 + len(old)
        if kind == "SUBLINES":
            t = "\n".join(old)
            for po, pn in pairs:
                t = t.replace(po, pn.replace("\\n", "\n"), 1)
            if t.split("\n") != new:
                probs.append("SUBLINES new != old with pairs applied")
            # indentation of inserted lines vs neighbours
            inds = sorted({len(x) - len(x.lstrip(" ")) for x in old})
            ninds = [len(x) - len(x.lstrip(" ")) for x in new]
            print(f"{const:12s} SUBLINES {a}-{b}: {len(old)} -> {len(new)}; old indents {inds}; new indents {ninds}; widest {max(len(x) for x in new)}; {probs or 'OK'}")
            continue
        first, rest, width = pre(sb["head"][4]), pre(sb["head"][5]), int(sb["head"][6])
        # asked lines' prefixes and openers
        for k in range(a, end + 1):
            ln = lines[k - 1]
            want = first if k == a else rest
            if not ln.startswith(want):
                probs.append(f"line {k} lacks prefix {want!r}")
            body = ln[len(want):]
            if want != "> " and body.startswith(" "):
                probs.append(f"line {k} has extra indent")
            if k > a and (OPEN.match(body) or not body.strip()):
                probs.append(f"line {k} opens a block or is blank: {body[:30]!r}")
        joined_old = " ".join([lines[a - 1][len(first):].strip()] + [lines[k - 1][len(rest):].strip() for k in range(a + 1, end + 1)])
        exp = joined_old
        for po, pn in pairs:
            if exp.count(po) != 1:
                probs.append(f"phrase count {exp.count(po)}: {po[:40]!r}")
            exp = exp.replace(po, pn, 1)
        joined_new = " ".join([new[0][len(first):].strip()] + [x[len(rest):].strip() for x in new[1:]])
        if toks(exp) != toks(joined_new):
            probs.append("new words != old words with pairs applied")
        for i, x in enumerate(new):
            want = first if i == 0 else rest
            if not x.startswith(want) or (want != "> " and x[len(want):].startswith(" ")) or (want == "> " and x[2:].startswith(" ")):
                probs.append(f"new line {i} prefix wrong")
            if len(x) > width:
                probs.append(f"new line {i} over width {len(x)}")
            if i > 0 and OPEN.match(x[len(rest):]):
                probs.append(f"new line {i} opens a block: {x[len(rest):][:20]!r}")
            if x.count("`") % 2 and not any(o.count("`") % 2 for o in old):
                probs.append(f"new line {i} odd backticks")
        oldodd = [k for k in range(a, end + 1) if lines[k - 1].count("`") % 2]
        # stop
        nxt = lines[end] if end < len(lines) else None
        stop = "eof"
        if nxt is not None:
            nb = nxt[len(rest):] if nxt.startswith(rest) else None
            if nb is None or not nb.strip() or nb.startswith(" ") or OPEN.match(nb) or (not rest and nb.startswith("#")):
                stop = f"paragraph end (next {nxt[:40]!r})"
            else:
                t0 = toks(nb.strip())[0]
                fits = len(new[-1]) + 1 + len(t0) <= width
                full = len(new[-1]) >= 0.8 * width
                stop = f"continues: last {len(new[-1])} (80%={0.8 * width:.1f}) next tok {t0[:25]!r} ({len(t0)}) fits={fits}"
                if fits:
                    probs.append("window-end seam: next token fits on last line")
                if not full:
                    probs.append("last line under 80% though the paragraph continues")
        # start seam
        seam = ""
        if a > 1 and first == rest:
            prev = lines[a - 2]
            pb = prev[len(rest):] if prev.startswith(rest) else None
            item = re.match(r"^ *(?:[-*+]|\d+[.)]) ", prev)
            same = (pb is not None and pb.strip()) or (item and len(item.group(0)) == len(rest))
            t0 = toks(joined_new)[0]
            if same and len(prev) + 1 + len(t0) <= width:
                probs.append(f"window-start seam: line {a - 1} ({len(prev)}) could take {t0!r}")
            seam = f"prev {a - 1} ({len(prev)}) same-para={bool(same)}"
        elif a > 1:
            seam = f"first-line window; prev {lines[a - 2][:30]!r}"
        print(f"{const:12s} GROW {a}-{end} (asked {b}) {len(old)}->{len(new)} widest {max(len(x) for x in new)} last {len(new[-1])} | stop: {stop} | {seam} | old odd-backtick lines {oldodd} | {probs or 'OK'}")


if __name__ == "__main__":
    main()
