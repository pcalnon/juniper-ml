# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4A (replay and re-derivation of round 3's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p14_clientside_and_misc.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4A probe p14: small checks of figures round 3's pass adds.
1. The clientside callbacks in each leg's captured wiring (the "39 clientside-function hashes behind :8052's pacer
   identity"), and every Phase 16 line that mentions the hashes.
2. Item 25's scratch-app T-apply check, as Phase 16 states it.
3. Which of round 2's archived r2_b probes write the two control copies (plant_root/..., prescreen_canary/...).
4. Round 2's archive: of its 15,294 excluded files, how many are blob copies by round 2's OWN listings, and of round 3's
   18,463 excluded, how many by round 3's own (the excludes' stated purpose is files no listing can recognise).
5. Lane 16P-R2A's own wording for round 2's figures ("nearly every").
"""
import fnmatch
import hashlib
import json
import re
from pathlib import Path

LANE = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15/scratchpad/lane16PR4A")
OLD = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/b153cc3a-46db-4512-b6c0-d953d1375d00/scratchpad")
EV = LANE / "evidence" / "reports" / "e2e-canopy-2026-09-02" / "pacer-merged-live"
LED = (LANE / "objs" / "ledger_45f3281f.md").read_text(encoding="utf-8").split("\n")
P16 = 13368 - 1

print("1.")
for f in sorted(EV.glob("2026-10-10_leg*_dash_dependencies_*.json")):
    d = json.loads(f.read_text(encoding="utf-8"))
    print("  ", f.name, "callbacks", len(d), "clientside", sum(1 for c in d if c.get("clientside_function")))
for i in range(P16, len(LED)):
    if re.search(r"\bhash", LED[i], re.I):
        print(f"   ledger:{i + 1}: {LED[i].strip()[:220]}")

print("2.")
for i in range(P16, len(LED)):
    if re.search(r"scratch.app|scratch app", LED[i], re.I):
        print(f"   ledger:{i + 1}: {LED[i].strip()[:240]}")

print("3.")
T45 = LANE / "trees" / "t_45f3281f" / "util" / "ad-hoc"
for p in sorted(T45.glob("2026-10-24_phase16_r2_b_*.py")):
    t = p.read_text(encoding="utf-8")
    hits = [k for k in ("plant_root", "prescreen_canary", "2026-10-10_phase12_r1_a1_deps_diff", "canary_2026-10-04_f058_census_v2_live") if k in t]
    if hits:
        print("  ", p.name, hits)

print("4.")
B = LANE / "blobs"


def ml_ids(name):
    return {ln.split(" ", 1)[0] for ln in (B / f"ml_{name}.txt").read_text(encoding="utf-8").splitlines() if ln.strip()}


def canopy_ids(name):
    return {ln.split("\t", 1)[0].split()[3] for ln in (B / f"canopy_{name}.raw").read_text(encoding="utf-8").splitlines() if ln.startswith(":")}


def bid(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


R2 = set().union(*[ml_ids(c) for c in ["1c38266a", "2a69b817", "3050eaec", "486e05ba", "f694a450"]],
                 *[canopy_ids(c) for c in ["25c5c887", "4f69524b", "afed03f0", "bd001153", "v0.6.0", "v0.7.0", "v0.8.0", "v0.8.1"]])
R3 = R2 | ml_ids("5b6fdb57")
E2 = {"a": ["after/*", "after_rerun/*", "before/*", "replay/*", "g5cq/orig/*", "g5cq/pyc/*", "g5cq/runs/*", "g5cq/scope486/*",
            "g5cq/t3050/*", "g5cq/t486/*", "reloc/canopy/*", "reloc/port/*", "pair/orig_*", "dm_*.py"],
      "b": ["p16port/*", "plant_root/*", "prescreen_canary/*", "replay_root/*", "target_root/*", "tree*/*"]}
E3 = {"a": ["replay/*", "want/*", "src/*", "t5b6f/*", "t3050/*", "ta0c7/*", "t486e/*", "gate_tree/*", "canopy/*", "blobs/*",
            "reloc/relocator_486e.py", "arch/fixer_work/*", "pairs/*/*", "cq/rebuilt/*", "cq/refusal_work/*"],
      "b": ["out/*", "tree_*/*", "replay/*"]}
for label, lanes, excl, known in (("round 2", {"a": OLD / "lane16PR2A", "b": OLD / "lane16PR2B"}, E2, R2),
                                  ("round 3", {"a": OLD / "lane16PR3A", "b": OLD / "lane16PR3B"}, E3, R3)):
    n_ex = n_known = 0
    for name, root in lanes.items():
        for f in root.rglob("*.py"):
            if "__pycache__" in f.parts:
                continue
            rel = f.relative_to(root).as_posix()
            if any(fnmatch.fnmatch(rel, g) for g in excl[name]):
                n_ex += 1
                if bid(f.read_bytes()) in known:
                    n_known += 1
    print(f"   {label}: excluded {n_ex}; of them blob copies by the round's own listings: {n_known}; not recognisable: {n_ex - n_known}")

print("5.")
r2 = (LANE / "objs" / "round2_reports.md").read_text(encoding="utf-8").split("\n")
for i, ln in enumerate(r2):
    if re.search(r"nearly every|every other figure|every figure", ln):
        print(f"   round2_reports:{i + 1}: {ln.strip()[:200]}")
