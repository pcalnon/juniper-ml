# Archived 2026-11-06: Phase 16 review, round 28, Lane 16P-R28A (replay and re-derivation of round 27's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o archived twice, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'win_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: ind_ok -> _ind_ok, st -> _st.
"""Lane 16P-R28A: independent check of round 27's spec windows against bec1f529's files.

For every EXACT block of the built spec, find its old lines in the bec1f529 file, then (for GROW-derived blocks)
re-apply the source spec's phrase pairs to the joined old text and compare the word sequence with the new lines,
check prefixes, widths, backtick parity, block openers, greedy-wrap tightness inside the window, and seams at the
window's start and end; for SUBLINES blocks re-apply the pairs in place. Report windows that touch.
Usage: python3 win_check.py <spec_src> <spec> <tree root>
"""

import re
import sys
from pathlib import Path

FILES = {
    "LEDGER": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "H_1025": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "H_PARENT": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md",
    "PR_DRAFT": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS": "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    "H_R25RP": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-04_canopy-phase16-round25-reports-in-pass-next.md",
    "H_R25F": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md",
    "H_R26RP": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-04_canopy-phase16-round26-reports-in-pass-next.md",
}
OPENER = re.compile(r"^([-*+] |#{1,6}( |$)|\d+[.)] |\||>|```|~~~|<[A-Za-z!/?])")
ITEM = re.compile(r"^ *([-*+]|\d+[.)]) ")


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


def pfx(t):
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


def exact_parts(blk):
    old, new, side = [], [], None
    for ln in blk["body"]:
        if ln == "<<<":
            side = "o"
        elif ln == ">>>":
            side = "n"
        elif side == "o":
            old.append(ln)
        elif side == "n":
            new.append(ln)
    while new and new[-1] == "":
        new.pop()
    tail = [x for x in new if x.startswith("{{+ ")]
    new = [x for x in new if not x.startswith("{{+ ")]
    return old, new, tail


def find(lines, old):
    hits = [i for i in range(len(lines) - len(old) + 1) if lines[i:i + len(old)] == old]
    return hits


