# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_windows/check_windows.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33A windows fork: an independent check of round 32's spec windows.

For each of the 28 blocks of tmp/phase16-round32/orch/r32_spec.txt, paired in order with its source block in
r32_spec_src.txt, checks against 1067347f's files (extracted to t1067/<CONST>.md):
  1. the old text is verbatim at the stated lines and unique in its file;
  2. the growth, re-implemented here from the builder's docstring (not imported), gives the same end line, stop
     reason and new lines as the build printed and the spec holds;
  3. the new text's words are exactly the old text's with the source's phrase pairs applied (string equality of the
     single-space joins);
  4. no asked or grown continuation line opens a block (list item, heading, table row, quote, fence, HTML start), every
     new line has its prefix exactly, no new line splits a code span (odd backtick count) unless its old had one;
  5. window-start and window-end seams;
and, for SUBLINES blocks, the pairs applied in place with the inserted line indents; for the EXACT append, the old
text and the constant. Prints one report per block, then 36ef1019's line range holding each block's new text.

Usage (from the lane's f_windows directory): python3 -B check_windows.py
"""

import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
WT = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
ORCH = WT / "tmp/phase16-round32/orch"
SPEC = HERE / "tools/r32_spec_copy.txt"
SRC = HERE / "tools/r32_spec_src_copy.txt"
STDOUT = ORCH / "r32_build_stdout.txt"
CONSTS = ["LEDGER", "H_1025", "PR_DRAFT", "ARCHIVE_RUNS", "H_PARENT", "H_R25F", "H_R28RP", "H_R30F", "H_R31RP"]

# Block openers a continuation line may not begin with (CommonMark): a list item, an ATX heading, a table row, a block
# quote (any ">"), a code fence, an HTML start.
OPENER = re.compile(r"([-*+] |\d+[.)] |#{1,6}( |$)|\||>|```|~~~|<[A-Za-z!/?])")
TOKEN = re.compile(r"(?:`[^`]*`|[^ `])+")


def pref(tok):
    return "> " if tok == "q" else " " * int(tok)


def toks(text):
    out = TOKEN.findall(text)
    # cross-check: the joined tokens must give back the text with single spaces
    if " ".join(out) != re.sub(r" +", " ", text).strip():
        raise SystemExit(f"tokenizer mismatch on {text[:80]!r}")
    return out


def opener(body, rest):
    return bool(OPENER.match(body)) or (rest == "" and body.startswith("#"))


def greedy(text, width, first, rest):
    lines, cur, empty = [], first, True
    for t in toks(text):
        if not empty and len(cur) + 1 + len(t) > width:
            lines.append(cur)
            cur = rest + t
        else:
            cur = (cur + t) if empty else (cur + " " + t)
        empty = False
    lines.append(cur)
    return lines


def joined(lines, a, b, first, rest):
    return " ".join([lines[a - 1][len(first):].strip()] + [ln[len(rest):].strip() for ln in lines[a:b]])


def parse_src():
    blocks, cur = [], None
    for line in SRC.read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@ "):
            head, _, comment = line[3:].partition(" | ")
            cur = {"head": head.split(), "comment": comment.strip(), "pairs": [], "tail": None, "body": []}
            blocks.append(cur)
        elif cur is not None:
            cur["body"].append(line)
            if line.startswith("<<< "):
                cur["pairs"].append([line[4:], None])
            elif line.startswith(">>> "):
                cur["pairs"][-1][1] = line[4:]
            elif line.startswith("{{+ "):
                cur["tail"] = line
    return blocks


def parse_spec():
    blocks, cur = [], None
    for line in SPEC.read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@ "):
            head, _, comment = line[3:].partition(" | ")
            cur = {"head": head.split(), "comment": comment.strip(), "old": [], "new": [], "side": None, "tail": None}
            blocks.append(cur)
        elif cur is not None:
            if line == "<<<":
                cur["side"] = "old"
            elif line == ">>>":
                cur["side"] = "new"
            elif line.startswith("{{+ ") and cur["side"] == "new":
                cur["tail"] = line
            elif cur["side"]:
                cur[cur["side"]].append(line)
    for b in blocks:
        while b["new"] and b["new"][-1] == "":
            b["new"].pop()
    return blocks


def parse_stdout():
    rows = []
    for line in STDOUT.read_text(encoding="utf-8").split("\n"):
        m = re.match(r"(\S+)\s+GROW (\d+)-(\d+) \(asked (\d+)\): (\d+) -> (\d+) lines, widest (\d+), last (\d+), stop: ([a-z ]+?)(?: \+ .*)?$", line)
        if m:
            rows.append({"const": m[1], "a": int(m[2]), "end": int(m[3]), "asked": int(m[4]), "stop": m[9]})
        m = re.match(r"(\S+)\s+SUBLINES (\d+)-(\d+):", line)
        if m:
            rows.append({"const": m[1], "a": int(m[2]), "end": int(m[3]), "asked": int(m[3]), "stop": "sublines"})
    return rows


def grow(lines, a, b, first, rest, width, text, limit, label):
    """Re-implemented from the docstring: wrap greedily; retry 1..10 narrower if a continuation line would open a
    block; while the last line is under 80% of width, or the next line's first token still fits on it, take the next
    line if it is at or before the limit, has the rest prefix and no deeper indent, has text, and opens no block."""
    while True:
        out = None
        for w in range(width, width - 11, -1):
            cand = greedy(text, w, first, rest)
            if not any(opener(ln[len(rest):], rest) for ln in cand[1:]):
                out, used = cand, w
                break
        if out is None:
            return b, None, "no width", None
        nxt = b + 1
        if nxt > limit:
            return b, out, label, used
        if nxt > len(lines):
            return b, out, "end of file", used
        ln = lines[nxt - 1]
        body = ln[len(rest):]
        if not ln.startswith(rest) or not body.strip() or body[0] == " " or opener(body, rest):
            return b, out, "paragraph end", used
        if len(out[-1]) >= 0.8 * width and len(out[-1]) + 1 + len(toks(body.strip())[0]) > width:
            return b, out, "full", used
        text = text + " " + body.strip()
        b = nxt


def main():
    texts = {c: (HERE / "t1067" / f"{c}.md").read_text(encoding="utf-8") for c in CONSTS}
    lines = {c: t.split("\n") for c, t in texts.items()}
    after = {c: (HERE / "t36ef" / f"{c}.md").read_text(encoding="utf-8") for c in CONSTS}
    src, spec, rows = parse_src(), parse_spec(), parse_stdout()
    print(f"source blocks {len(src)}, spec blocks {len(spec)}, stdout rows {len(rows)}")
    starts = {}
    for s in src:
        if s["head"][0] in ("GROW", "WIN", "SUBLINES"):
            starts.setdefault(s["head"][1], []).append(int(s["head"][2]))
    ri = 0
    problems = 0
    for k, (s, p) in enumerate(zip(src, spec), 1):
        kind, const = s["head"][0], s["head"][1]
        L = lines[const]
        print(f"[{k}] {kind} {const} {' '.join(s['head'][2:])}")
        if p["head"][1] != const or p["comment"] != s["comment"]:
            print("   !! spec block does not pair with source block")
            problems += 1
        if kind == "EXACT":
            body = s["body"]
            i, j = body.index("<<<"), body.index(">>>")
            old_src = body[i + 1:j]
            new_src = [x for x in body[j + 1:] if not x.startswith("{{+ ") and x != ""]
            ok_old = p["old"] == old_src and texts[const].count("\n".join(old_src)) == 1
            ok_new = p["new"] == new_src and p["tail"] == s["tail"]
            at = texts[const].index("\n".join(old_src))
            ln0 = texts[const][:at].count("\n") + 1
            print(f"   old verbatim+unique {ok_old} at {ln0}-{ln0 + len(old_src) - 1}; new == source {ok_new}; tail {p['tail']}")
            problems += (not ok_old) + (not ok_new)
            continue
        row = rows[ri]
        ri += 1
        a, b = int(s["head"][2]), int(s["head"][3])
        if (row["const"], row["a"]) != (const, a):
            print(f"   !! stdout row mismatch {row}")
            problems += 1
        if kind == "SUBLINES":
            old = L[a - 1:b]
            t = "\n".join(old)
            for po, pn in s["pairs"]:
                if t.count(po) != 1:
                    print(f"   !! phrase count {t.count(po)}: {po[:60]!r}")
                    problems += 1
                t = t.replace(po, pn.replace("\\n", "\n"), 1)
            new = t.split("\n")
            ok_old = p["old"] == old and texts[const].count("\n".join(old)) == 1
            ok_new = p["new"] == new
            print(f"   old verbatim+unique {ok_old}; new == pairs applied in place {ok_new}; {len(old)} -> {len(new)} lines")
            # indentation of every line the pairs created (lines in new not in old, by position of \n)
            ind_old = sorted({len(x) - len(x.lstrip(" ")) for x in old})
            for n, x in enumerate(new):
                ind = len(x) - len(x.lstrip(" "))
                if x not in old:
                    print(f"     new line {n + 1}: indent {ind} (old block indents {ind_old}), len {len(x)}: {x[:70]!r}")
            problems += (not ok_old) + (not ok_new)
            continue
        first, rest, width = pref(s["head"][4]), pref(s["head"][5]), int(s["head"][6])
        nexts = [x for x in starts[const] if x > a]
        limit = min(nexts) - 1 if nexts else len(L)
        label = "next block"
        if len(s["head"]) > 7 and int(s["head"][7]) < limit:
            limit, label = int(s["head"][7]), "max end"
        # asked lines: prefix and no block opener
        for n in range(a, b + 1):
            want = first if n == a else rest
            x = L[n - 1]
            if not x.startswith(want) or (len(x) > len(want) and x[len(want)] == " " and want != "> "):
                print(f"   !! asked line {n} not prefixed {want!r}")
                problems += 1
            if n > a and opener(x[len(rest):], rest):
                print(f"   !! asked line {n} opens a block: {x[:60]!r}")
                problems += 1
        text = joined(L, a, b, first, rest)
        for po, pn in s["pairs"]:
            if text.count(po) != 1:
                print(f"   !! phrase count {text.count(po)}: {po[:60]!r}")
                problems += 1
            text = text.replace(po, pn, 1)
        end, out, stop, used = grow(L, a, b, first, rest, width, text, limit, label)
        old = L[a - 1:end]
        same_end = end == row["end"] and stop == row["stop"]
        same_new = out == p["new"]
        ok_old = p["old"] == old and texts[const].count("\n".join(old)) == 1
        print(f"   asked {a}-{b}, mine {a}-{end} stop {stop!r} (width used {used}); build {row['a']}-{row['end']} stop {row['stop']!r}: same {same_end}")
        print(f"   old verbatim+unique {ok_old}; my new lines == spec new {same_new}; {len(old)} -> {len(out)} lines")
        problems += (not same_end) + (not same_new) + (not ok_old)
        # words: old joined (to the grown end) with pairs applied == new joined
        exp = joined(L, a, end, first, rest)
        for po, pn in s["pairs"]:
            exp = exp.replace(po, pn, 1)
        got = " ".join([p["new"][0][len(first):].strip()] + [x[len(rest):].strip() for x in p["new"][1:]])
        print(f"   words: new join == old join with pairs applied: {exp == got}" + ("" if exp == got else f" (len {len(exp)} vs {len(got)})"))
        if exp != got:
            problems += 1
            for i, (c1, c2) in enumerate(zip(exp, got)):
                if c1 != c2:
                    print(f"     first difference at {i}: {exp[max(0, i - 40):i + 40]!r} vs {got[max(0, i - 40):i + 40]!r}")
                    break
        # new lines' prefixes, widths, backticks, openers
        for n, x in enumerate(p["new"]):
            want = first if n == 0 else rest
            if not x.startswith(want) or (len(x) > len(want) and x[len(want)] == " "):
                print(f"   !! new line {n + 1} prefix wrong: {x[:50]!r}")
                problems += 1
            if len(x) > width and len(toks(x[len(want):])) > 1:
                print(f"   !! new line {n + 1} over width {len(x)}")
                problems += 1
            if x.count("`") % 2:
                print(f"   !! new line {n + 1} odd backticks: {x[:70]!r}")
                problems += 1
            if n > 0 and opener(x[len(rest):], rest):
                print(f"   !! new line {n + 1} opens a block: {x[:50]!r}")
                problems += 1
        # internal short lines: any new line (not last) whose next line's first token would have fit
        for n in range(len(p["new"]) - 1):
            x, y = p["new"][n], p["new"][n + 1]
            t0 = toks(y[len(rest):])[0]
            if len(x) + 1 + len(t0) <= width:
                print(f"   ~~ internal short line {n + 1} ({len(x)}) could take {t0!r} (width used {used})")
        # start seam: line before the window, same paragraph, could take the new first token
        if a > 1:
            prev = L[a - 2]
            t0 = toks(p["new"][0][len(first):])[0]
            item = re.match(r"^ *(?:[-*+]|\d+[.)]) ", prev)
            same_para = first == rest and ((prev.startswith(rest) and prev[len(rest):].strip() and prev[len(rest):][0] != " " and not opener(prev[len(rest):], rest)) or (item and len(item.group(0)) == len(rest)))
            fits = len(prev) + 1 + len(t0) <= width
            print(f"   start: line {a - 1} ({len(prev)}) {'same paragraph' if same_para else 'not the same paragraph'}; first token {t0[:30]!r} fits there: {fits}" + ("  !! START SEAM" if same_para and fits else ""))
            if same_para and fits:
                problems += 1
        # end seam: next line after the window, continuation of the same paragraph, its first token fits on the last
        if end < len(L):
            nx = L[end]
            body = nx[len(rest):]
            cont = nx.startswith(rest) and body.strip() and body[0] != " " and not opener(body, rest)
            t0 = toks(body.strip())[0] if body.strip() else ""
            fits = cont and len(p["new"][-1]) + 1 + len(t0) <= width
            print(f"   end: last new line {len(p['new'][-1])}; line {end + 1} {'continues the paragraph' if cont else 'does not continue it'}{(', its first token ' + repr(t0[:30]) + ' fits: ' + str(fits)) if cont else ''}" + ("  !! END SEAM" if fits else ""))
            if fits:
                problems += 1
    # where each block's new text sits at 36ef1019
    print("\n36ef1019 places of each block's new text:")
    for k, p in enumerate(spec, 1):
        const = p["head"][1]
        new = "\n".join(p["new"])
        n = after[const].count(new)
        at = after[const].find(new)
        ln0 = after[const][:at].count("\n") + 1 if at >= 0 else -1
        print(f"  [{k}] {const} new text found {n} time(s) at 36ef1019 lines {ln0}-{ln0 + len(p['new']) - 1}")
    print(f"\nproblems flagged: {problems}")


if __name__ == "__main__":
    main()
