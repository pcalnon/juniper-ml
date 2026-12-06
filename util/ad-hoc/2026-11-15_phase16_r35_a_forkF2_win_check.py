# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF2/win_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: same -> _same.
"""Independent check of round 34's 56 spec blocks (item 13).

For each block of tmp/phase16-round34/orch/r34_spec_src.txt and the built tmp/phase16-round34/orch/r34_spec.txt:
- the built old text is the file's lines verbatim at 1e5ac104, starting at the asked first line, and unique;
- for GROW, my own implementation of the growth rule (from the builder's docstring) gives the same grown end and the
  same wrapped lines; the new words equal the old words with only the block's phrase pairs applied;
- new lines keep the prefix (indent / rest), open no block on a continuation line, split no code span, and any line
  over the width holds a single token;
- SUBLINES: old is the file's lines a..b verbatim and new is the pairs applied in place;
- in 57ab577a's file each block's new text occurs once; seams at the window's start and end; windows that touch.

Prints a compact report.  Usage: python3 -B win_check.py
"""
import re
from pathlib import Path

ROOT = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
F2 = ROOT / "tmp/phase16-round35/lane16PR35A/forkF2"
SRC = ROOT / "tmp/phase16-round34/orch/r34_spec_src.txt"
SPEC = ROOT / "tmp/phase16-round34/orch/r34_spec.txt"
FILES = {
    "LEDGER": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "H_1025": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "PR_DRAFT": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS": "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    "H_PARENT": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md",
    "H_R30F": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md",
    "H_R31F": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-08_canopy-phase16-round31-frozen-round32-next.md",
    "H_R33RP": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-09_canopy-phase16-round33-reports-in-pass-next.md",
}
OLD = {c: (F2 / "t1e5a" / p).read_text(encoding="utf-8") for c, p in FILES.items()}
NEW = {c: (F2 / "t57ab" / p).read_text(encoding="utf-8") for c, p in FILES.items()}

# Block openers per the docstring: list item, heading, table row, quote, code fence, HTML start.
OPENER = re.compile(r"([-*+] |\d+[.)] |#{1,6}( |$)|\||>|```|~~~|<[A-Za-z!/?])")


def pfx(tok):
    return "> " if tok == "q" else " " * int(tok)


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


def opens(body, rest):
    return bool(OPENER.match(body)) or (rest == "" and body.startswith("#"))


def gwrap(text, width, first, rest):
    out, cur, empty = [], first, True
    for t in toks(text):
        if not empty and len(cur) + 1 + len(t) > width:
            out.append(cur)
            cur = rest + t
        else:
            cur = (cur + t) if empty else (cur + " " + t)
        empty = False
    out.append(cur)
    return out


def parse_src(path):
    blocks = []
    for line in path.read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@ "):
            head, _, comment = line[3:].partition(" | ")
            blocks.append({"head": head.split(), "comment": comment, "pairs": [], "tail": None, "raw": [line]})
        elif blocks:
            b = blocks[-1]
            b["raw"].append(line)
            if line.startswith("<<< "):
                b["pairs"].append([line[4:], None])
            elif line.startswith(">>> "):
                b["pairs"][-1][1] = line[4:]
            elif line.startswith("{{+ "):
                b["tail"] = line
    return blocks


def parse_spec(path):
    blocks = []
    for line in path.read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@ "):
            head, _, comment = line[3:].partition(" | ")
            blocks.append({"head": head.split(), "comment": comment, "body": []})
        elif blocks:
            blocks[-1]["body"].append(line)
    for b in blocks:
        body = b["body"]
        while body and not body[-1].strip():
            body.pop()
        i, j = body.index("<<<"), body.index(">>>")
        b["old"], new = body[i + 1:j], body[j + 1:]
        b["tail"] = new.pop() if new and new[-1].startswith("{{+ ") else None
        b["new"] = new
    return blocks


def find_line(text, block_lines):
    joined = "\n".join(block_lines)
    n = text.count(joined)
    if n != 1:
        return None, n
    idx = text.index(joined)
    # must start at a line start
    if idx and text[idx - 1] != "\n":
        return None, -1
    return text[:idx].count("\n") + 1, 1