def main():
    src = parse(sys.argv[1])
    spec = parse(sys.argv[2])
    root = Path(sys.argv[3])
    texts = {c: (root / p).read_text(encoding="utf-8").split("\n") for c, p in FILES.items()}
    assert len(src) == len(spec), (len(src), len(spec))
    ranges = {}
    problems = 0
    for k, (s, e) in enumerate(zip(src, spec), 1):
        kind, const = s["head"][0], s["head"][1]
        old, new, tail = exact_parts(e)
        lines = texts[const]
        hits = find(lines, old)
        if len(hits) != 1:
            print(f"[{k}] {const}: old found {len(hits)} times")
            problems += 1
            continue
        a = hits[0] + 1
        b = a + len(old) - 1
        ranges.setdefault(const, []).append((a, b, k))
        pairs = []
        for ln in s["body"]:
            if ln.startswith("<<< "):
                pairs.append([ln[4:], None])
            elif ln.startswith(">>> "):
                pairs[-1][1] = ln[4:]
        msg = []
        if kind == "EXACT":
            # an append block: the source's own old/new
            so, sn, _st = exact_parts(s)
            msg.append(f"EXACT copied, src old==spec old {so == old}, src new==spec new {sn == new}, tail {tail}")
            print(f"[{k}] {const} {a}-{b} {' '.join(msg)}")
            continue
        if kind == "SUBLINES":
            t = "\n".join(old)
            for po, pn in pairs:
                c = t.count(po)
                if c != 1:
                    msg.append(f"pair occurs {c}x")
                t = t.replace(po, pn.replace("\\n", "\n"), 1)
            same = t.split("\n") == new
            _ind_ok = True
            for ln in new:
                if ln not in old:
                    # an inserted or changed line: report its indent and its neighbours'
                    msg.append(f"changed line indent {len(ln) - len(ln.lstrip(' '))}")
            print(f"[{k}] {const} SUBLINES {a}-{b}: pairs reproduce new: {same}; {'; '.join(msg)}")
            problems += not same
            continue
        first, rest, width = pfx(s["head"][4]), pfx(s["head"][5]), int(s["head"][6])
        # prefixes of the old lines
        bad_old = [i for i, ln in enumerate(old) if not ln.startswith(first if i == 0 else rest)]
        joined = " ".join([old[0][len(first):].strip()] + [ln[len(rest):].strip() for ln in old[1:]])
        for po, pn in pairs:
            c = joined.count(po)
            if c != 1:
                msg.append(f"pair occurs {c}x: {po[:50]!r}")
            joined = joined.replace(po, pn, 1)
        words_new = " ".join([new[0][len(first):]] + [ln[len(rest):] for ln in new[1:]]).split()
        same_words = joined.split() == words_new
        # prefixes of the new lines, no extra space after a prefix
        badp = []
        for i, ln in enumerate(new):
            p = first if i == 0 else rest
            if not ln.startswith(p):
                badp.append(i)
            elif len(ln) > len(p) and ln[len(p)] == " ":
                badp.append(i)
        over = [i for i, ln in enumerate(new) if len(ln) > width]
        odd_new = [i for i, ln in enumerate(new) if ln.count("`") % 2]
        odd_old = [i for i, ln in enumerate(old) if ln.count("`") % 2]
        opens_new = [i for i, ln in enumerate(new) if i and OPENER.match(ln[len(rest):])]
        items_old = sum(1 for ln in old if ITEM.match(ln))
        items_new = sum(1 for ln in new if ITEM.match(ln))
        struct_old = [i for i, ln in enumerate(old) if ln.lstrip().startswith(("|", "```", "~~~", "#"))]
        # greedy tightness inside the window
        loose = []
        for i in range(len(new) - 1):
            nt = toks(new[i + 1][len(rest):])[0]
            if len(new[i]) + 1 + len(nt) <= width:
                loose.append((i, len(new[i]), nt[:20]))
        # start seam
        start = ""
        if a > 1:
            prev = lines[a - 2]
            t0 = toks(new[0][len(first):])[0]
            cont = first == rest
            same_para = prev.strip() and (prev.startswith(rest) and not prev[len(rest):].startswith(" ")) and not OPENER.match(prev.lstrip()) if cont else False
            item = ITEM.match(prev)
            if cont and item and len(item.group(0)) == len(rest):
                same_para = True
            if cont and same_para and len(prev) + 1 + len(t0) <= width:
                start = f"START SEAM: line {a - 1} ({len(prev)}) could take {t0!r}"
            elif cont:
                start = f"start: prev line {a - 1} len {len(prev)} +1+{len(t0)} = {len(prev) + 1 + len(t0)} (same para {bool(same_para)})"
            else:
                start = "start: opens its item/para"
        # end seam
        end = ""
        if b < len(lines):
            nxt = lines[b]
            body = nxt[len(rest):] if nxt.startswith(rest) else None
            if body and body.strip() and body[0] != " " and not OPENER.match(body) and not (not rest and body.startswith("#")):
                t1 = toks(body.strip())[0]
                if len(new[-1]) + 1 + len(t1) <= width:
                    end = f"END SEAM: last {len(new[-1])} could take {t1!r} from line {b + 1}"
                else:
                    end = f"end: next line {b + 1} continues; last {len(new[-1])} +1+{len(t1)} > {width}"
                if len(new[-1]) < 0.8 * width:
                    end += f" (last under 80%: {len(new[-1])})"
            else:
                end = f"end: line {b + 1} does not continue ({nxt[:30]!r})"
        print(f"[{k}] {const} GROW {a}-{b} first {first!r} rest {rest!r} w {width}: words same {same_words}; old-prefix bad {bad_old}; new-prefix bad {badp}; over {over}; odd new {odd_new} (old {odd_old}); openers {opens_new}; items {items_old}->{items_new}; struct {struct_old}; loose {loose}; {msg}")
        print(f"     {start}")
        print(f"     {end}; last {len(new[-1])}")
        problems += (not same_words) + bool(badp) + bool(over) + bool(opens_new) + (items_old != items_new) + bool(loose) + ("SEAM" in start) + ("SEAM" in end)
    for const, rs in ranges.items():
        rs.sort()
        for (a1, b1, k1), (a2, b2, k2) in zip(rs, rs[1:]):
            gap = a2 - b1 - 1
            flag = "TOUCH" if gap <= 0 else ""
            print(f"{const}: [{k1}] {a1}-{b1} and [{k2}] {a2}-{b2}: gap {gap} {flag}")
            problems += gap <= 0
    print(f"problems: {problems}")


if __name__ == "__main__":
    main()
