# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4A (replay and re-derivation of round 3's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p08_g5_gate_on_freeze.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4A probe p08: run gate G5's whole-scope check (the CI form of util/home_path_literal_check.py) over
45f3281f's tracked util/, scripts/ and .github/ files, against 45f3281f's baseline, with the gate's own functions.

The tree comes from `git archive 45f3281f -- util scripts .github conf/home_path_literal_baseline.json` (a git archive
holds exactly the tracked files, so it stands in for `git ls-files`). The gate module is loaded from the freeze's
copy; only its file enumeration is replaced. Prints every file over its baseline and every file Phase 16 adds that
holds a literal line. A planted literal in a scratch copy shows the check could fail.
"""
import importlib.util
import tarfile
from pathlib import Path

LANE = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15/scratchpad/lane16PR4A")
ROOT = LANE / "trees" / "g5scope_45f3281f"
ROOT.mkdir(parents=True, exist_ok=True)
with tarfile.open(LANE / "objs" / "g5scope_45f3281f.tar") as tf:
    members = tf.getnames()
    tf.extractall(ROOT, filter="data")

spec = importlib.util.spec_from_file_location("g5gate", LANE / "objs" / "home_path_literal_check.py")
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)

tracked = sorted(m for m in members if gate.in_scope(m) and (ROOT / m).is_file())
rels = gate.readable(ROOT, tracked)
found = gate.scan(ROOT, rels)
base = gate.load_baseline(ROOT / "conf" / "home_path_literal_baseline.json")
over = {rel: (len(h), base.get(rel, 0)) for rel, h in found.items() if len(h) > base.get(rel, 0)}
print(f"in scope: {len(rels)} files; holding literal lines: {len(found)}; over baseline: {len(over)}")
for rel, (n, m) in sorted(over.items()):
    print(f"  FAIL {rel}: {n} literal lines; baseline allows {m}")

added = set()
for ln in (LANE / "objs" / "namestatus_branch.txt").read_text(encoding="utf-8").splitlines():
    st, *paths = ln.split("\t")
    if st.startswith(("A", "R", "C")):
        added.add(paths[-1])
mine = sorted(r for r in found if r in added)
print(f"files Phase 16's branch adds that hold literal lines: {len(mine)}")
for r in mine:
    print("   ", r, len(found[r]), "baseline", base.get(r, 0))
in_scope_added = sorted(r for r in rels if r in added)
print(f"files Phase 16's branch adds in G5's scope: {len(in_scope_added)}")

# non-vacuity: plant one literal in a scratch copy of a round-3 probe and re-scan that file alone
plant = LANE / "work" / "g5plant"
plant.mkdir(parents=True, exist_ok=True)
probe = next(r for r in in_scope_added if "_phase16_r3_" in r)
data = (ROOT / probe).read_bytes() + ("\nX = \"" + gate.NEEDLE + "/planted\"\n").encode()
(plant / "planted.py").write_bytes(data)
print("planted copy literal lines:", len(gate.literal_lines((plant / "planted.py").read_bytes())), "(should be 1)")
