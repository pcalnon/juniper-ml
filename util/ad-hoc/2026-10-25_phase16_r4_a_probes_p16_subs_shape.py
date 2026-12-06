# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4A (replay and re-derivation of round 3's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p16_subs_shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4A probe p16: for each of round 3's 42 named substitutions, say whether it is whitespace-only (a re-flow)
and, for the rest, print the words it removes and the words it adds; then list every line the pass adds to the ledger,
the handoffs and the README that is longer than the file's usual wrap or unusually short (re-flow quality).
The pass is loaded from the freeze's copy (objs/r3_corrections.py)."""
import difflib
import importlib.util
from pathlib import Path

LANE = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15/scratchpad/lane16PR4A")
spec = importlib.util.spec_from_file_location("r3pass", LANE / "objs" / "r3_corrections.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

for k, (path, old, new) in enumerate(m.SUBS):
    wo, wn = old.split(), new.split()
    short = Path(path).name[:40]
    if wo == wn:
        print(f"{k:2d} {short:40s} WHITESPACE-ONLY")
        continue
    sm = difflib.SequenceMatcher(a=wo, b=wn, autojunk=False)
    rem, add = [], []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag in ("replace", "delete"):
            rem.append(" ".join(wo[i1:i2]))
        if tag in ("replace", "insert"):
            add.append(" ".join(wn[j1:j2]))
    print(f"{k:2d} {short:40s} -[{' | '.join(rem)[:150]}] +[{' | '.join(add)[:220]}]")

print()
print("Added lines by length (pass output vs base), per file:")
BASE = LANE / "replay" / "base"
AFTER = LANE / "replay" / "expected"
for p in sorted(AFTER.rglob("*.md")):
    rel = p.relative_to(AFTER)
    a = (BASE / rel).read_text(encoding="utf-8").split("\n")
    b = p.read_text(encoding="utf-8").split("\n")
    lens = sorted(len(x) for x in a if x.strip() and not x.startswith("|"))
    p95 = lens[int(len(lens) * 0.95)] if lens else 0
    added = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if tag in ("replace", "insert"):
            added += list(range(j1, j2))
    long_ = [(j + 1, len(b[j])) for j in added if len(b[j]) > max(121, p95) and not b[j].startswith("|")]
    short_ = [(j + 1, len(b[j]), b[j].strip()) for j in added if 0 < len(b[j].strip()) < 30 and j + 1 < len(b) and b[j + 1].strip() and not b[j].lstrip().startswith(("-", "|", "#", ">"))]
    print(f"  {rel.name[:60]}: added {len(added)}; p95 width {p95}; longer than max(121, p95): {long_[:8]}; short lines mid-paragraph: {short_[:6]}")
