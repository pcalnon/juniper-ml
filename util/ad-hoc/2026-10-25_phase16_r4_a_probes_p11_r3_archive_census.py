# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4A (replay and re-derivation of round 3's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p11_r3_archive_census.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4A probe p11: replay round 3's lane-probe archive run from the lanes' scratch (read-only), and check it.

1. The archiver's classification, by its own rules (fnmatch excludes first, then blob id, then the secret and e-mail
   screens), with the listings and excludes probe_archive_runs.md records for round 3. Expected print:
   TOTAL archive=40 left-out-copies=0 excluded=18463 refused=0.
2. Every archive candidate's target exists at 45f3281f, and the 40 archived files are exactly those targets.
3. Each archived file is rebuilt from its source (shebang + header + body, as the archiver writes it); the 40 rebuilt
   files are put beside copies of the freeze's fixer and prescreen and the fixer is run with --round r3; the result must
   equal 45f3281f's copies byte for byte. The fixer's printed alert count is compared with the record (3 in 2 files).
4. By content, every excluded file is classified: a blob copy (by a broader set of listings) or not, by exclude glob.
5. Each lane's own scripts, as its Housekeeping names them, are among the archived.
The lanes' directories are only read. Everything written goes under work/r3census/.
"""
import collections
import fnmatch
import re
import shutil
import subprocess
import sys
from pathlib import Path

LANE = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15/scratchpad/lane16PR4A")
OLD = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/b153cc3a-46db-4512-b6c0-d953d1375d00/scratchpad")
T45 = LANE / "trees" / "t_45f3281f" / "util" / "ad-hoc"
B = LANE / "blobs"
W = LANE / "work" / "r3census"
if W.exists():
    shutil.rmtree(W)
W.mkdir(parents=True)

spec_arch = T45 / "2026-10-24_archive_phase16_lane_probes.py"
import importlib.util
spec = importlib.util.spec_from_file_location("archiver", spec_arch)
arch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(arch)


def ml_ids(name):
    return {ln.split(" ", 1)[0] for ln in (B / f"ml_{name}.txt").read_text(encoding="utf-8").splitlines() if ln.strip()}


def canopy_ids(name):
    out = set()
    for ln in (B / f"canopy_{name}.raw").read_text(encoding="utf-8").splitlines():
        if ln.startswith(":"):
            out.add(ln.split("\t", 1)[0].split()[3])
    return out


R2_LISTINGS = [ml_ids(c) for c in ["1c38266a", "2a69b817", "3050eaec", "486e05ba", "f694a450"]] + [canopy_ids(c) for c in ["25c5c887", "4f69524b", "afed03f0", "bd001153", "v0.6.0", "v0.7.0", "v0.8.0", "v0.8.1"]]
R3_KNOWN = set().union(*R2_LISTINGS) | ml_ids("5b6fdb57")
BROAD = R3_KNOWN | ml_ids("45f3281f") | ml_ids("a0c731e2") | canopy_ids("v0.5.0") | canopy_ids("fbf01dff") | canopy_ids("aeeaf29b")

LANES = {"a": OLD / "lane16PR3A", "b": OLD / "lane16PR3B"}
EXCL = {
    "a": ["replay/*", "want/*", "src/*", "t5b6f/*", "t3050/*", "ta0c7/*", "t486e/*", "gate_tree/*", "canopy/*", "blobs/*",
          "reloc/relocator_486e.py", "arch/fixer_work/*", "pairs/*/*", "cq/rebuilt/*", "cq/refusal_work/*"],
    "b": ["out/*", "tree_*/*", "replay/*"],
}

plan, copies, excluded, refused = [], [], [], []
excl_by_glob = collections.Counter()
excl_files = []
for name, root in LANES.items():
    for f in sorted(root.rglob("*.py")):
        if "__pycache__" in f.parts:
            continue
        data = f.read_bytes()
        rel = f.relative_to(root).as_posix()
        hit = [g for g in EXCL[name] if fnmatch.fnmatch(rel, g)]
        if hit:
            excluded.append((name, rel))
            excl_by_glob[(name, hit[0])] += 1
            excl_files.append((name, rel, hit[0], arch.blob_id(data)))
            continue
        if arch.blob_id(data) in R3_KNOWN:
            copies.append((name, rel))
            continue
        text = data.decode("utf-8", errors="replace")
        bad = []
        if arch.SECRET.search(text):
            bad.append("secret-shape")
        if arch.emails(text):
            bad.append("email-shape")
        if bad:
            refused.append((name, rel, bad))
            continue
        plan.append((name, rel, text))
print(f"1. TOTAL archive={len(plan)} left-out-copies={len(copies)} excluded={len(excluded)} refused={len(refused)}  (record: 40 / 0 / 18463 / 0)")

archived = sorted(p.name for p in T45.glob("2026-10-25_phase16_r3_*.py"))
targets = sorted(f"2026-10-25_phase16_r3_{n}_{rel.replace('/', '_')}" for n, rel, _t in plan)
print(f"2. archived at 45f3281f: {len(archived)}; targets: {len(targets)}; equal sets: {archived == targets}")
for x in sorted(set(archived) ^ set(targets)):
    print("   only one side:", x)

# 3. rebuild, then re-fix with the freeze's fixer
for n in ["2026-10-24_phase16_probes_codeql_fixes.py", "2026-10-05_codeql_python_prescreen.py"]:
    shutil.copy2(T45 / n, W / n)
labels = {}
for n, rel, text in plan:
    tgt = f"2026-10-25_phase16_r3_{n}_{rel.replace('/', '_')}"
    frozen = (T45 / tgt).read_text(encoding="utf-8")
    first = frozen.split("\n", 2)
    hline = first[1] if frozen.startswith("#!") else first[0]
    m = re.match(r"# Archived 2026-10-25: Phase 16 review, round 3, (.*) \(lane '([ab])'\)\.$", hline)
    label = m.group(1) if m else "?"
    labels.setdefault(n, set()).add(label)
    body, shebang = text, ""
    if body.startswith("#!"):
        a, _, body = body.partition("\n")
        shebang = a + "\n"
    (W / tgt).write_text(shebang + arch.header("2026-10-25", 3, n, label, rel) + body, encoding="utf-8")
unfixed_equal = sum(1 for t in targets if (W / t).read_bytes() == (T45 / t).read_bytes())
print(f"3. lane labels read from the headers: {labels}")
print(f"   rebuilt (before the fixer) equal to the freeze: {unfixed_equal} of {len(targets)}")
r = subprocess.run([sys.executable, "-I", str(W / "2026-10-24_phase16_probes_codeql_fixes.py"), "--round", "r3"], capture_output=True, text=True, cwd=W)
print("   fixer:", r.stdout.strip().replace("\n", " | "), "| exit", r.returncode)
after_equal = [t for t in targets if (W / t).read_bytes() == (T45 / t).read_bytes()]
print(f"   rebuilt + fixed equal to the freeze: {len(after_equal)} of {len(targets)}")
for t in targets:
    if t not in after_equal:
        print("   DIFFERS:", t)
for t in targets:
    hdr = [ln for ln in (T45 / t).read_text(encoding="utf-8").split("\n")[:6] if ln.startswith("# CodeQL fixes by")]
    if hdr:
        print("   fix header:", t, "->", hdr[0].split(": ", 1)[1])

# 4. what the excludes hold, by content
by = collections.defaultdict(lambda: [0, 0])
non_copies = collections.defaultdict(list)
for n, rel, g, bid in excl_files:
    k = 0 if bid in BROAD else 1
    by[(n, g)][k] += 1
    if k:
        non_copies[(n, g)].append(rel)
print("4. excluded files by glob: [blob copies (broad listings), not copies]")
for k in sorted(by):
    print(f"   {k[0]} {k[1]:26s} {by[k]}")
for k, v in sorted(non_copies.items()):
    print(f"   non-copies under {k[0]} {k[1]}: {len(v)}; e.g. {v[:4]}")

# 5. the lanes' own scripts by their Housekeeping
own_a = ["cmp_trees.py", "blobcheck.py", "landing_sets.py", "wrap_check.py", "hygiene_scan.py", "triage/sim_phase17.py",
         "reloc/dump_rows.py", "reloc/hand_check.py", "reloc/scan_case_nonvacuous.py", "g5/g5_check.py", "g5/run_gate.py",
         "g5/cq1010_vs_headers.py", "arch/classify_r2_scratch.py", "arch/controls_diff.py", "cq/compile_prescreen.py",
         "cq/r1_header_compare.py", "cq/r2_fix_diffs.py", "cq/invert_fix.py", "cq/rebuild_all.py", "cq/r1_rewritten_lines.py",
         "cq/refusal_tests.py", "pairs/run_pairs.py", "fi/fi_shape.py", "fi/fi_gaps.py", "fi/fi_fires.py", "fi/fi_bracket.py"]
own_b = [f"p{i:02d}_{s}.py" for i, s in enumerate(["replay_setup", "overlap", "extract_trees", "g5_check", "g5_headers", "codeql_probes",
         "reloc_rows", "simulate_phase17", "changed_by_session", "g5_gate", "codeql_prescreen", "restored_unchanged", "hand_tally",
         "handoff_paths"], 1)]
planned = {(n, rel) for n, rel, _t in plan}
miss = [("a", x) for x in own_a if ("a", x) not in planned] + [("b", x) for x in own_b if ("b", x) not in planned]
extra = sorted(planned - {("a", x) for x in own_a} - {("b", x) for x in own_b})
print(f"5. Housekeeping scripts: a {len(own_a)}, b {len(own_b)}; missing from the archive: {miss}; archived but not named: {extra}")
