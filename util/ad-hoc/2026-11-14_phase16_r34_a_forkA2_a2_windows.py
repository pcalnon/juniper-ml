#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkA2/a2_windows.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork A2 of Lane 16P-R34A: an independent check of every block of round 34's pre-launch pass's spec.

Reads the spec's source (the three filled sources joined) and the built spec from in/, the four files at 4963cb52
from ../ref_4963 and at 1e5ac104 from ../ref_1e5a (git-archive extractions, byte-equal to the blobs). It does not
import the builder: the wrap, the growth rule and the block-opener test are written here from the builder's docstring.

For each GROW block it checks: the old text is the file's lines a..end verbatim and unique; every old line after the
first carries exactly the rest prefix, has text, opens no block; the new text is the old words with the block's phrase
pairs applied once each, wrapped greedily (code spans whole) at the width; the growth stops where the rule says; the
new lines' prefixes, widths, backtick parity and openers; where the new lines stand at 1e5ac104; and whether a seam is
left at the window's start or end. For SUBLINES and EXACT blocks, the in-place rules. Prints one section per block and
a summary table (a2_windows_table.tsv).
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = "prompts/thread-handoff_automated-prompts"
FILES = {
    "LEDGER": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "H_1025": f"{D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "PR_DRAFT": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "H_PARENT": f"{D}/HANDOFF_2026-10-03_canopy-consolidated.md",
}
OLD = {c: (HERE.parent / "ref_4963" / p).read_text(encoding="utf-8").split("\n") for c, p in FILES.items()}
NEW = {c: (HERE.parent / "ref_1e5a" / p).read_text(encoding="utf-8").split("\n") for c, p in FILES.items()}

# A line's body opens a block if it begins a list item, a heading, a table row, a block quote, a fence or HTML.
OPEN = re.compile(r"([-*+] |#{1,6}(?: |$)|\d+[.)] |\||>|```|~~~|<[A-Za-z!/?])")
ITEM = re.compile(r"^( *)(?:[-*+]|\d+[.)]) ")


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


def wrap(tokens, width, first, rest):
    lines, cur, empty = [], first, True
    for t in tokens:
        if not empty and len(cur) + 1 + len(t) > width:
            lines.append(cur)
            cur = rest + t
        else:
            cur = cur + t if empty else cur + " " + t
        empty = False
    lines.append(cur)
    return lines


def pre(tok):
    return "> " if tok == "q" else " " * int(tok)


def parse_src(path):
    blocks, cur = [], None
    for line in Path(path).read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@ "):
            head, _, comment = line[3:].partition(" | ")
            cur = {"head": head.split(), "comment": comment.strip(), "body": []}
            blocks.append(cur)
        elif cur is not None:
            cur["body"].append(line)
    for b in blocks:
        pairs, tail = [], None
        for line in b["body"]:
            if line.startswith("{{+ ") and line.endswith("}}"):
                tail = line
            elif line.startswith("<<< "):
                pairs.append([line[4:], None])
            elif line.startswith(">>> "):
                pairs[-1][1] = line[4:]
        b["pairs"], b["tail"] = pairs, tail
    return blocks


def parse_built(path):
    blocks, cur = [], None
    for line in Path(path).read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@ "):
            head, _, comment = line[3:].partition(" | ")
            cur = {"head": head.split(), "comment": comment.strip(), "old": [], "new": [], "side": None}
            blocks.append(cur)
        elif cur is not None:
            if line == "<<<" and cur["side"] is None:
                cur["side"] = "old"
            elif line == ">>>" and cur["side"] == "old":
                cur["side"] = "new"
            elif cur["side"]:
                cur[cur["side"]].append(line)
    for b in blocks:
        # the spec file ends with one newline, so the last block's new side has a trailing empty line
        while b["new"] and b["new"][-1] == "" and b is blocks[-1]:
            b["new"].pop()
        b["tail"] = None
        if b["new"] and b["new"][-1].startswith("{{+ "):
            b["tail"] = b["new"].pop()
    return blocks


