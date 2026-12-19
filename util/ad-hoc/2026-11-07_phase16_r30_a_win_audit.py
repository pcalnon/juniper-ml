# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30A (replay and re-derivation of round 29's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and one-off, and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'win_audit.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Audit every block of round 29's spec against the files before (2c433c1b) and after (63129d40) the pass.

For each block: its old range in the base file and its new range in the frozen file (each text must occur once), the
GROW block's width/indent/rest from the source spec, and these checks on the new lines:
  - every new line starts with the old block's prefixes (first line `indent`, others `rest`), and no other indent;
  - list items, headings, table rows, fences and quote/HTML openers: same count in old and new;
  - each new line's backtick count is even (no split code span), unless the old line set had odd lines too;
  - width: no new line over the block's width;
  - window end: if the next frozen line continues the paragraph (same `rest` prefix, has text, opens no block), does
    its first token fit on the window's last line? (a seam)
  - window start: if the window's first line continues a paragraph, does its first token fit on the line before?
  - 80% rule: is the window's last line under 80% of the width while the paragraph continues (a non-stop)?
Finally it lists windows whose new ranges touch (end + 1 == next start) in the same file.

Usage (cwd = lane scratch): python3 -I win_audit.py <spec_src> <spec> <base root> <frozen root>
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
    "H_R25F": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md",
    "H_R27RP": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-04_canopy-phase16-round27-reports-in-pass-next.md",
    "H_R28RP": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md",
}
OPENS = re.compile(r"^(\s*)([-*+] |\d+[.)] |#{1,6}( |$)|\||```|~~~|>|<[a-zA-Z/!])")


def blocks(path):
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
    return out


def src_heads(path):
    return [ln for ln in Path(path).read_text(encoding="utf-8").split("\n") if ln.startswith("@@ ")]


def pfx(tok):
    return "> " if tok == "q" else " " * int(tok)


def find(lines, sub):
    hits = [i for i in range(len(lines) - len(sub) + 1) if lines[i:i + len(sub)] == sub]
    return hits


def kinds(lines):
    c = {"list": 0, "head": 0, "table": 0, "fence": 0, "quote/html": 0}
    for ln in lines:
        s = ln.lstrip(" ")
        if re.match(r"^([-*+] |\d+[.)] )", s):
            c["list"] += 1
        elif re.match(r"^#{1,6}( |$)", s):
            c["head"] += 1
        elif s.startswith("|"):
            c["table"] += 1
        elif s.startswith(("```", "~~~")):
            c["fence"] += 1
        elif re.match(r"^<[a-zA-Z/!]", s):
            c["quote/html"] += 1
    return c


def continues(line, rest):
    if not line.startswith(rest) or not line[len(rest):].strip():
        return False
    body = line[len(rest):]
    if rest != "> " and body.startswith(" "):
        return False
    if OPENS.match(body):
        return False
    return True


def main():
    spec_src, spec, base, froz = sys.argv[1:5]
    heads = src_heads(spec_src)
    blks = blocks(spec)
    assert len(heads) == len(blks), (len(heads), len(blks))
    ranges = []
    for k, (head, b) in enumerate(zip(heads, blks), 1):
        kind, const = head.split()[1], head.split()[2]
        f = FILES[const]
        bl = Path(base, f).read_text(encoding="utf-8").split("\n")
        fl = Path(froz, f).read_text(encoding="utf-8").split("\n")
        new = [ln for ln in b["new"] if not ln.startswith("{{+ ")]
        oh, nh = find(bl, b["old"]), find(fl, new)
        if len(oh) != 1 or len(nh) != 1:
            print(f"[{k}] {const} {kind}: old hits {len(oh)}, new hits {len(nh)}")
            continue
        o0, n0 = oh[0] + 1, nh[0] + 1
        o1, n1 = o0 + len(b["old"]) - 1, n0 + len(new) - 1
        ranges.append((const, n0, n1, k))
        notes = []
        if kind == "GROW":
            args = head.split("|")[0].split()
            indent, rest, width = pfx(args[5]), pfx(args[6]), int(args[7])
            if not new[0].startswith(indent) or (indent != "> " and new[0][len(indent):].startswith(" ")):
                notes.append(f"first line prefix not {indent!r}")
            for j, ln in enumerate(new[1:], 1):
                if not ln.startswith(rest) or (rest != "> " and ln[len(rest):].startswith(" ")):
                    notes.append(f"line {n0 + j} prefix not {rest!r}")
            wide = [n0 + j for j, ln in enumerate(new) if len(ln) > width]
            if wide:
                notes.append(f"over {width}: {wide}")
            after = fl[n1] if n1 < len(fl) else ""
            if continues(after, rest):
                tok = after[len(rest):].split()[0]
                if len(new[-1]) + 1 + len(tok) <= width:
                    notes.append(f"END SEAM: next line {n1 + 1}'s first token {tok[:30]!r} fits on {n1} ({len(new[-1])}+1+{len(tok)}<={width})")
                if len(new[-1]) < 0.8 * width:
                    notes.append(f"last line {len(new[-1])} < 80% of {width} while paragraph continues at {n1 + 1}")
            before = fl[n0 - 2] if n0 >= 2 else ""
            if new[0].startswith(rest) and indent == rest and before.strip() and (before.startswith(rest) or before.startswith(rest.rstrip())):
                tok = new[0][len(rest):].split()[0]
                if len(before) + 1 + len(tok) <= width:
                    notes.append(f"START SEAM: first token {tok[:30]!r} fits on line {n0 - 1} ({len(before)}+1+{len(tok)}<={width})")
            ok, nk = kinds(b["old"]), kinds(new)
            if ok != nk:
                notes.append(f"block kinds old {ok} new {nk}")
            odd_new = [n0 + j for j, ln in enumerate(new) if ln.count("`") % 2]
            odd_old = [o0 + j for j, ln in enumerate(b["old"]) if ln.count("`") % 2]
            if odd_new:
                notes.append(f"odd backticks in new lines {odd_new} (old had {odd_old})")
        else:
            ok, nk = kinds(b["old"]), kinds(new)
            if ok != nk:
                notes.append(f"block kinds old {ok} new {nk}")
            odd_new = [n0 + j for j, ln in enumerate(new) if ln.count("`") % 2]
            if odd_new:
                notes.append(f"odd backticks in new lines {odd_new}")
        print(f"[{k}] {const} {kind} old {o0}-{o1} new {n0}-{n1}: {'; '.join(notes) if notes else 'ok'}")
    ranges.sort()
    for (c1, a1, b1, k1), (c2, a2, b2, k2) in zip(ranges, ranges[1:]):
        if c1 == c2 and b1 + 1 >= a2:
            print(f"TOUCH: [{k1}] {c1} {a1}-{b1} and [{k2}] {a2}-{b2}")


if __name__ == "__main__":
    main()
