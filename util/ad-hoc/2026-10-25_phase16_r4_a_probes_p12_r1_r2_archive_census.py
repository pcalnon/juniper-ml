# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4A (replay and re-derivation of round 3's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p12_r1_r2_archive_census.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4A probe p12: replay rounds 1 and 2's lane-probe archive runs from the lanes' scratch (read-only).

Round 2 (the record, probe_archive_runs.md): listings ml 1c38266a 2a69b817 3050eaec 486e05ba f694a450 and canopy
25c5c887 4f69524b afed03f0 bd001153 v0.6.0 v0.7.0 v0.8.0 v0.8.1; excludes as listed; printed
TOTAL archive=51 left-out-copies=31 excluded=15294 refused=0, of 15,376 files; by content, of the 15,325 left out,
15,276 copies of repository files, 47 reconstructions and 2 control copies.
Round 1 (the record): excludes none; printed TOTAL archive=55 left-out-copies=2250 refused=0; listings NOT recorded,
so candidate listing sets are tried.
Then each round's archived files are rebuilt from their sources (header as the archiver writes it, the label read from
the frozen header) and re-fixed with 5b6fdb57's fixer (the version that fixed them), and compared with 5b6fdb57's
copies byte for byte. Last, every dropped import in rounds 1-3 is located in its source.
"""
import collections
import fnmatch
import importlib.util
import re
import shutil
import subprocess
import sys
from pathlib import Path

LANE = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15/scratchpad/lane16PR4A")
OLD = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/b153cc3a-46db-4512-b6c0-d953d1375d00/scratchpad")
T5B = LANE / "trees" / "t_5b6fdb57" / "util" / "ad-hoc"
T45 = LANE / "trees" / "t_45f3281f" / "util" / "ad-hoc"
B = LANE / "blobs"

spec = importlib.util.spec_from_file_location("archiver", T45 / "2026-10-24_archive_phase16_lane_probes.py")
arch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(arch)


def ml_ids(name):
    return {ln.split(" ", 1)[0] for ln in (B / f"ml_{name}.txt").read_text(encoding="utf-8").splitlines() if ln.strip()}


def canopy_ids(name):
    return {ln.split("\t", 1)[0].split()[3] for ln in (B / f"canopy_{name}.raw").read_text(encoding="utf-8").splitlines() if ln.startswith(":")}


CAN_R2 = ["25c5c887", "4f69524b", "afed03f0", "bd001153", "v0.6.0", "v0.7.0", "v0.8.0", "v0.8.1"]
ML_R2 = ["1c38266a", "2a69b817", "3050eaec", "486e05ba", "f694a450"]
R2_KNOWN = set().union(*[ml_ids(c) for c in ML_R2], *[canopy_ids(c) for c in CAN_R2])
BROAD = R2_KNOWN | ml_ids("5b6fdb57") | ml_ids("45f3281f") | ml_ids("a0c731e2") | canopy_ids("v0.5.0") | canopy_ids("fbf01dff") | canopy_ids("aeeaf29b")


def classify(lanes, excl, known):
    plan, copies, excluded, refused, allfiles = [], [], [], [], []
    for name, root in lanes.items():
        for f in sorted(root.rglob("*.py")):
            if "__pycache__" in f.parts:
                continue
            data = f.read_bytes()
            rel = f.relative_to(root).as_posix()
            bid = arch.blob_id(data)
            allfiles.append((name, rel, bid))
            if any(fnmatch.fnmatch(rel, g) for g in excl.get(name, [])):
                excluded.append((name, rel, bid))
                continue
            if bid in known:
                copies.append((name, rel, bid))
                continue
            text = data.decode("utf-8", errors="replace")
            if arch.SECRET.search(text) or arch.emails(text):
                refused.append((name, rel))
                continue
            plan.append((name, rel, text))
    return plan, copies, excluded, refused, allfiles


# ---------------- round 2
L2 = {"a": OLD / "lane16PR2A", "b": OLD / "lane16PR2B"}
E2 = {"a": ["after/*", "after_rerun/*", "before/*", "replay/*", "g5cq/orig/*", "g5cq/pyc/*", "g5cq/runs/*", "g5cq/scope486/*",
            "g5cq/t3050/*", "g5cq/t486/*", "reloc/canopy/*", "reloc/port/*", "pair/orig_*", "dm_*.py"],
      "b": ["p16port/*", "plant_root/*", "prescreen_canary/*", "replay_root/*", "target_root/*", "tree*/*"]}
plan2, cop2, exc2, ref2, all2 = classify(L2, E2, R2_KNOWN)
print(f"R2 TOTAL archive={len(plan2)} left-out-copies={len(cop2)} excluded={len(exc2)} refused={len(ref2)} of {len(all2)}  (record: 51 / 31 / 15294 / 0 of 15,376)")
left = cop2 + exc2
n_copy = sum(1 for x in left if x[2] in BROAD)
non = [x for x in left if x[2] not in BROAD]
print(f"R2 left out {len(left)}: blob copies by the broad listings {n_copy}, not copies {len(non)}  (record: 15,276 / 47 + 2)")
groups = collections.Counter()
for n, rel, _b in non:
    g = next((gl for gl in E2[n] if fnmatch.fnmatch(rel, gl)), "(blob-copy rule)")
    groups[(n, g)] += 1
print("   not-copies by glob:", dict(groups))
for n, rel, _b in non:
    if not rel.startswith(("g5cq/orig/",)):
        print("     ", n, rel)
n_copy_r2 = sum(1 for x in left if x[2] in R2_KNOWN)
print(f"   of the left out, blob copies by round 2's own listings: {n_copy_r2}")

# ---------------- round 1
L1 = {"a": OLD / "lane16PA", "b": OLD / "lane16PB", "c": OLD / "lane16PC"}
cands = {
    "r2 listings minus 486e05ba": set().union(*[ml_ids(c) for c in ["1c38266a", "2a69b817", "3050eaec", "f694a450"]], *[canopy_ids(c) for c in CAN_R2]),
    "r2 listings": R2_KNOWN,
    "r2 listings minus canopy tags": set().union(*[ml_ids(c) for c in ["1c38266a", "2a69b817", "3050eaec", "f694a450"]], *[canopy_ids(c) for c in ["25c5c887", "4f69524b", "afed03f0", "bd001153"]]),
    "ml 1c38266a 3050eaec f694a450 + canopy merge/parent/main/0.9.0": set().union(*[ml_ids(c) for c in ["1c38266a", "3050eaec", "f694a450"]], *[canopy_ids(c) for c in ["25c5c887", "4f69524b", "afed03f0", "bd001153"]]),
}
plan1 = None
for label, known in cands.items():
    p, c, e, r, a = classify(L1, {}, known)
    print(f"R1 [{label}]: TOTAL archive={len(p)} left-out-copies={len(c)} refused={len(r)} of {len(a)}  (record: 55 / 2250 / 0)")
    if len(p) == 55 and plan1 is None:
        plan1 = p

# ---------------- rebuild + re-fix with 5b6fdb57's fixer, compare with 5b6fdb57's copies
for rnd, plan, date in (("r1", plan1, "2026-10-24"), ("r2", plan2, "2026-10-24")):
    W = LANE / "work" / f"rebuild_{rnd}"
    if W.exists():
        shutil.rmtree(W)
    W.mkdir(parents=True)
    for n in ["2026-10-24_phase16_probes_codeql_fixes.py", "2026-10-05_codeql_python_prescreen.py"]:
        shutil.copy2(T5B / n, W / n)
    targets = []
    for n, rel, text in plan:
        tgt = f"2026-10-24_phase16_{rnd}_{n}_{rel.replace('/', '_')}"
        targets.append(tgt)
        frozen = (T5B / tgt).read_text(encoding="utf-8")
        hl = frozen.split("\n")[1] if frozen.startswith("#!") else frozen.split("\n")[0]
        m = re.match(rf"# Archived {date}: Phase 16 review, round (\d), (.*) \(lane '([abc])'\)\.$", hl)
        label = m.group(2)
        body, shebang = text, ""
        if body.startswith("#!"):
            a_, _, body = body.partition("\n")
            shebang = a_ + "\n"
        (W / tgt).write_text(shebang + arch.header(date, int(rnd[1]), n, label, rel) + body, encoding="utf-8")
    frozen_set = sorted(p.name for p in T5B.glob(f"2026-10-24_phase16_{rnd}_*.py"))
    print(f"{rnd}: targets {len(targets)}; frozen files {len(frozen_set)}; same names: {sorted(targets) == frozen_set}")
    pre_equal = sum(1 for t in targets if (W / t).read_bytes() == (T5B / t).read_bytes())
    r = subprocess.run([sys.executable, "-I", str(W / "2026-10-24_phase16_probes_codeql_fixes.py"), "--round", rnd], capture_output=True, text=True, cwd=W)
    post = [t for t in targets if (W / t).read_bytes() == (T5B / t).read_bytes()]
    print(f"   before fixing equal: {pre_equal}; fixer: {r.stdout.strip().replace(chr(10), ' | ')}; after fixing equal to 5b6fdb57: {len(post)} of {len(targets)}")
    for t in targets:
        if t not in post:
            print("   DIFFERS:", t)

# ---------------- every dropped import, located in its source
LANEDIR = {("1", "a"): "lane16PA", ("1", "b"): "lane16PB", ("1", "c"): "lane16PC", ("2", "a"): "lane16PR2A", ("2", "b"): "lane16PR2B", ("3", "a"): "lane16PR3A", ("3", "b"): "lane16PR3B"}
print("dropped imports, rounds 1-3 (45f3281f headers):")
for p in sorted(T45.glob("2026-10-2[0-9]_phase16_r[123]_*.py")):
    lines = p.read_text(encoding="utf-8").split("\n")
    hdr = next((ln for ln in lines[:6] if ln.startswith("# CodeQL fixes by")), "")
    m = re.search(r"dropped import\(s\): (.*?)(?:; renamed|\.$)", hdr)
    if not m:
        continue
    rnd, lane = re.match(r"2026-10-2\d_phase16_r(\d)_([abc])_", p.name).groups()
    src_rel = re.search(r"scratch path '([^']+)'", "\n".join(lines[:4])).group(1)
    src = (OLD / LANEDIR[(rnd, lane)] / src_rel).read_text(encoding="utf-8").split("\n")
    imports = [(i + 1, ln) for i, ln in enumerate(src) if re.match(r"^(import |from \S+ import )", ln)]
    mods = re.findall(r"(?:^|, )([\w.]+)(?: \(from `[^`]*`[^)]*\))?", m.group(1))
    for mod in mods:
        where = [(i, ln) for i, ln in imports if re.search(rf"(^import |, ){re.escape(mod)}(,|$| )", ln) or ln.strip() == f"import {mod}"]
        own = [w for w in where if w[1].strip() == f"import {mod}"]
        print(f"   r{rnd}{lane} {p.name[26:70]:44s} {mod:10s} {'OWN LINE' if own else 'MULTI'} {where[:1]} | imports: {[ln for _i, ln in imports]}")
