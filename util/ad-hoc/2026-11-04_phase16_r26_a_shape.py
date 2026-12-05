# Archived 2026-11-04: Phase 16 review, round 26, Lane 16P-R26A (replay and re-derivation of round 25's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R26A: shape checks on round 25's changes.

1. Table rows: in each given Markdown file (as at the freeze, extracted under <root>), every table's rows are counted
   against its header row's cells (pipes outside code spans and not escaped).
2. Added lines (from a zero-context diff): over 512 anywhere; over 118 in the ledger, h1025 and the archive record;
   over 140 in the parent; odd backtick counts in added Markdown lines outside fences.
3. Short lines: an added Markdown prose line that is followed in its file by a line of the same paragraph (same
   indentation, not opening a block) whose first token would fit on it at the paragraph's wrap width (the widest line
   of the paragraph, at least 100), reported as a seam.

Usage: python3 shape.py <root> <diff> <md file> ...
"""

import re
import sys
from pathlib import Path

root, diff = Path(sys.argv[1]), Path(sys.argv[2])
mds = sys.argv[3:]
OPENS = re.compile(r"([-*+] |#{1,6}(?: |$)|\d+[.)] |\||>|```|~~~|<[A-Za-z!/?])")


def cells(row):
    out, cur, in_span, k = [], "", False, 0
    s = row.strip()
    while k < len(s):
        ch = s[k]
        if ch == "`":
            in_span = not in_span
        if ch == "\\" and k + 1 < len(s):
            cur += s[k:k + 2]
            k += 2
            continue
        if ch == "|" and not in_span:
            out.append(cur)
            cur = ""
        else:
            cur += ch
        k += 1
    out.append(cur)
    if out and out[0].strip() == "":
        out = out[1:]
    if out and out[-1].strip() == "":
        out = out[:-1]
    return len(out)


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


print("== 1. tables")
for p in mds:
    lines = (root / p).read_text(encoding="utf-8").split("\n")
    in_fence, k, bad, ntab = False, 0, 0, 0
    while k < len(lines):
        ln = lines[k]
        if ln.lstrip().startswith(("```", "~~~")):
            in_fence = not in_fence
        if not in_fence and ln.lstrip().startswith("|") and k + 1 < len(lines) and re.match(r"^\s*\|?\s*:?-{3,}", lines[k + 1]):
            ntab += 1
            want = cells(ln)
            j = k
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                got = cells(lines[j])
                if got != want:
                    bad += 1
                    print(f"   {Path(p).name}:{j + 1}: {got} cells against the header's {want}")
                j += 1
            k = j
            continue
        k += 1
    print(f"   {Path(p).name}: {ntab} tables, {bad} mismatched rows")

print("== 2. added lines")
cur, added = None, {}
for ln in diff.read_text(encoding="utf-8").split("\n"):
    if ln.startswith("+++ "):
        cur = ln[6:] if ln.startswith("+++ b/") else None
        continue
    if ln.startswith("@@ "):
        m = re.match(r"@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", ln)
        start = int(m.group(1))
        n_new = 0
        continue
    if cur and ln.startswith("+") and not ln.startswith("+++"):
        added.setdefault(cur, []).append((start + n_new, ln[1:]))
        n_new += 1
LIM = {"notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md": 118,
       "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md": 118,
       "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md": 118,
       "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md": 140}
total = 0
for p, rows in sorted(added.items()):
    total += len(rows)
    lim = LIM.get(p)
    over512 = [(n, len(t)) for n, t in rows if len(t) > 512]
    overlim = [(n, len(t)) for n, t in rows if lim and len(t) > lim]
    odd = []
    if p.endswith(".md"):
        lines = (root / p).read_text(encoding="utf-8").split("\n")
        fence = [False] * (len(lines) + 2)
        inf = False
        for i, x in enumerate(lines, 1):
            if x.lstrip().startswith(("```", "~~~")):
                inf = not inf
                fence[i] = True
            else:
                fence[i] = inf
        odd = [n for n, t in rows if t.count("`") % 2 and not fence[n]]
    if over512 or overlim or odd:
        print(f"   {p}: {len(rows)} added; over 512 {over512[:6]}{'...' if len(over512) > 6 else ''}; over {lim} {overlim[:6]}; odd backticks {odd[:12]}{'...' if len(odd) > 12 else ''}")
print(f"   {total} added lines in {len(added)} files")

print("== 3. short lines in added Markdown prose")
for p, rows in sorted(added.items()):
    if not p.endswith(".md") or "consensus/" in p or "drafts/lane16" in p:
        continue
    lines = (root / p).read_text(encoding="utf-8").split("\n")
    for n, t in rows:
        if n >= len(lines) or not t.strip():
            continue
        nxt = lines[n]
        ind = len(t) - len(t.lstrip(" "))
        if t.lstrip().startswith(">"):
            pre = t[:len(t) - len(t.lstrip(" "))] + "> "
        else:
            m = re.match(r"^( *)(?:[-*+]|\d+[.)]) ", t)
            pre = " " * (len(m.group(0))) if m else " " * ind
        if not nxt.startswith(pre) or not nxt[len(pre):].strip() or nxt[len(pre):][:1] == " " or OPENS.match(nxt[len(pre):]):
            continue
        if t.rstrip().endswith(("|",)) or t.lstrip().startswith(("|", "```")):
            continue
        tok = tokens(nxt[len(pre):].strip())[0]
        # the paragraph's wrap: the widest of this line's neighbours, at least 100
        para = [len(x) for x in lines[max(0, n - 6):n + 5] if x.strip()]
        wrapw = max(max(para), 100)
        if len(t) + 1 + len(tok) <= min(wrapw, 118 if "consolidated" not in p else 140):
            print(f"   {Path(p).name}:{n} ({len(t)}) could take {tok[:40]!r} from :{n + 1} (wrap {wrapw})")
