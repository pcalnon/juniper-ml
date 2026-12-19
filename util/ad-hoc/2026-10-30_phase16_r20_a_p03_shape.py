# Archived 2026-10-30: Phase 16 review, round 20, Lane 16P-R20A (replay and re-derivation of round 19's generated pass, its template's assembly, its wrapped texts, records, probes and its archive redo) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p03_shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R20A probe p03: the shape of round 19's added lines and of the nine files it changed.

1. Every line `git diff -U0 7b300397 bc31fc3c` adds, by path: over 512 anywhere; over 118 in the ledger, h1025 and
   the archive record; over 140 in the parent. For each, the pass block (WIN / EXACT / R19_RECORD / R19_ARCHIVE) whose
   new text holds it, and whether round 19's width gate inputs hold it byte for byte.
2. Added lines in the nine files with an odd number of backticks.
3. Added lines in the nine files that end before the paragraph's wrap without cause: the next line's first unit (a
   whole code span if it starts with one, else its first word) would have fitted.
4. Table rows of the nine frozen files whose cell count differs from their table's header.

Usage: python3 p03_shape.py <diff -U0> <frozen tree> <pass .py> <spec> <archived generator> <gate file> [<gate file> ...]
"""

import importlib.util
import re
import sys
from pathlib import Path

diff_path, frozen, pass_path, spec_path, gen_path = (Path(a) for a in sys.argv[1:6])
gate_files = [Path(a) for a in sys.argv[6:]]

LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
H_1025 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md"
H_PARENT = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md"
ARCHIVE_RUNS = "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md"
NINE = [LEDGER, H_1025, H_PARENT, "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md", ARCHIVE_RUNS,
        "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-29_canopy-phase16-round16-frozen-round17-next.md",
        "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-27_canopy-phase16-round12-frozen-round13-next.md",
        "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md",
        "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-28_canopy-phase16-round13-frozen-round14-next.md"]
LIMIT = {LEDGER: 118, H_1025: 118, ARCHIVE_RUNS: 118, H_PARENT: 140}

# the pass's blocks
ps = importlib.util.spec_from_file_location("pass19", pass_path)
pmod = importlib.util.module_from_spec(ps)
sys.argv_saved = sys.argv
ps.loader.exec_module(pmod)
gs = importlib.util.spec_from_file_location("gen15", gen_path)
gen = importlib.util.module_from_spec(gs)
gs.loader.exec_module(gen)
kinds = [b["head"][0] for b in gen.parse(spec_path)]
assert len(kinds) == len(pmod.SUBS), (len(kinds), len(pmod.SUBS))


def block_of(path, line):
    hits = []
    if line in pmod.R19_RECORD.split("\n"):
        hits.append("R19_RECORD")
    if line in pmod.R19_ARCHIVE.split("\n"):
        hits.append("R19_ARCHIVE")
    for k, (p, _o, n) in enumerate(pmod.SUBS):
        if p == path and line in n.split("\n"):
            hits.append(f"sub{k}:{kinds[k]}")
    return hits or ["(not in the pass)"]


gate_lines = set()
for g in gate_files:
    for ln in g.read_text(encoding="utf-8").split("\n"):
        if ln.startswith("+") and not ln.startswith("+++"):
            gate_lines.add(ln[1:])

# parse the diff
added = {}
cur = None
newno = 0
for ln in diff_path.read_text(encoding="utf-8").split("\n"):
    if ln.startswith("+++ "):
        cur = ln[6:] if ln.startswith("+++ b/") else None
        added.setdefault(cur, [])
        continue
    m = re.match(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", ln)
    if m:
        newno = int(m.group(1))
        continue
    if cur and ln.startswith("+"):
        added[cur].append((newno, ln[1:]))
        newno += 1

print("== 1. widths")
total = 0
for path, items in added.items():
    total += len(items)
    lim = LIMIT.get(path)
    for no, s in items:
        over512 = len(s) > 512
        overlim = lim is not None and len(s) > lim
        if over512 or overlim:
            print(f"  {path}:{no} width {len(s)} (limit {lim if overlim else 512}); block {block_of(path, s)}; in the gate's inputs: {s in gate_lines}")
print(f"  added lines in all {len(added)} paths: {total}")
print("  added lines per path (nine):", {p.split('/')[-1][:40]: len(added.get(p, [])) for p in NINE})

print("== 2. odd backticks in the nine files' added lines")
for path in NINE:
    for no, s in added.get(path, []):
        if s.count("`") % 2:
            print(f"  {path}:{no} ({s.count('`')} backticks) {s[:100]}")

print("== 3. short breaks without cause (the next line's first unit would have fitted)")
WRAP = {LEDGER: 118, H_1025: 118, ARCHIVE_RUNS: 118, H_PARENT: 135}


def first_unit(rest):
    if rest.startswith("`") or rest.startswith("(`"):
        lead = 1 if rest.startswith("(") else 0
        j = rest.find("`", lead + 1)
        if j == -1:
            return rest.split()[0]
        k = j + 1
        while k < len(rest) and rest[k] != " ":
            k += 1
        return rest[:k]
    return rest.split()[0]


for path in NINE:
    lines = (frozen / path).read_text(encoding="utf-8").split("\n")
    wrap = WRAP.get(path)
    for no, s in added.get(path, []):
        if no >= len(lines):
            continue
        nxt = lines[no]  # the line after (1-based no -> index no)
        if not s.strip() or not nxt.strip():
            continue
        ind_s = len(s) - len(s.lstrip(" "))
        ind_n = len(nxt) - len(nxt.lstrip(" "))
        body = nxt.lstrip(" ")
        q = s.startswith("> ") and nxt.startswith("> ")
        if q:
            body = nxt[2:].lstrip(" ")
        elif re.match(r"([-*+] |\d+[.)] |#|\||>)", body) or ind_n < ind_s:
            continue  # the next line opens a block, or the paragraph ended
        w = wrap or max(len(x) for x in lines if x.strip())
        unit = first_unit(body)
        if len(s) + 1 + len(unit) <= w:
            print(f"  {path}:{no} ({len(s)}) next unit {unit[:50]!r} ({len(unit)}) fits within {w}: {s[-60:]!r}")

print("== 4. table rows vs header cells")


def cells(row):
    r = row.strip()
    if r.startswith("|"):
        r = r[1:]
    if r.endswith("|") and not r.endswith("\\|"):
        r = r[:-1]
    return len(re.split(r"(?<!\\)\|", r))


for path in NINE:
    lines = (frozen / path).read_text(encoding="utf-8").split("\n")
    i, rows, bad = 0, 0, 0
    while i < len(lines) - 1:
        if lines[i].lstrip().startswith("|") and re.match(r"^\s*\|?\s*:?-{3,}", lines[i + 1]):
            hdr = cells(lines[i])
            j = i + 2
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                rows += 1
                c = cells(lines[j])
                if c != hdr:
                    bad += 1
                    print(f"  {path}:{j + 1} {c} cells, header {hdr}")
                j += 1
            i = j
        else:
            i += 1
    print(f"  {path.split('/')[-1][:60]}: {rows} body rows, {bad} mismatched")
