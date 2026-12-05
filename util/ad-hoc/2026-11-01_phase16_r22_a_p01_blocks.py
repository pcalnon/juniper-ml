# Archived 2026-11-01: Phase 16 review, round 22, Lane 16P-R22A (replay and re-derivation of round 21's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p01_blocks.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R22A probe 01: locate each of round 21's 45 substitutions in the frozen files and check its shape.

For every block of round 21's spec source (in order, matched to the pass's SUBS by position):
- the old text occurs once in 5c27a3a6's file (base) and the frozen file holds the new text where the pass put it;
- GROW blocks: the new text's words equal the old text's words with only the block's phrase pairs applied
  (joined as the builder joins: each line's text after its prefix, stripped, one space between);
  every new line carries the block's prefix (first / rest), and no continuation line opens a block;
  backtick parity per line (old vs new), and any line over the block's width;
  seams: a line inside the new text, or the line before / after it, that could take the next line's first token.
- SUBLINES blocks: the changed lines and their indentation against their neighbours.

Usage: python3 p01_blocks.py <base root> <frozen root> <pass.py> <spec_src.txt> <out file>
"""

import importlib.util
import re
import sys
from pathlib import Path

OPENS = re.compile(r"([-*+] |#{1,6}(?: |$)|\d+[.)] |\||> |```|~~~)")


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


def parse_spec(path):
    blocks, cur = [], None
    for line in Path(path).read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@ "):
            head, _, comment = line[3:].partition(" | ")
            cur = {"head": head.split(), "comment": comment.strip(), "body": []}
            blocks.append(cur)
        elif cur is not None:
            cur["body"].append(line)
    for blk in blocks:
        pairs = []
        for line in blk["body"]:
            if line.startswith("<<< "):
                pairs.append([line[4:], None])
            elif line.startswith(">>> "):
                pairs[-1][1] = line[4:]
        blk["pairs"] = pairs
    return blocks


def show(lines, a, b, out):
    for n in range(max(1, a), min(len(lines), b) + 1):
        s = lines[n - 1]
        ind = len(s) - len(s.lstrip(" "))
        out.append(f"{n:6d} [{ind:2d}] ({len(s):3d}) {s.lstrip(' ')}")


def is_cont(line, rest):
    """Is ``line`` a continuation line of a paragraph whose continuation prefix is ``rest``?"""
    if not line.startswith(rest):
        return False
    body = line[len(rest):]
    if not body.strip() or body[0] == " ":
        return False
    if OPENS.match(body):
        return False
    return True


def seam(prev, nxt, rest, width):
    body = nxt[len(rest):]
    t0 = tokens(body.strip())[0]
    return len(prev) + 1 + len(t0) <= width, t0


def main():
    base_root, frozen_root, pass_py, spec_src, out_path = (Path(a) for a in sys.argv[1:6])
    spec = importlib.util.spec_from_file_location("pass21", pass_py)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    subs = mod.SUBS
    blocks = parse_spec(spec_src)
    out = []
    if len(blocks) != len(subs):
        out.append(f"COUNT MISMATCH blocks={len(blocks)} subs={len(subs)}")
    # simulate the pass, tracking each substitution's new-text offsets
    texts, recs = {}, []
    for k, (path, old, new) in enumerate(subs):
        if path not in texts:
            texts[path] = (base_root / path).read_text(encoding="utf-8")
        t = texts[path]
        o = t.find(old)
        assert t.count(old) == 1, (k, path)
        for r in recs:
            if r["path"] == path:
                if r["off"] >= o + len(old):
                    r["off"] += len(new) - len(old)
                elif r["off"] + r["len"] > o:
                    out.append(f"OVERLAP sub {k} with sub {r['k']}")
        texts[path] = t[:o] + new + t[o + len(old):]
        base_t = (base_root / path).read_text(encoding="utf-8")
        recs.append({"k": k, "path": path, "off": o, "len": len(new), "base_line": base_t[: base_t.find(old)].count("\n") + 1, "old_lines": old.count("\n") + 1})
    for path, t in texts.items():
        fz = (frozen_root / path).read_text(encoding="utf-8")
        out.append(f"FROZEN-EQUAL {path}: {fz == t}")
    issues = 0
    for k, (blk, r) in enumerate(zip(blocks, recs)):
        path, old, new = subs[k]
        fz = texts[path]
        flines = fz.split("\n")
        start = fz[: r["off"]].count("\n") + 1
        end = start + new.count("\n")
        kind = blk["head"][0]
        out.append("")
        out.append(f"=== sub {k} {kind} {blk['head'][1:]} base {r['base_line']}-{r['base_line'] + r['old_lines'] - 1} -> frozen {start}-{end} | {blk['comment'][:100]}")
        if kind == "GROW":
            first, rest, width = prefix(blk["head"][4]), prefix(blk["head"][5]), int(blk["head"][6])
            olines, nlines = old.split("\n"), new.split("\n")
            ojoined = " ".join([olines[0][len(first):].strip()] + [ln[len(rest):].strip() for ln in olines[1:]])
            for po, pn in blk["pairs"]:
                c = ojoined.count(po)
                if c != 1:
                    out.append(f"  PAIR-COUNT {c}: {po[:80]!r}")
                    issues += 1
                ojoined = ojoined.replace(po, pn, 1)
            njoined = " ".join([nlines[0][len(first):].strip()] + [ln[len(rest):].strip() for ln in nlines[1:]])
            if tokens(ojoined) != tokens(njoined):
                out.append("  WORDS-DIFFER")
                issues += 1
            # raw whitespace runs inside the joined text (a double space outside a span would be lost by tokens())
            if "  " in re.sub(r"`[^`]*`", "X", njoined):
                out.append("  DOUBLE-SPACE outside spans in new text")
            if "  " in re.sub(r"`[^`]*`", "X", ojoined):
                out.append("  DOUBLE-SPACE outside spans in old text (joined, pairs applied)")
            # the raw new lines: a double space anywhere after the prefix, outside spans
            for i, ln in enumerate(nlines):
                body = ln[len(first if i == 0 else rest):]
                if "  " in re.sub(r"`[^`]*`", "X", body):
                    out.append(f"  RAW-DOUBLE-SPACE line {start + i}")
            for i, ln in enumerate(nlines):
                want = first if i == 0 else rest
                if not ln.startswith(want) or (len(ln) > len(want) and ln[len(want)] == " "):
                    out.append(f"  PREFIX line {start + i}: {ln[:40]!r}")
                    issues += 1
                if i > 0 and OPENS.match(ln[len(rest):]):
                    out.append(f"  OPENS line {start + i}: {ln[len(rest):][:40]!r}")
                    issues += 1
                if not rest and i > 0 and ln.startswith("#"):
                    out.append(f"  COL0-HASH line {start + i}")
                if len(ln) > width:
                    out.append(f"  OVER line {start + i}: {len(ln)} > {width}")
            for i, ln in enumerate(olines):
                if i > 0 and OPENS.match(ln[len(rest):]):
                    out.append(f"  OLD-OPENS base line {r['base_line'] + i}: {ln[len(rest):][:40]!r}")
                    issues += 1
            oodd = [r["base_line"] + i for i, ln in enumerate(olines) if ln.count("`") % 2]
            nodd = [start + i for i, ln in enumerate(nlines) if ln.count("`") % 2]
            if oodd or nodd:
                out.append(f"  ODD-BACKTICKS old {oodd} new {nodd}")
            # seams inside the new text
            for i in range(len(nlines) - 1):
                ok, t0 = seam(nlines[i], nlines[i + 1], rest, width)
                if ok:
                    out.append(f"  SEAM-IN line {start + i} ({len(nlines[i])}) could take {t0!r}")
                    issues += 1
            # seam at the end: the frozen line after the block
            if end < len(flines):
                nxt = flines[end]
                if is_cont(nxt, rest):
                    ok, t0 = seam(nlines[-1], nxt, rest, width)
                    out.append(f"  END-NEXT line {end + 1} is a continuation; seam={ok} ({len(nlines[-1])} + {t0!r})")
                    if ok:
                        issues += 1
            # seam at the start: the frozen line before the block, when the block's first line is a continuation
            if start > 1 and first == rest:
                prev = flines[start - 2]
                if prev.strip() and (prev.startswith(rest) or rest == ""):
                    ok, t0 = seam(prev, nlines[0], rest, width)
                    out.append(f"  START-PREV line {start - 1} ({len(prev)}); seam={ok} with {t0!r}")
                    if ok:
                        issues += 1
            show(flines, start - 1, end + 1, out)
        elif kind == "SUBLINES":
            show(flines, start - 1, end + 1, out)
        else:
            show(flines, start - 1, min(start + 3, end + 1), out)
    out.append("")
    out.append(f"ISSUES {issues}")
    Path(out_path).write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"wrote {out_path}; issues {issues}")


if __name__ == "__main__":
    main()
