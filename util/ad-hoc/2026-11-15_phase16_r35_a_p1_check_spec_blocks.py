# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p1_check_spec_blocks.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R35A, Part 1 item 2: check each block of round 35's pre-launch spec against 57ab577a's files.

Independent of the builder's code: my own span-safe tokenizer, greedy wrap and growth loop, applied to the source
spec's GROW blocks; the spec's EXACT blocks are parsed and compared with what this computes. Also checks each
phrase's count in its asked window, the word identity old -> new but for the pairs, widths, block-opening
continuation lines, window-start and window-end seams, and the EXACT append's position.

Usage: python3 -B p1_check_spec_blocks.py <spec_src> <spec> LEDGER=path H_1025=path PR_DRAFT=path
"""

import re
import sys
from pathlib import Path

OPEN_RE = re.compile(r"([-*+] |#{1,6}(?: |$)|\d+[.)] |\||>|```|~~~|<[A-Za-z!/?])")


def toks(s):
    out, cur, span = [], "", False
    for ch in s:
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
    lines, cur, started = [], first, False
    for t in toks(text):
        if started and len(cur) + 1 + len(t) > width:
            lines.append(cur)
            cur = rest + t
        else:
            cur = (cur + " " + t) if started else (cur + t)
        started = True
    lines.append(cur)
    return lines


def opens_block(body, rest):
    return bool(OPEN_RE.match(body)) or (not rest and body.startswith("#"))


def parse_src(path):
    blocks, cur = [], None
    for line in Path(path).read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@ "):
            head = line[3:].partition(" | ")[0].split()
            cur = {"head": head, "body": []}
            blocks.append(cur)
        elif cur is not None:
            cur["body"].append(line)
    return blocks


def parse_spec(path):
    blocks, cur, part = [], None, None
    for line in Path(path).read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@ EXACT "):
            cur = {"const": line.split()[2], "old": [], "new": []}
            blocks.append(cur)
            part = None
        elif line == "<<<":
            part = "old"
        elif line == ">>>":
            part = "new"
        elif cur is not None and part:
            cur[part].append(line)
    for b in blocks:
        while b["new"] and b["new"][-1] == "":
            b["new"].pop()
    return blocks


def main():
    src, spec = sys.argv[1], sys.argv[2]
    files = dict(a.split("=", 1) for a in sys.argv[3:])
    texts = {c: Path(p).read_text(encoding="utf-8").split("\n") for c, p in files.items()}
    sblocks = parse_src(src)
    eblocks = parse_spec(spec)
    print(f"source blocks {len(sblocks)}, spec EXACT blocks {len(eblocks)}")
    starts = {}
    for b in sblocks:
        if b["head"][0] in ("GROW", "WIN", "SUBLINES"):
            starts.setdefault(b["head"][1], []).append(int(b["head"][2]))
    for i, (sb, eb) in enumerate(zip(sblocks, eblocks)):
        kind, const = sb["head"][0], sb["head"][1]
        lines = texts[const]
        pairs = []
        for ln in sb["body"]:
            if ln.startswith("<<< "):
                pairs.append([ln[4:], None])
            elif ln.startswith(">>> "):
                pairs[-1][1] = ln[4:]
        print(f"\n== block {i}: {' '.join(sb['head'])}")
        if kind == "GROW":
            a, b = int(sb["head"][2]), int(sb["head"][3])
            first, rest, width = " " * int(sb["head"][4]), " " * int(sb["head"][5]), int(sb["head"][6])
            # asked lines' prefixes
            for k in range(a, b + 1):
                want = first if k == a else rest
                ln = lines[k - 1]
                ok = ln.startswith(want) and not (len(ln) > len(want) and ln[len(want)] == " ")
                if not ok:
                    print(f"  PREFIX FAIL line {k}")
            asked = " ".join([lines[a - 1][len(first):].strip()] + [lines[k - 1][len(rest):].strip() for k in range(a + 1, b + 1)])
            for old, new in pairs:
                print(f"  phrase count in asked window {a}-{b}: {asked.count(old)}; in whole file joined: {' '.join(x.strip() for x in lines).count(old)}")
            text = asked
            for old, new in pairs:
                text = text.replace(old, new, 1)
            nexts = [s for s in starts[const] if s > a]
            limit = min(nexts) - 1 if nexts else len(lines)
            end = b
            while True:
                for w in range(width, width - 11, -1):
                    out = greedy(text, w, first, rest)
                    if not any(opens_block(x[len(rest):], rest) for x in out[1:]):
                        break
                if w != width:
                    print(f"  narrowed to {w}")
                nxt = end + 1
                if nxt > limit or nxt > len(lines):
                    why = "limit"
                    break
                ln = lines[nxt - 1]
                body = ln[len(rest):]
                if not ln.startswith(rest) or not body.strip() or body[0] == " " or opens_block(body, rest):
                    why = f"paragraph end (next line {nxt}: {ln[:50]!r})"
                    break
                t0 = toks(body.strip())[0]
                if len(out[-1]) >= 0.8 * width and len(out[-1]) + 1 + len(t0) > width:
                    why = f"full (last {len(out[-1])}, next line {nxt}'s first token {t0[:30]!r} len {len(t0)})"
                    break
                text = text + " " + body.strip()
                end = nxt
            old_lines = lines[a - 1:end]
            print(f"  my growth: {a}-{end}, stop {why}; spec old lines {len(eb['old'])}, mine {len(old_lines)}")
            print(f"  old == file lines {a}-{end}: {eb['old'] == old_lines}")
            print(f"  new == my wrap: {eb['new'] == out}; widest new {max(len(x) for x in eb['new'])}, last {len(eb['new'][-1])}")
            # word identity
            oj = " ".join([eb["old"][0][len(first):].strip()] + [x[len(rest):].strip() for x in eb["old"][1:]])
            nj = " ".join([eb["new"][0][len(first):].strip()] + [x[len(rest):].strip() for x in eb["new"][1:]])
            for old, new in pairs:
                oj = oj.replace(old, new, 1)
            print(f"  new words == old words with pairs applied: {oj == nj}")
            print(f"  old text unique in file: {chr(10).join(lines).count(chr(10).join(old_lines)) == 1}")
            # window-start seam
            if a > 1:
                prev = lines[a - 2]
                t0 = toks(nj)[0]
                print(f"  line before ({a - 1}) len {len(prev)}: {prev[:40]!r}... could take first token {t0!r}: {len(prev) + 1 + len(t0) <= width and prev.startswith(rest) and bool(prev[len(rest):].strip())}")
            # lines after end
            print(f"  next line after end ({end + 1}): {lines[end][:70]!r}")
            bad = [x for x in eb["new"][1:] if opens_block(x[len(rest):], rest)]
            print(f"  new continuation lines opening a block: {len(bad)}")
            odd = [x for x in eb["new"] if x.count("`") % 2]
            print(f"  new lines with odd backticks: {len(odd)}")
        elif kind == "SUBLINES":
            a, b = int(sb["head"][2]), int(sb["head"][3])
            old = lines[a - 1:b]
            nt = "\n".join(old)
            for p_old, p_new in pairs:
                print(f"  phrase count in lines {a}-{b}: {nt.count(p_old)}")
                nt = nt.replace(p_old, p_new.replace("\\n", "\n"), 1)
            print(f"  old == file lines: {eb['old'] == old}; new == mine: {eb['new'] == nt.split(chr(10))}; widest {max(len(x) for x in eb['new'])}")
        elif kind == "EXACT":
            body = sb["body"]
            o = body[body.index("<<<") + 1:body.index(">>>")]
            n = body[body.index(">>>") + 1:]
            while n and n[-1] == "":
                n.pop()
            print(f"  spec old == source old: {eb['old'] == o}; spec new == source new: {eb['new'] == n}")
            joined = "\n".join(lines)
            otext = "\n".join(o)
            print(f"  old occurs in file: {joined.count(otext)} time(s)")
            pos = joined.find(otext)
            line_no = joined[:pos].count("\n") + 1
            after = lines[line_no - 1 + len(o):line_no - 1 + len(o) + 3]
            print(f"  old at lines {line_no}-{line_no + len(o) - 1}; the 3 lines after: {after}")
            print(f"  new == old + appended constant line: {n[:-1] == o and n[-1].startswith('{{+ ')}")


if __name__ == "__main__":
    main()
