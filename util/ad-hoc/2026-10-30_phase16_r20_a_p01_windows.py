# Archived 2026-10-30: Phase 16 review, round 20, Lane 16P-R20A (replay and re-derivation of round 19's generated pass, its template's assembly, its wrapped texts, records, probes and its archive redo) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p01_windows.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: ind0 -> _ind0.
"""Lane 16P-R20A probe p01: re-derive each spec block of round 19's pass independently of the generator's output.

For each WIN block: re-grow the window the way round 15's generator does (imported from the archived copy), then
check (a) the word sequence of the new text equals the old window's words with the spec's phrase pairs applied, (b)
every new line keeps the window's indentation (first / rest), (c) no new line has an odd number of backticks (and
whether the old window had one), (d) no continuation line opens a Markdown block, (e) widths, and (f) where the old
and new texts sit in 7b300397 and bc31fc3c (1-based line ranges).
For each EXACT block: widths, odd backticks, indentation of each new line against the old text's first line, and
where it landed.

Usage: python3 p01_windows.py <archived generator .py> <spec> <base tree> <frozen tree>
"""

import importlib.util
import re
import sys
from pathlib import Path

gen_path, spec_path, base, frozen = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
spec_mod = importlib.util.spec_from_file_location("gen15", gen_path)
gen = importlib.util.module_from_spec(spec_mod)
spec_mod.loader.exec_module(gen)

FILES = {
    "LEDGER": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "H_1025": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "H_PARENT": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md",
    "PR_DRAFT": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS": "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    "H_R16": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-29_canopy-phase16-round16-frozen-round17-next.md",
    "H_R12F": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-27_canopy-phase16-round12-frozen-round13-next.md",
    "H_R12P": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md",
    "H_R13F": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-28_canopy-phase16-round13-frozen-round14-next.md",
}
btxt = {c: (base / p).read_text(encoding="utf-8") for c, p in FILES.items()}
ftxt = {c: (frozen / p).read_text(encoding="utf-8") for c, p in FILES.items()}


def where(text, sub):
    n = text.count(sub)
    if n != 1:
        return f"found {n} times"
    i = text.index(sub)
    first = text[:i].count("\n") + 1
    return f"{first}-{first + sub.count(chr(10))}"


blocks = gen.parse(spec_path)
starts = {}
for blk in blocks:
    if blk["head"][0] == "WIN":
        starts.setdefault(blk["head"][1], []).append(int(blk["head"][2]))
OPEN = re.compile(r"([-*+] |#|\d+[.)] |>)")
problems = 0
for idx, blk in enumerate(blocks):
    kind, const = blk["head"][0], blk["head"][1]
    lines = btxt[const].split("\n")
    if kind == "WIN":
        a, b = int(blk["head"][2]), int(blk["head"][3])
        first, rest, width = gen.prefix(blk["head"][4]), gen.prefix(blk["head"][5]), int(blk["head"][6])
        nexts = [s for s in starts[const] if s > a]
        limit = min(nexts) - 1 if nexts else len(lines)
        pairs = gen.win_pairs(blk["body"])
        old, new, b2 = gen.window(lines, a, b, first, rest, width, pairs, limit)
        # independent join and replace
        olines = lines[a - 1:b2]
        parts = [olines[0][len(first):]] + [ln[len(rest):] for ln in olines[1:]]
        joined = " ".join(p.strip() for p in parts)
        for o, n in pairs:
            assert joined.count(o) == 1, (idx, o)
            joined = joined.replace(o, n, 1)
        nl = new.split("\n")
        nparts = [nl[0][len(first):]] + [ln[len(rest):] for ln in nl[1:]]
        words_ok = joined.split() == " ".join(nparts).split()
        ind_bad = []
        for k, ln in enumerate(nl):
            want = first if k == 0 else rest
            if not ln.startswith(want) or (len(ln) > len(want) and ln[len(want)] == " "):
                ind_bad.append(k)
        odd_new = [k for k, ln in enumerate(nl) if ln.count("`") % 2]
        odd_old = [k for k, ln in enumerate(olines) if ln.count("`") % 2]
        opens = [ln[len(rest):][:20] for ln in nl[1:] if OPEN.match(ln[len(rest):])]
        widest = max(len(x) for x in nl)
        last_frac = len(nl[-1]) / width
        print(f"[{idx:2d}] WIN {const} asked {a}-{b} grew to {b2}; old@7b30 {where(btxt[const], old)} new@bc31 {where(ftxt[const], new)}; "
              f"words_equal={words_ok} indent_bad={ind_bad} odd_new={odd_new} odd_old={odd_old} opens={opens} widest={widest}/{width} last_line={len(nl[-1])} ({last_frac:.2f})")
        if not words_ok or ind_bad or odd_new or opens or widest > width:
            problems += 1
        # the grown lines: what they were
        if b2 > b:
            print(f"      grown lines {b + 1}-{b2}:")
            for k in range(b + 1, b2 + 1):
                s = lines[k - 1]
                print(f"        {k} [{len(s) - len(s.lstrip(' '))}] ({len(s)}) {s.strip()[:90]}")
    else:
        body = list(blk["body"])
        while body and not body[-1].strip():
            body.pop()
        i, j = body.index("<<<"), body.index(">>>")
        old, new_lines = "\n".join(body[i + 1:j]), body[j + 1:]
        tail = None
        if new_lines and new_lines[-1].startswith("{{+ "):
            tail = new_lines.pop()[4:-2]
        new = "\n".join(new_lines)
        ol = old.split("\n")
        _ind0 = len(ol[0]) - len(ol[0].lstrip(" "))
        odd_new = [k for k, ln in enumerate(new_lines) if ln.count("`") % 2]
        odd_old = [k for k, ln in enumerate(ol) if ln.count("`") % 2]
        widths = [len(x) for x in new_lines]
        inds = sorted({len(x) - len(x.lstrip(" ")) for x in new_lines if x.strip()})
        oinds = sorted({len(x) - len(x.lstrip(" ")) for x in ol if x.strip()})
        print(f"[{idx:2d}] EXACT {const} old@7b30 {where(btxt[const], old)} new@bc31 {where(ftxt[const], new)}; old_lines={len(ol)} new_lines={len(new_lines)}"
              f" old_indents={oinds} new_indents={inds} odd_new={odd_new} odd_old={odd_old} widest_new={max(widths) if widths else 0} tail={tail}")
        if odd_new:
            problems += 1
print("blocks with a problem:", problems)
