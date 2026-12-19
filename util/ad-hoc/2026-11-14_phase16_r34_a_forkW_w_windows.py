#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkW/w_windows.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork W of Lane 16P-R34A: re-derive every block of round 33's spec from its source and 36ef1019's files.

For each block of in/r33_spec_src.txt (parsed with the archived builder's own parse(); the builder is imported from a
scratch copy, tools/r33_spec_build.py, never run as a program):

GROW   - replays the builder's grow() with a trace (each growth step's last-line length, the next line's first token
         and why the window went on; the wrap width used and, where it is narrower than the GROW width, the
         continuation line that would have opened a block at each wider width; the stop reason);
       - checks the built EXACT block's old lines are 36ef1019's lines a..end verbatim and occur once in that file,
         its new lines are this replay's, and occur once in 4963cb52's file (their line range there is printed);
       - checks the new words are the old words with the block's phrase pairs applied once each, and nothing else;
       - checks prefixes (first / rest), no deeper indent, no asked or grown line opening a list item, heading, table
         row, quote, fence or HTML start (a merge), and an even backtick count on every new line;
       - checks, in 4963cb52's file (the final text), the window-start seam (the line before could take the first
         token) and the window-end seam (the last line could take the next line's first token);
SUBLINES - re-applies the pairs in place and compares; prints the line-level changes;
EXACT  - checks the block is copied and its old text occurs once in 36ef1019's file.
Then: windows of one file that touch or overlap, at 36ef1019.

usage: w_windows.py <lane scratch> [--trace]
"""
import difflib
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LANE = Path(sys.argv[1])
TRACE = "--trace" in sys.argv
spec = importlib.util.spec_from_file_location("sb", HERE / "tools" / "r33_spec_build.py")
sb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sb)

FILES = {
    "LEDGER": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "H_1025": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "PR_DRAFT": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS": "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    "H_PARENT": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md",
    "H_R30RP": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md",
    "H_R30F": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md",
    "H_R31RP": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-08_canopy-phase16-round31-reports-in-pass-next.md",
    "H_R31F": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-08_canopy-phase16-round31-frozen-round32-next.md",
    "H_R32RP": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-09_canopy-phase16-round32-reports-in-pass-next.md",
}
T36 = {c: (LANE / "ref_36ef" / p).read_text(encoding="utf-8").split("\n") for c, p in FILES.items()}
T49 = {c: (LANE / "ref_4963" / p).read_text(encoding="utf-8").split("\n") for c, p in FILES.items()}


def built_blocks(path):
    out, cur = [], None
    for line in Path(path).read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@ "):
            cur = {"head": line, "old": [], "new": [], "side": None}
            out.append(cur)
        elif cur is not None:
            if line == "<<<":
                cur["side"] = "old"
            elif line == ">>>":
                cur["side"] = "new"
            elif cur["side"]:
                cur[cur["side"]].append(line)
    # the spec file ends with one newline, so the last block's new side carries one empty string
    if out and out[-1]["new"] and out[-1]["new"][-1] == "":
        out[-1]["new"].pop()
    return out


def find_once(lines, block):
    text, sub = "\n".join(lines), "\n".join(block)
    n = text.count(sub)
    if n != 1:
        return n, None
    return 1, text[: text.index(sub)].count("\n") + 1


def traced_grow(lines, a, b, first, rest, width, pairs, limit, label):
    text = " ".join([lines[a - 1][len(first):].strip()] + [ln[len(rest):].strip() for ln in lines[a:b]])
    pair_problems = []
    for old, new in pairs:
        if text.count(old) != 1:
            pair_problems.append((text.count(old), old[:60]))
        text = text.replace(old, new, 1)
    trace = []
    while True:
        causes, used = [], None
        for w in range(width, width - 11, -1):
            out = sb.wrap(text, w, first, rest)
            op = [ln[len(rest):][:44] for ln in out[1:] if sb.opens(ln[len(rest):], rest)]
            if not op:
                used = w
                break
            causes.append((w, op[0]))
        nxt = b + 1
        if nxt > limit or nxt > len(lines):
            stop = label if nxt > limit else "end of file"
            break
        ln = lines[nxt - 1]
        body = ln[len(rest):]
        if not ln.startswith(rest) or not body.strip() or body[0] == " " or sb.opens(body, rest):
            stop = "paragraph end"
            break
        tok = sb.tokens(body.strip())[0]
        if len(out[-1]) >= 0.8 * width and len(out[-1]) + 1 + len(tok) > width:
            stop = "full"
            break
        why = "last line under 80%" if len(out[-1]) < 0.8 * width else "next token fits"
        trace.append((b, len(out), len(out[-1]), len(tok), why, used))
        text = text + " " + body.strip()
        b = nxt
    return b, out, used, stop, trace, causes, pair_problems


def words_after_pairs(old_lines, first, rest, pairs):
    text = " ".join([old_lines[0][len(first):].strip()] + [ln[len(rest):].strip() for ln in old_lines[1:]])
    for old, new in pairs:
        text = text.replace(old, new, 1)
    return text.split()


def main():
    src = sb.parse(HERE / "in" / "r33_spec_src.txt")
    built = built_blocks(HERE / "in" / "r33_spec.txt")
    assert len(src) == len(built), (len(src), len(built))
    starts = {}
    for blk in src:
        if blk["head"][0] in ("GROW", "WIN", "SUBLINES"):
            starts.setdefault(blk["head"][1], []).append(int(blk["head"][2]))
    spans = {}
    rows = []
    for k, (blk, bb) in enumerate(zip(src, built), 1):
        kind, const = blk["head"][0], blk["head"][1]
        lines36, lines49 = T36[const], T49[const]
        tail = [ln for ln in bb["new"] if ln.startswith("{{+ ")]
        bnew = [ln for ln in bb["new"] if not ln.startswith("{{+ ")]
        flags = []
        if kind == "EXACT":
            raw = "\n".join(blk["raw"]).rstrip("\n")
            braw = "\n".join([bb["head"], "<<<", *bb["old"], ">>>", *bb["new"]])
            n, at = find_once(lines36, bb["old"])
            n49, at49 = find_once(lines49, bnew)
            print(f"[{k}] {const} EXACT copied={raw == braw} old {len(bb['old'])} lines at 36ef :{at} (matches {n}); new found in 4963 at :{at49} (matches {n49}) tail={tail}")
            rows.append((k, const, "EXACT", f":{at}-{at + len(bb['old']) - 1}" if at else "?", f":{at49}-{at49 + len(bnew) - 1}" if at49 else "?", n == 1, "-", "-", "copied"))
            continue
        a, b = int(blk["head"][2]), int(blk["head"][3])
        pairs = []
        for line in blk["body"]:
            if line.startswith("<<< "):
                pairs.append([line[4:], None])
            elif line.startswith(">>> "):
                pairs[-1][1] = line[4:]
        if kind == "SUBLINES":
            old = lines36[a - 1:b]
            new_text = "\n".join(old)
            probs = []
            for p_old, p_new in pairs:
                if new_text.count(p_old) != 1:
                    probs.append((new_text.count(p_old), p_old[:50]))
                new_text = new_text.replace(p_old, p_new.replace("\\n", "\n"), 1)
            new = new_text.split("\n")
            n, at = find_once(lines36, old)
            n49, at49 = find_once(lines49, new)
            ok_old, ok_new = bb["old"] == old, bnew == new
            print(f"[{k}] {const} SUBLINES {a}-{b}: {len(old)} -> {len(new)} lines; pairs {len(pairs)} (problems {probs}); built old verbatim {ok_old}; built new == replay {ok_new}; old once in 36ef {n == 1}; new in 4963 at :{at49} (matches {n49}); widest {max(len(x) for x in new)}")
            sm = difflib.SequenceMatcher(None, old, new, autojunk=False)
            for op, i1, i2, j1, j2 in sm.get_opcodes():
                if op == "equal":
                    continue
                for i in range(i1, i2):
                    print(f"      - :{a + i} [{len(old[i]) - len(old[i].lstrip(' '))}] ({len(old[i])}) {old[i][:150]}")
                for j in range(j1, j2):
                    print(f"      + [{len(new[j]) - len(new[j].lstrip(' '))}] ({len(new[j])}) {new[j][:150]}")
            spans.setdefault(const, []).append((a, b, k))
            rows.append((k, const, "SUBLINES", f":{a}-{b}", f":{at49}-{at49 + len(new) - 1}" if at49 else "?", ok_old and n == 1, "in place", "-", "pairs only" if ok_new and not probs else "CHECK"))
            continue
        first, rest, width = sb.prefix(blk["head"][4]), sb.prefix(blk["head"][5]), int(blk["head"][6])
        nexts = [s for s in starts[const] if s > a]
        limit = min(nexts) - 1 if nexts else len(lines36)
        label = "next block"
        if len(blk["head"]) > 7 and int(blk["head"][7]) < limit:
            limit, label = int(blk["head"][7]), "max end"
        end, out, used, stop, trace, causes, pprob = traced_grow(lines36, a, b, first, rest, width, pairs, limit, label)
        old = lines36[a - 1:end]
        n, at = find_once(lines36, old)
        n49, at49 = find_once(lines49, out)
        ok_old, ok_new = bb["old"] == old, bnew == out
        # words: old words with pairs applied == new words
        w_old = words_after_pairs(old, first, rest, pairs)
        w_new = " ".join([out[0][len(first):]] + [ln[len(rest):] for ln in out[1:]]).split()
        words_ok = w_old == w_new
        # prefixes and openers
        for i, ln in enumerate(old):
            want = first if i == 0 else rest
            if not ln.startswith(want) or (len(ln) > len(want) and ln[len(want)] == " " and want != "> "):
                flags.append(f"old :{a + i} prefix")
            if i > 0 and sb.opens(ln[len(rest):], rest):
                flags.append(f"old :{a + i} opens a block inside the window (merge): {ln[len(rest):][:30]!r}")
        for i, ln in enumerate(out):
            want = first if i == 0 else rest
            if not ln.startswith(want) or (len(ln) > len(want) and ln[len(want)] == " "):
                flags.append(f"new line {i + 1} prefix")
            if i > 0 and sb.opens(ln[len(rest):], rest):
                flags.append(f"new line {i + 1} opens a block")
            if ln.count("`") % 2:
                flags.append(f"new line {i + 1} odd backticks")
            if len(ln) > width:
                flags.append(f"new line {i + 1} over {width} ({len(ln)})")
        odd_old = [a + i for i, ln in enumerate(old) if ln.count("`") % 2]
        # seams in the final text
        seam_start = seam_end = ""
        if at49:
            s, e = at49, at49 + len(out) - 1
            if s > 1:
                prev = lines49[s - 2]
                item = sb.ITEM.match(prev)
                same_para = (prev.startswith(rest) and prev[len(rest):].strip() and not (len(prev) > len(rest) and prev[len(rest)] == " ")) or (item and len(item.group(0)) == len(rest))
                if first == rest and same_para:
                    tok0 = sb.tokens(out[0][len(first):])[0]
                    if len(prev) + 1 + len(tok0) <= width:
                        seam_start = f"START SEAM: 4963 :{s - 1} ({len(prev)}) could take {tok0[:30]!r} ({len(tok0)})"
            if e < len(lines49):
                nxt = lines49[e]
                body = nxt[len(rest):] if nxt.startswith(rest) else ""
                cont = nxt.startswith(rest) and body.strip() and body[0] != " " and not sb.opens(body, rest)
                if cont:
                    tokn = sb.tokens(body.strip())[0]
                    if len(out[-1]) + 1 + len(tokn) <= width:
                        seam_end = f"END SEAM: last line ({len(out[-1])}) could take 4963 :{e + 1}'s {tokn[:30]!r} ({len(tokn)})"
                    elif len(out[-1]) < 0.8 * width:
                        seam_end = f"end: last line {len(out[-1])} (<80%) but next token {len(tokn)} does not fit"
        print(f"[{k}] {const} GROW {a}-{end} (asked {b}) first={blk['head'][4]} rest={blk['head'][5]} width {width} used {used}: {len(old)} -> {len(out)} lines, widest {max(len(x) for x in out)}, last {len(out[-1])}, stop: {stop}{' + ' + tail[0] if tail else ''}")
        print(f"      built old verbatim {ok_old}; old once in 36ef {n == 1}; built new == replay {ok_new}; new in 4963 at :{at49} (matches {n49}); pairs {len(pairs)} problems {pprob}; words = old + pairs only: {words_ok}; old lines with odd backticks {odd_old}")
        if causes:
            print(f"      narrower retry: {causes}")
        if flags:
            print(f"      FLAGS: {flags}")
        if seam_start:
            print(f"      {seam_start}")
        if seam_end:
            print(f"      {seam_end}")
        if TRACE and trace:
            for tb, nl, last, tl, why, u in trace:
                print(f"      grew past :{tb}: {nl} lines, last {last}, next token {tl}: {why} (width used {u})")
        if not words_ok:
            sm = difflib.SequenceMatcher(None, w_old, w_new, autojunk=False)
            for op, i1, i2, j1, j2 in sm.get_opcodes():
                if op != "equal":
                    print(f"      WORDS {op}: [-{' '.join(w_old[i1:i2])[:120]}-] {{+{' '.join(w_new[j1:j2])[:120]}+}}")
        spans.setdefault(const, []).append((a, end, k))
        rows.append((k, const, "GROW", f":{a}-{end}", f":{at49}-{at49 + len(out) - 1}" if at49 else "?", ok_old and n == 1, stop, used, "pairs only" if words_ok and ok_new and not pprob else "CHECK"))
    print("\n== windows that touch or overlap, by file, at 36ef1019")
    for const, sp in spans.items():
        sp.sort()
        for (a1, e1, k1), (a2, e2, k2) in zip(sp, sp[1:]):
            if a2 <= e1 + 1:
                print(f"  {const}: block {k1} :{a1}-{e1} and block {k2} :{a2}-{e2} {'TOUCH' if a2 == e1 + 1 else 'OVERLAP'}")
    print("\n== table")
    print("| # | file | kind | 36ef1019 | 4963cb52 | old verbatim | stop | width used | words |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for r in rows:
        print("| " + " | ".join(str(x) for x in r) + " |")


if __name__ == "__main__":
    main()
