# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'wincheck.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R36A probe: re-derive every GROW / SUBLINES window of a frozen pass from the rule, independently of the
builder's output.

Usage: python3 -B wincheck.py <pass.py> <spec source> <base root>

<pass.py> is loaded only for its module constants and SUBS (its main() is not run). <spec source> is the builder's
source (``@@ KIND CONST args | comment`` blocks with ``<<< old`` / ``>>> new`` phrase pairs). <base root> holds the
pass's files, at their relative paths, as they were before the pass. For each block, in order (block i is SUBS[i]):

- the old text must be the base file's lines first..end verbatim (end >= the asked last line), and unique in its file;
- GROW: the joined old text (each line's text after its prefix, stripped, one space between) with the block's phrase
  pairs applied, each phrase occurring once, must equal the joined new text; SUBLINES: the old lines with the pairs
  applied in place must equal the new lines;
- GROW: every new line must carry its prefix and fit the width; each line but the last must be full (the next line's
  first token would not fit on it), else the wrap is not greedy at the width; no continuation line may open a block;
- GROW: the stop at the grown end must hold (paragraph end, next block, or a last line of at least 80% of the width
  that the next line's first token would not fit on), and must not have held at any earlier end from the asked last
  line on (minimality), wrapping each candidate by this script's own greedy wrap;
- GROW: if the window starts on a continuation line, whether the new first token would fit on the line before it.

Writes nothing. Prints one line per block and a line per defect.
"""

import importlib.util
import re
import sys
from pathlib import Path

BLOCK_OPEN = re.compile(r"([-*+] |#{1,6}(?: |$)|\d+[.)] |\||>|```|~~~|<[A-Za-z!/?])")


def toks(text):
    # Split on spaces outside backtick code spans: a code span with the punctuation touching it is one token.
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


def greedy(text, width, first, rest):
    lines, cur = [], None
    for t in toks(text):
        if cur is None:
            cur = first + t
        elif len(cur) + 1 + len(t) <= width:
            cur += " " + t
        else:
            lines.append(cur)
            cur = rest + t
    lines.append(cur if cur is not None else first)
    return lines


def opens_block(body, rest):
    return bool(BLOCK_OPEN.match(body)) or (not rest and body.startswith("#"))


def wrap_rule(text, width, first, rest):
    for w in range(width, width - 11, -1):
        out = greedy(text, w, first, rest)
        if not any(opens_block(ln[len(rest):], rest) for ln in out[1:]):
            return out, w
    return None, None


def pre(tok):
    return "> " if tok == "q" else " " * int(tok)


def joined(lines, first, rest):
    return " ".join([lines[0][len(first):].strip()] + [ln[len(rest):].strip() for ln in lines[1:]])


def para_end(line, rest):
    if line is None:
        return True
    body = line[len(rest):]
    return (not line.startswith(rest)) or (not body.strip()) or body[0] == " " or opens_block(body, rest)


def load_pass(path):
    spec = importlib.util.spec_from_file_location("frozen_pass", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    consts = {k: v for k, v in vars(mod).items() if k.isupper() and isinstance(v, str) and "/" in v}
    return mod.SUBS, consts


def parse_src(path):
    blocks = []
    for line in Path(path).read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@ "):
            head = line[3:].partition(" | ")[0].split()
            blocks.append({"head": head, "pairs": []})
        elif blocks and line.startswith("<<< "):
            blocks[-1]["pairs"].append([line[4:], None])
        elif blocks and line.startswith(">>> "):
            blocks[-1]["pairs"][-1][1] = line[4:]
    return blocks


def main():
    subs, consts = load_pass(sys.argv[1])
    blocks = parse_src(sys.argv[2])
    root = Path(sys.argv[3])
    path_of = {c: p for c, p in consts.items()}
    starts = {}
    for b in blocks:
        if b["head"][0] in ("GROW", "WIN", "SUBLINES"):
            starts.setdefault(b["head"][1], []).append(int(b["head"][2]))
    if len(blocks) != len(subs):
        print(f"DEFECT: {len(blocks)} source blocks but {len(subs)} substitutions")
    defects = 0
    for i, (b, (spath, old, new)) in enumerate(zip(blocks, subs)):
        kind, const = b["head"][0], b["head"][1]
        if path_of.get(const) != spath:
            print(f"DEFECT block {i}: source const {const} is not SUBS path {spath}")
            defects += 1
        flines = (root / spath).read_text(encoding="utf-8").split("\n")
        whole = "\n".join(flines)
        if whole.count(old) != 1:
            print(f"DEFECT block {i}: old text occurs {whole.count(old)} times in {spath}")
            defects += 1
            continue
        start = whole[: whole.index(old)].count("\n") + 1
        olines = old.split("\n")
        end = start + len(olines) - 1
        if kind not in ("GROW", "SUBLINES"):
            print(f"[{i}] {const} {kind}: old at {start}-{end} ({len(olines)} lines), new {len(new.split(chr(10)))} lines")
            continue
        a, last = int(b["head"][2]), int(b["head"][3])
        msg = []
        if start != a:
            msg.append(f"starts at {start}, asked {a}")
        if end < last:
            msg.append(f"ends at {end} before the asked {last}")
        if kind == "SUBLINES":
            t = old
            for po, pn in b["pairs"]:
                if t.count(po) != 1:
                    msg.append(f"phrase occurs {t.count(po)} times: {po[:60]!r}")
                t = t.replace(po, pn.replace("\\n", "\n"), 1)
            if t != new:
                msg.append("new lines are not the old with the pairs applied")
            print(f"[{i}] {const} SUBLINES {start}-{end}: pairs {len(b['pairs'])}; " + ("; ".join(msg) if msg else "ok"))
            defects += len(msg)
            continue
        first, rest, width = pre(b["head"][4]), pre(b["head"][5]), int(b["head"][6])
        maxend = int(b["head"][7]) if len(b["head"]) > 7 else None
        nlines = new.split("\n")
        for k, ln in enumerate(olines):
            want = first if k == 0 else rest
            if not ln.startswith(want):
                msg.append(f"old line {start + k} lacks its prefix")
        text = joined(olines, first, rest)
        applied = text
        for po, pn in b["pairs"]:
            n = applied.count(po)
            if n != 1:
                msg.append(f"phrase occurs {n} times in the grown window: {po[:60]!r}")
            applied = applied.replace(po, pn, 1)
        if any(not ln.startswith(first if k == 0 else rest) for k, ln in enumerate(nlines)):
            msg.append("a new line lacks its prefix")
        if joined(nlines, first, rest) != applied:
            msg.append("new words are not the old words with only the pairs applied")
        if max(len(x) for x in nlines) > width:
            msg.append(f"a new line is over {width}")
        nongreedy = [k for k in range(len(nlines) - 1) if len(nlines[k]) + 1 + len(toks(nlines[k + 1][len(rest):].strip())[0]) <= width]
        if nongreedy:
            msg.append(f"not greedy at {width} after new lines {[k + 1 for k in nongreedy]}")
        if any(opens_block(ln[len(rest):], rest) for ln in nlines[1:]):
            msg.append("a continuation line opens a block")
        mine, w_used = wrap_rule(applied, width, first, rest)
        if mine != nlines:
            msg.append(f"my wrap of the grown window differs (width used {w_used})")
        nexts = [s for s in starts[const] if s > a]
        limit = min(nexts) - 1 if nexts else len(flines)
        if maxend is not None and maxend < limit:
            limit = maxend

        def stop_at(e):
            seg = flines[a - 1 : e]
            t = joined(seg, first, rest)
            for po, pn in b["pairs"]:
                if t.count(po) != 1:
                    return None, "phrase incomplete"
                t = t.replace(po, pn, 1)
            out, _w = wrap_rule(t, width, first, rest)
            if e + 1 > limit or e + 1 > len(flines):
                return out, "limit"
            nxt = flines[e]
            if para_end(nxt, rest):
                return out, "paragraph end"
            if len(out[-1]) >= 0.8 * width and len(out[-1]) + 1 + len(toks(nxt[len(rest):].strip())[0]) > width:
                return out, "full"
            return out, None

        _out, why = stop_at(end)
        if why is None:
            msg.append(f"no stop holds at the grown end {end}")
        early = [e for e in range(last, end) if stop_at(e)[1] not in (None, "phrase incomplete")]
        if early:
            msg.append(f"a stop already held at {early}")
        seam = ""
        if a > 1 and first == rest:
            prev = flines[a - 2]
            item = re.match(r"^ *(?:[-*+]|\d+[.)]) ", prev)
            same = (prev.startswith(rest) and prev[len(rest):].strip()) or (item and len(item.group(0)) == len(rest))
            t0 = toks(nlines[0][len(first):].strip())[0]
            if same and len(prev) + 1 + len(t0) <= width:
                seam = f"; START SEAM: line {a - 1} ({len(prev)}) could take {t0!r}"
        lens = [len(x) for x in nlines]
        print(f"[{i}] {const} GROW {start}-{end} (asked {a}-{last}): {len(olines)} -> {len(nlines)} lines, widest {max(lens)}, last {lens[-1]}, stop {why}{seam}; " + ("; ".join(msg) if msg else "ok"))
        defects += len(msg)
    print(f"{defects} defects")


if __name__ == "__main__":
    main()