def find_run(lines, run):
    hits = []
    n = len(run)
    for i in range(len(lines) - n + 1):
        if lines[i] == run[0] and lines[i:i + n] == run:
            hits.append(i + 1)
    return hits


def same_para_next(line, rest):
    body = line[len(rest):]
    return line.startswith(rest) and bool(body.strip()) and body[0] != " " and not OPEN.match(body)


def main():
    src = parse_src(HERE / "in" / "r34_pre_spec_src.txt")
    built = parse_built(HERE / "in" / "r34_pre_spec.txt")
    assert len(src) == len(built) == 22, (len(src), len(built))
    starts = {}
    for b in src:
        if b["head"][0] in ("GROW", "WIN", "SUBLINES"):
            starts.setdefault(b["head"][1], []).append(int(b["head"][2]))
    rows = []
    ranges = {}
    problems = []

    def bad(k, msg):
        problems.append(f"[{k}] {msg}")
        print("   !!", msg)

    for k, (s, t) in enumerate(zip(src, built), 1):
        kind, const = s["head"][0], s["head"][1]
        assert t["head"][0] == "EXACT" and t["head"][1] == const, (k, t["head"])
        if t["comment"] != s["comment"]:
            bad(k, "comment differs between source and built spec")
        old, new = t["old"], t["new"]
        print(f"\n[{k}] {kind} {const} {' '.join(s['head'][2:])} | {s['comment'][:110]}")
        if kind == "EXACT":
            hits = find_run(OLD[const], old)
            print(f"   EXACT: old {len(old)} lines at 4963cb52 lines {hits} (must be one); new equals old: {new == old}; tail {t['tail']}; source tail {s['tail']}")
            if len(hits) != 1:
                bad(k, f"old text occurs {len(hits)} times")
            if new != old:
                bad(k, "EXACT new differs from old")
            a = hits[0]
            end = a + len(old) - 1
            nh = find_run(NEW[const], new)
            print(f"   at 1e5ac104 the same lines stand at {nh}; line after them: {NEW[const][nh[0] - 1 + len(new)][:70]!r}")
            print(f"   line before old at 4963cb52 ({a - 1}): {OLD[const][a - 2][:70]!r}; line after ({end + 1}): {OLD[const][end]!r}; then ({end + 2}): {OLD[const][end + 1][:60]!r}")
            rows.append((k, const, kind, f"{a}-{end}", f"{nh[0]}-{nh[0] + len(new) - 1}+record", "y", "n/a (EXACT)", "y (unchanged, + R34_PRE_RECORD)"))
            ranges.setdefault(const, []).append((a, end, k, kind))
            continue
        a, b = int(s["head"][2]), int(s["head"][3])
        if kind == "SUBLINES":
            file_old = OLD[const][a - 1:b]
            verb = file_old == old
            text = "\n".join(file_old)
            ok_pairs = True
            for po, pn in s["pairs"]:
                c = text.count(po)
                if c != 1:
                    ok_pairs = False
                    bad(k, f"pair old occurs {c} times: {po[:60]!r}")
                text = text.replace(po, pn.replace("\\n", "\n"), 1)
            exp = text.split("\n")
            uniq = "\n".join(OLD[const]).count("\n".join(file_old))
            nh = find_run(NEW[const], new)
            print(f"   SUBLINES {a}-{b}: old verbatim {verb}; unique {uniq == 1}; new == old with pairs in place: {exp == new}; {len(old)} -> {len(new)} lines; widths {[len(x) for x in new]}; at 1e5ac104 {nh}")
            for x in new:
                if x.count("`") % 2:
                    bad(k, f"odd backticks: {x[:70]!r}")
                if x != x.rstrip():
                    bad(k, "trailing whitespace")
            if not (verb and exp == new and uniq == 1 and len(nh) == 1):
                bad(k, "SUBLINES check failed")
            rows.append((k, const, kind, f"{a}-{b}", f"{nh[0]}-{nh[0] + len(new) - 1}", "y" if verb else "N", "n/a (in place)", "y" if exp == new and ok_pairs else "N"))
            ranges.setdefault(const, []).append((a, b, k, kind))
            continue
        # GROW
        first, rest, width = pre(s["head"][4]), pre(s["head"][5]), int(s["head"][6])
        maxend = int(s["head"][7]) if len(s["head"]) > 7 else None
        end = a + len(old) - 1
        file_old = OLD[const][a - 1:end]
        verb = file_old == old
        uniq = "\n".join(OLD[const]).count("\n".join(file_old))
        if not verb:
            bad(k, "old text is not the file's lines verbatim")
        if uniq != 1:
            bad(k, f"old text occurs {uniq} times in its file")
        # structure of the old lines
        for i, ln in enumerate(file_old):
            want = first if i == 0 else rest
            n = a + i
            if not ln.startswith(want):
                bad(k, f"old line {n} lacks its prefix {want!r}: {ln[:50]!r}")
                continue
            body = ln[len(want):]
            if not body.strip():
                bad(k, f"old line {n} is blank inside the window")
            elif body[0] == " " and want != "> ":
                bad(k, f"old line {n} is indented deeper than {len(want)}: {ln[:50]!r}")
            elif i > 0 and OPEN.match(body):
                bad(k, f"old line {n} opens a block inside the window: {ln[:60]!r}")
            if ln.count("`") % 2:
                bad(k, f"old line {n} has an odd count of backticks (a span broken across lines): {ln[:60]!r}")
            if ln != ln.rstrip():
                bad(k, f"old line {n} has trailing whitespace")
        # the expected new words: asked lines joined, pairs applied once each, grown lines appended
        asked = " ".join([OLD[const][a - 1][len(first):].strip()] + [ln[len(rest):].strip() for ln in OLD[const][a:b]])
        ok_pairs = True
        for po, pn in s["pairs"]:
            c = asked.count(po)
            if c != 1:
                ok_pairs = False
                bad(k, f"pair old occurs {c} times in the asked window: {po[:70]!r}")
            asked = asked.replace(po, pn, 1)
        # growth, by the docstring's rule
        nexts = [x for x in starts[const] if x > a]
        limit = min(nexts) - 1 if nexts else len(OLD[const])
        label = "next block"
        if maxend is not None and maxend < limit:
            limit, label = maxend, "max end"
        text, e = asked, b
        while True:
            used_w = None
            for w in range(width, width - 11, -1):
                out = wrap(toks(text), w, first, rest)
                if not any(OPEN.match(x[len(rest):]) or (not rest and x.startswith("#")) for x in out[1:]):
                    used_w = w
                    break
            if used_w is None:
                bad(k, "no width wraps without opening a block")
                break
            nxt = e + 1
            if nxt > limit or nxt > len(OLD[const]):
                stop = label if nxt > limit else "end of file"
                break
            ln = OLD[const][nxt - 1]
            if not same_para_next(ln, rest):
                stop = "paragraph end"
                break
            if len(out[-1]) >= 0.8 * width and len(out[-1]) + 1 + len(toks(ln[len(rest):].strip())[0]) > width:
                stop = "full"
                break
            text = text + " " + ln[len(rest):].strip()
            e = nxt
        same_end = e == end
        same_new = out == new
        if not same_end:
            bad(k, f"growth: my rule stops at {e}, the built spec at {end}")
        if not same_new:
            bad(k, "the built new lines differ from the old words with the pairs applied, wrapped by the rule")
            exp_t, got_t = toks(text), toks(" ".join([new[0][len(first):]] + [x[len(rest):] for x in new[1:]]))
            print("   tokens equal:", exp_t == got_t, len(exp_t), len(got_t))
        # the new lines themselves
        for i, x in enumerate(new):
            want = first if i == 0 else rest
            body = x[len(want):]
            if not x.startswith(want) or not body or body[0] == " ":
                bad(k, f"new line {i + 1} prefix is not exactly {want!r}: {x[:50]!r}")
            if i > 0 and (OPEN.match(body) or (not rest and body.startswith("#"))):
                bad(k, f"new continuation line {i + 1} opens a block: {x[:60]!r}")
            if len(x) > width:
                bad(k, f"new line {i + 1} is {len(x)} wide, over {width}")
            if x.count("`") % 2:
                bad(k, f"new line {i + 1} has odd backticks: {x[:60]!r}")
            if x != x.rstrip():
                bad(k, f"new line {i + 1} has trailing whitespace")
            if "  " in body.replace("`", "") and "  " in body:
                # a double space outside code spans would mean a join slip
                spans_removed = re.sub(r"`[^`]*`", "", body)
                if "  " in spans_removed:
                    bad(k, f"new line {i + 1} holds a double space outside code spans: {x[:60]!r}")
        nh = find_run(NEW[const], new)
        if len(nh) != 1:
            bad(k, f"new lines stand {len(nh)} times at 1e5ac104")
        an = nh[0]
        en = an + len(new) - 1
        # seams, measured on 1e5ac104's file
        prev = NEW[const][an - 2] if an > 1 else ""
        t0 = toks(new[0][len(first):])[0]
        item = ITEM.match(prev)
        prev_same = False
        if first == rest:
            prev_same = bool((prev.startswith(rest) and prev[len(rest):].strip() and prev[len(rest)] != " ") or (item and len(item.group(0)) == len(rest)))
        start_seam = prev_same and len(prev) + 1 + len(t0) <= width
        nxt_line = NEW[const][en] if en < len(NEW[const]) else ""
        next_same = same_para_next(nxt_line, rest)
        end_fit = None
        if next_same:
            nt0 = toks(nxt_line[len(rest):].strip())[0]
            end_fit = len(new[-1]) + 1 + len(nt0) <= width
        print(f"   GROW {a}-{end} (asked {b}; limit {limit} by {label}): old verbatim {verb}, unique {uniq == 1}; {len(old)} -> {len(new)} lines; my stop: {stop} at {e} (width used {used_w}); new == rule {same_new}")
        print(f"   prefixes first {first!r} rest {rest!r} width {width}; widest {max(len(x) for x in new)}; last {len(new[-1])} ({100 * len(new[-1]) // width}% of width); pairs {len(s['pairs'])} (each once: {ok_pairs})")
        print(f"   at 1e5ac104: lines {an}-{en}")
        print(f"   before ({an - 1}): {prev[:90]!r} len {len(prev)}; same paragraph {prev_same}; first token {t0[:40]!r} ({len(t0)}) fits on it: {start_seam}")
        print(f"   after  ({en + 1}): {nxt_line[:90]!r}; same paragraph {next_same}; its first token fits on the last line: {end_fit}")
        if start_seam:
            bad(k, f"window-start seam: line {an - 1} at 1e5ac104 ({len(prev)}) could take {t0!r}")
        if end_fit:
            bad(k, f"window-end seam: last line ({len(new[-1])}) could take the next line's first token")
        rows.append((k, const, kind, f"{a}-{end}", f"{an}-{en}", "y" if verb else "N", stop, "y" if same_new and ok_pairs else "N"))
        ranges.setdefault(const, []).append((a, end, k, kind))
    print("\n== windows that touch (old lines at 4963cb52)")
    for const, rs in ranges.items():
        rs.sort()
        for (a1, e1, k1, kd1), (a2, e2, k2, kd2) in zip(rs, rs[1:]):
            if a2 <= e1:
                print(f"   OVERLAP {const}: [{k1}] {a1}-{e1} and [{k2}] {a2}-{e2}")
            elif a2 == e1 + 1:
                print(f"   TOUCH {const}: [{k1}] {kd1} {a1}-{e1} then [{k2}] {kd2} {a2}-{e2}; line {a2} at 4963cb52 begins {OLD[const][a2 - 1][:50]!r}")
    print("\n== problems")
    for p in problems:
        print("  ", p)
    print(f"   {len(problems)} problems")
    with open(HERE / "a2_windows_table.tsv", "w", encoding="utf-8") as fh:
        fh.write("block\tfile\tkind\tlines at 4963cb52\tlines at 1e5ac104\told verbatim\tgrowth stop\tnew = old words with pairs only\n")
        for r in rows:
            fh.write("\t".join(str(x) for x in r) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