def my_grow(lines, a, b, first, rest, width, pairs, limit):
    for k in range(a, b + 1):
        want = first if k == a else rest
        ln = lines[k - 1]
        if not ln.startswith(want):
            return None, None, f"line {k} lacks prefix"
    text = " ".join([lines[a - 1][len(first):].strip()] + [ln[len(rest):].strip() for ln in lines[a:b]])
    for o, n in pairs:
        if text.count(o) != 1:
            return None, None, f"pair occurs {text.count(o)}x: {o[:60]!r}"
        text = text.replace(o, n, 1)
    while True:
        for w in range(width, width - 11, -1):
            out = gwrap(text, w, first, rest)
            if not any(opens(x[len(rest):], rest) for x in out[1:]):
                break
        else:
            return None, None, "no width wraps cleanly"
        nxt = b + 1
        if nxt > limit or nxt > len(lines):
            return b, out, ("limit" if nxt > limit else "eof")
        ln = lines[nxt - 1]
        body = ln[len(rest):]
        if not ln.startswith(rest) or not body.strip() or body[0] == " " or opens(body, rest):
            return b, out, "paragraph end"
        last = len(out[-1])
        if last >= 0.8 * width and last + 1 + len(toks(body.strip())[0]) > width:
            return b, out, "full"
        text = text + " " + body.strip()
        b = nxt


def words_after_pairs(old_lines, first, rest, pairs):
    text = " ".join([old_lines[0][len(first):].strip()] + [ln[len(rest):].strip() for ln in old_lines[1:]])
    for o, n in pairs:
        text = text.replace(o, n, 1)
    return text


