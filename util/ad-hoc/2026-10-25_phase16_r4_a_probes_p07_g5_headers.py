# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4A (replay and re-derivation of round 3's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p07_g5_headers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4A probe p07: tally the 2026-10-10 header wording of the 70 G5-marked probes at 45f3281f.
The ledger says the header "still reads 'unmodified' (53) or 'modified 2026-10-10 only for CodeQL' (17)".
Prints each distinct header line that mentions ARCHIVED / unmodified / modified, with its count."""
import collections
import importlib.util
from pathlib import Path

LANE = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15/scratchpad/lane16PR4A")
T45 = LANE / "trees" / "t_45f3281f" / "util" / "ad-hoc"
spec = importlib.util.spec_from_file_location("g5", LANE / "objs" / "g5_rewrite.py")
g5 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g5)

marked = sorted(p for p in T45.glob("*.py") if g5.MARKER in p.read_text(encoding="utf-8"))
kinds = collections.Counter()
for p in marked:
    lines = p.read_text(encoding="utf-8").splitlines()
    hit = [ln for ln in lines[:12] if "ARCHIVED" in ln or "nmodified" in ln or "odified" in ln]
    key = " || ".join(h[:120] for h in hit) if hit else "(none)"
    # normalise the round number so the wording groups
    import re
    key = re.sub(r"round \d+", "round N", key)
    kinds[key] += 1
for k, n in kinds.most_common():
    print(n, k)
unmod = sum(1 for p in marked if "unmodified" in "\n".join(p.read_text(encoding="utf-8").splitlines()[:12]))
cq = sum(1 for p in marked if "only for CodeQL" in "\n".join(p.read_text(encoding="utf-8").splitlines()[:12]))
print("files whose first 12 lines say 'unmodified':", unmod, "| 'only for CodeQL':", cq, "| of", len(marked))
