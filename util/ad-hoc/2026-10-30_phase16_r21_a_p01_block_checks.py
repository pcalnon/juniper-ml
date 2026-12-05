# Archived 2026-10-30: Phase 16 review, round 21, Lane 16P-R21A (replay and re-derivation of round 20's generated pass, its spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p01_block_checks.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R21A probe 1: check every GROW and SUBLINES block of round 20's spec against bc31fc3c's files.

For each GROW block: the old text is the file's lines verbatim; the new text joins to exactly the old words with only
the phrase pairs applied; each new line keeps the block's prefixes (no extra space after the prefix); no line is over
the width; no line holds an odd count of backticks; no old continuation line opened a list item, heading, table row or
quote; the window's stop reason; whether the new lines equal a correct span-safe greedy wrap (the first prefix handled
as the other prefixes are); and a short last line where the next block begins in the same paragraph.
For each SUBLINES block: only the named phrases changed, and each inserted line's indentation against its neighbours.

Usage: python3 p01_block_checks.py <spec src> <spec out> <base root> FILECONST=path ...
"""

import re
import sys
from pathlib import Path

OPENS = re.compile(r"([-*+] |#|\d+[.)] |\||> )")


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


def good_wrap(text, width, first, rest):
    """Greedy span-safe wrap with the first prefix treated as the rest prefix is (no stray space)."""
    lines, cur, empty = [], first, True
    for tok in tokens(text):
        if not empty and len(cur) + 1 + len(tok) > width:
            lines.append(cur)
            cur, empty = rest + tok, False
        else:
            cur = (cur + " " + tok) if not empty else (cur + tok)
            empty = False
    lines.append(cur)
    return lines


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


def pairs_of(body):
    pairs = []
    for line in body:
        if line.startswith("<<< "):
            pairs.append([line[4:], None])
        elif line.startswith(">>> "):
            pairs[-1][1] = line[4:]
    return pairs


def exact_parts(body):
    b = list(body)
    while b and not b[-1].strip():
        b.pop()
    i, j = b.index("<<<"), b.index(">>>")
    new = b[j + 1:]
    tail = None
    if new and new[-1].startswith("{{+ "):
        tail = new.pop()
    return b[i + 1:j], new, tail


def main():
    src, out = sys.argv[1], sys.argv[2]
    root = Path(sys.argv[3])
    files = dict(a.split("=", 1) for a in sys.argv[4:])
    texts = {c: (root / p).read_text(encoding="utf-8").split("\n") for c, p in files.items()}
    sblocks, oblocks = parse(src), parse(out)
    assert len(sblocks) == len(oblocks), (len(sblocks), len(oblocks))
    starts = {}
    for blk in sblocks:
        if blk["head"][0] in ("GROW", "WIN", "SUBLINES"):
            starts.setdefault(blk["head"][1], []).append(int(blk["head"][2]))
    problems = 0
    for k, (sb, ob) in enumerate(zip(sblocks, oblocks)):
        kind, const = sb["head"][0], sb["head"][1]
        lines = texts[const]
        if kind == "EXACT":
            old, new, tail = exact_parts(ob["body"])
            n = "\n".join(lines).count("\n".join(old))
            print(f"[{k:2d}] {const} EXACT copied: old occurs {n} time(s); new {len(new)} lines; tail {tail}")
            continue
        old, new, tail = exact_parts(ob["body"])
        a = int(sb["head"][2])
        end = a + len(old) - 1
        verbatim = lines[a - 1:end] == old
        pairs = pairs_of(sb["body"])
        if kind == "SUBLINES":
            exp = "\n".join(lines[a - 1:end])
            for p_old, p_new in pairs:
                exp = exp.replace(p_old, p_new.replace("\\n", "\n"), 1)
            ok = exp.split("\n") == new
            ind = []
            for i, ln in enumerate(new):
                ind.append(len(ln) - len(ln.lstrip(" ")))
            oind = [len(ln) - len(ln.lstrip(" ")) for ln in old]
            widest = max(len(x) for x in new)
            print(f"[{k:2d}] {const} SUBLINES {a}-{end}: verbatim={verbatim} pairs-only={ok} old-indents={oind} new-indents={ind} widest={widest}")
            if not (verbatim and ok):
                problems += 1
            continue
        first, rest, width = prefix(sb["head"][4]), prefix(sb["head"][5]), int(sb["head"][6])
        nexts = [s for s in starts[const] if s > a]
        limit = min(nexts) - 1 if nexts else len(lines)
        ojoin = " ".join([lines[a - 1][len(first):].strip()] + [ln[len(rest):].strip() for ln in lines[a:end]])
        exp = ojoin
        for p_old, p_new in pairs:
            exp = exp.replace(p_old, p_new, 1)
        njoin = " ".join([new[0][len(first):].strip()] + [ln[len(rest):].strip() for ln in new[1:]])
        words_ok = njoin == exp
        # exact prefixes, no stray space after them
        bad_prefix = []
        for i, ln in enumerate(new):
            want = first if i == 0 else rest
            if not ln.startswith(want) or (len(ln) > len(want) and ln[len(want)] == " "):
                bad_prefix.append(i + 1)
        over = [i + 1 for i, ln in enumerate(new) if len(ln) > width]
        odd_new = [i + 1 for i, ln in enumerate(new) if ln.count("`") % 2]
        odd_old = [a + i for i, ln in enumerate(old) if ln.count("`") % 2]
        opened = [a + i for i, ln in enumerate(old) if i > 0 and (OPENS.match(ln[len(rest):]) or ln[len(rest):].startswith("|"))]
        # stop reason
        last = len(new[-1])
        nxt = end + 1
        if last >= 0.8 * width:
            reason = "80%"
        elif nxt > limit:
            reason = f"next block at {nxt}"
        elif nxt > len(lines):
            reason = "EOF"
        else:
            ln = lines[nxt - 1]
            body = ln[len(rest):]
            if not ln.strip():
                reason = "paragraph end (blank)"
            elif not ln.startswith(rest):
                reason = f"next line prefix differs ({len(ln) - len(ln.lstrip(' '))} sp)"
            elif body[:1] == " ":
                reason = "next line deeper"
            elif OPENS.match(body):
                reason = f"next line opens {body[:3]!r}"
            else:
                reason = "?? should have grown"
        meet = ""
        if reason.startswith("next block") and nxt <= len(lines):
            ln = lines[nxt - 1]
            body = ln[len(rest):]
            if ln.startswith(rest) and body.strip() and body[:1] != " " and not OPENS.match(body):
                meet = f"  SHORT-LINE-WHERE-BLOCKS-MEET (last {last} < {0.8 * width:.1f}; next line {nxt} continues the paragraph)"
        good = good_wrap(exp, width, first, rest)
        same_as_good = good == new
        flag = []
        if not verbatim:
            flag.append("OLD-NOT-VERBATIM")
        if not words_ok:
            flag.append("WORDS-DIFFER")
        if bad_prefix:
            flag.append(f"BAD-PREFIX lines {bad_prefix}")
        if over:
            flag.append(f"OVER lines {over}")
        if odd_new:
            flag.append(f"ODD-BACKTICKS new lines {odd_new} (old odd lines {odd_old})")
        if opened:
            flag.append(f"MERGED-OPENER old lines {opened}")
        if not same_as_good:
            flag.append("DIFFERS-FROM-CORRECT-SPAN-SAFE-WRAP")
        if meet:
            flag.append(meet.strip())
        if flag:
            problems += 1
        print(f"[{k:2d}] {const} GROW {a}-{end} w{width} first={first!r} rest={rest!r}: last {last}, stop: {reason}; {'; '.join(flag) if flag else 'ok'}")
        if not words_ok:
            for i, (x, y) in enumerate(zip(exp, njoin)):
                if x != y:
                    print("      expected:", repr(exp[max(0, i - 40):i + 60]))
                    print("      new     :", repr(njoin[max(0, i - 40):i + 60]))
                    break
        if not same_as_good:
            for i, (x, y) in enumerate(zip(good, new)):
                if x != y:
                    print(f"      line {i + 1} correct: {x!r}")
                    print(f"      line {i + 1} frozen : {y!r}")
                    break
            if len(good) != len(new):
                print(f"      correct wrap has {len(good)} lines, frozen {len(new)}")
    print(f"blocks with a flag: {problems}")


if __name__ == "__main__":
    main()