def main():
    src, spec = parse_src(SRC), parse_spec(SPEC)
    print(f"src blocks {len(src)}, spec blocks {len(spec)}")
    starts = {}
    for b in src:
        if b["head"][0] in ("GROW", "WIN", "SUBLINES"):
            starts.setdefault(b["head"][1], []).append(int(b["head"][2]))
    ranges = []  # (const, a, end, kind, idx)
    problems = 0
    for i, (s, t) in enumerate(zip(src, spec), 1):
        kind, const = s["head"][0], s["head"][1]
        lines = OLD[const].split("\n")
        notes = []
        if t["head"] != ["EXACT", const]:
            notes.append(f"spec head {t['head']}")
        if s["comment"] != t["comment"]:
            notes.append("comment differs")
        start, cnt = find_line(OLD[const], t["old"])
        if cnt != 1:
            notes.append(f"OLD not unique/linestart in 1e5a: count {cnt}")
        nstart, ncnt = find_line(NEW[const], t["new"]) if t["new"] else (None, 0)
        if kind == "GROW":
            a, b = int(s["head"][2]), int(s["head"][3])
            first, rest, width = pfx(s["head"][4]), pfx(s["head"][5]), int(s["head"][6])
            maxend = int(s["head"][7]) if len(s["head"]) > 7 else None
            nexts = [x for x in starts[const] if x > a]
            limit = min(nexts) - 1 if nexts else len(lines)
            if maxend is not None and maxend < limit:
                limit = maxend
            end = a + len(t["old"]) - 1
            if start != a:
                notes.append(f"old starts at {start}, not {a}")
            if t["old"] != lines[a - 1:end]:
                notes.append("old != file lines")
            myend, myout, why = my_grow(lines, a, b, first, rest, width, s["pairs"], limit)
            if myend != end:
                notes.append(f"my end {myend} ({why}) != spec end {end}")
            if myout != t["new"]:
                notes.append("my wrap != spec new")
            exp = words_after_pairs(t["old"], first, rest, s["pairs"])
            got = " ".join([t["new"][0][len(first):].strip()] + [x[len(rest):].strip() for x in t["new"][1:]])
            if exp.split() != got.split():
                notes.append("WORDS differ from old+pairs")
            # prefixes
            if not t["new"][0].startswith(first) or any(not x.startswith(rest) or (len(x) > len(rest) and x[len(rest)] == " " and rest != "> ") for x in t["new"][1:]):
                notes.append("prefix changed")
            if any(opens(x[len(rest):], rest) for x in t["new"][1:]):
                notes.append("continuation opens a block")
            odd_new = [k for k, x in enumerate(t["new"]) if x.count("`") % 2]
            odd_old = [k for k, x in enumerate(t["old"]) if x.count("`") % 2]
            if odd_new:
                notes.append(f"odd backticks in new lines {odd_new} (old odd {odd_old})")
            over = [(k, len(x), len(toks(x[len(first if k == 0 else rest):]))) for k, x in enumerate(t["new"]) if len(x) > width]
            for k, ln_, nt in over:
                notes.append(f"over-width new line {k + 1}: {ln_} chars, {nt} token(s)")
            # old lines that are block openers in continuation position
            oo = [a + k for k, x in enumerate(t["old"][1:], 1) if opens(x[len(rest):], rest)]
            if oo:
                notes.append(f"old continuation lines open a block: {oo}")
            hdr = f"[{i}] GROW {const} {a}-{end} (asked {b}) {len(t['old'])}->{len(t['new'])} w{width} stop:{why} widest {max(len(x) for x in t['new'])} last {len(t['new'][-1])} -> 57ab {nstart}"
        elif kind == "SUBLINES":
            a, b = int(s["head"][2]), int(s["head"][3])
            end = b
            if t["old"] != lines[a - 1:b]:
                notes.append("old != file lines a..b")
            nt = "\n".join(lines[a - 1:b])
            for o, n in s["pairs"]:
                if nt.count(o) != 1:
                    notes.append(f"pair count {nt.count(o)}")
                nt = nt.replace(o, n.replace("\\n", "\n"), 1)
            if nt.split("\n") != t["new"]:
                notes.append("new != pairs applied")
            hdr = f"[{i}] SUBLINES {const} {a}-{b} {len(t['old'])}->{len(t['new'])} widest {max(len(x) for x in t['new'])} -> 57ab {nstart}"
            width = 118
        else:
            a = start
            end = start + len(t["old"]) - 1 if start else None
            _same = "\n".join(s["raw"]).rstrip("\n") == None
            hdr = f"[{i}] EXACT {const} old at {start}-{end} new {len(t['new'])} lines + {t['tail']} -> 57ab {nstart}"
            width = 118
        if t["new"] and ncnt != 1:
            notes.append(f"NEW not unique/linestart in 57ab: count {ncnt}")
        ranges.append((const, a, end, kind, i, nstart, len(t["new"]), width, s["head"]))
        print(hdr)
        for n_ in notes:
            print("     !", n_)
            problems += 1
    print(f"problems noted: {problems}")
    # touching / overlapping windows at 1e5a
    print("\n== windows that touch or overlap (1e5ac104 lines) ==")
    by = {}
    for r in ranges:
        by.setdefault(r[0], []).append(r)
    for c, rs in by.items():
        rs.sort(key=lambda r: r[1])
        for x, y in zip(rs, rs[1:]):
            if y[1] <= x[2] + 1:
                print(f"  {c}: [{x[4]}] {x[1]}-{x[2]} and [{y[4]}] {y[1]}-{y[2]}")
    # seams in 57ab577a
    print("\n== seams in 57ab577a (start: line before window; end: line after window) ==")
    for (c, a, end, kind, i, nstart, nlen, width, head) in ranges:
        if kind == "EXACT" or nstart is None:
            continue
        L = NEW[c].split("\n")
        if kind == "GROW":
            first, rest = pfx(head[4]), pfx(head[5])
        else:
            continue
        fl = L[nstart - 1]
        ll = L[nstart + nlen - 2]
        # start seam: only when the window starts on a continuation line (first == rest) or line before is the
        # paragraph's opener whose content begins at rest's indent
        prev = L[nstart - 2] if nstart > 1 else ""
        t0 = toks(fl[len(first):].strip())[0]
        item = re.match(r"^ *(?:[-*+]|\d+[.)]) ", prev)
        same_para = first == rest and ((prev.startswith(rest) and prev[len(rest):].strip() and not prev[len(rest):].startswith(" ") and not opens(prev[len(rest):], rest)) or (item and len(item.group(0)) == len(rest)))
        if same_para and len(prev) + 1 + len(t0) <= width:
            print(f"  START SEAM [{i}] {c} 57ab:{nstart - 1} ({len(prev)}) could take {t0!r}")
        nx = L[nstart + nlen - 1] if nstart + nlen - 1 < len(L) else ""
        body = nx[len(rest):]
        cont = nx.startswith(rest) and body.strip() and not body.startswith(" ") and not opens(body, rest)
        if cont:
            t1 = toks(body.strip())[0]
            if len(ll) + 1 + len(t1) <= width:
                print(f"  END SEAM [{i}] {c} 57ab:{nstart + nlen - 1} ({len(ll)}) could take {t1!r} from 57ab:{nstart + nlen}")


if __name__ == "__main__":
    main()
