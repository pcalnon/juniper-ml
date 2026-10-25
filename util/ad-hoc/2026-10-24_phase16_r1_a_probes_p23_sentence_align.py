# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-A (replay and re-derivation) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p23_sentence_align.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed, 1 unused import(s), 0 unread global(s) renamed.
"""Lane 16P-A probe 23: align the 2026-10-10 port source's sentences with Phase 16's (plus the eight edits), and
print, for each source sentence, its best match and the words dropped from it (qualifier hunt). Lane citations
("round N, Lane 12-XX") are stripped first, since the port drops them by design.

Output: one block per source sentence whose best match drops any word outside a stop list, sorted by section."""
import re
import sys
from pathlib import Path

S = Path(sys.argv[1])
src = (S / "port_source_archived.md").read_text()
diff = (S / "ledger_diff.txt").read_text().splitlines()
p16 = "\n".join(l[1:] for l in diff if l.startswith("+") and not l.startswith("+++"))


def clean(t):
    t = re.sub(r"\((?:[^()]*?)(?:Lanes? 12-[A-Z0-9]+[^()]*)\)", "", t)  # parentheticals that cite lanes
    t = re.sub(r";? ?(?:round|rounds) \d+(?: (?:to|and) \d+)?,? Lanes? 12-[A-Z0-9, and-]+", "", t)
    t = re.sub(r"Lanes? 12-[A-Z0-9]+(?:,? (?:and )?12-[A-Z0-9]+)*", "", t)
    t = re.sub(r"\s+", " ", t)
    return t


def sentences(t):
    t = clean(t)
    parts = re.split(r"(?<=[.;:])\s+(?=[A-Z(*`\-])|\n- |\n  - |\n\n", t)
    return [p.strip(" -*") for p in parts if len(p.strip()) > 25]


SW = set("the a an of and or to in on at by for is was were be been it its this that which with as from than but not no".split())
ss = sentences(src)
ps = sentences(p16)
pw = [set(re.findall(r"[\w.%–-]+", p.lower())) for p in ps]
KEYQ = re.compile(r"\b(by the source|not driven|lower bound|median|medians|deduced|not recorded|at least|about|up to|only|every|none|never|all|inferred|not measured|from the source|pending)\b", re.I)
out = []
for s in ss:
    sw = set(re.findall(r"[\w.%–-]+", s.lower()))
    if not sw:
        continue
    best, bi = 0, -1
    for i, w in enumerate(pw):
        j = len(sw & w) / max(1, len(sw | w))
        if j > best:
            best, bi = j, i
    if best < 0.35:
        continue
    dropped = [w for w in sw - pw[bi] if w not in SW and not w.isdigit()]
    qual = [m.group(0).lower() for m in KEYQ.finditer(s) if m.group(0).lower() not in ps[bi].lower()]
    if qual:
        out.append((best, s, ps[bi], qual, dropped))
for best, s, p, qual, dropped in out:
    print(f"--- J={best:.2f} qualifiers missing from best match: {qual}")
    print(f"  SRC: {s[:400]}")
    print(f"  P16: {p[:400]}")
print("blocks:", len(out))
