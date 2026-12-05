#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'g5cq/pair_runs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2A (fork g5cq): run CodeQL-fixed round-1 probes (486e05ba) and their reconstructed originals
(<g5cq>/orig/, the fixer inverted and verified by re-applying it) on identical inputs, and compare.

Each version runs in its own directory <g5cq>/runs/pairs/<case>/<version>/, which holds a copy of the probe and of the
inputs it reads relative to its own directory (D = dirname(__file__)); cwd and TMPDIR are that directory.
Compared byte for byte: exit code, stdout, stderr (the run directory normalised to <D>), and every file under the
run directory afterwards (inputs included, so a probe that altered an input would show).
Probe output is not printed (a few scan for e-mail shapes); only sizes, hashes and the verdict.
"""
import hashlib
import os
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

BASE = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/b153cc3a-46db-4512-b6c0-d953d1375d00/scratchpad/lane16PR2A/g5cq")
AD = BASE / "t486" / "util" / "ad-hoc"
ORIG = BASE / "orig"
IN = BASE / "runs" / "inputs"
PAIRS = BASE / "runs" / "pairs"
P = "2026-10-24_phase16_r1_"

# the changed/ tree: the 296 freeze paths extracted from 3050eaec's archive (same bytes for both versions)
CHANGED = BASE / "runs" / "changed_tree"
if not CHANGED.exists():
    want = [ln.split("\t", 1)[1] for ln in (IN / "freeze_namestatus.txt").read_text().splitlines()]
    with tarfile.open(IN / "freeze_dirs.tar") as tf:
        for p in want:
            data = tf.extractfile(p).read()
            dest = CHANGED / "changed" / p
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)

LIST55 = IN / "list55.txt"
LIST55.write_text("".join(str(f) + "\n" for f in sorted(AD.glob(P + "*.py"))), encoding="utf-8")

# case: (probe suffix, args (relative names are resolved inside D), D-inputs [(src, rel)], needs changed/)
CASES = [
    ("b_probe_relocation_tally", ["reloc_486.jsonl"], [(IN / "reloc_486.jsonl", "reloc_486.jsonl")], False),
    ("b_probe_relocation_tally#3050", ["reloc_3050.jsonl"], [(IN / "reloc_3050.jsonl", "reloc_3050.jsonl")], False),
    ("b_probe_landing_census", ["name_status.txt"], [(IN / "freeze_namestatus.txt", "name_status.txt")], False),
    ("c_check3_figures", ["ledger.md", "ledger_diff.txt"], [(IN / "ledger_3050.md", "ledger.md"), (IN / "ledger_diff.txt", "ledger_diff.txt")], False),
    ("c_check4_refs", ["ledger.md", "ledger_diff.txt", "README.md", "tree.txt"], [(IN / "ledger_3050.md", "ledger.md"), (IN / "ledger_diff.txt", "ledger_diff.txt"), (IN / "port_README_3050.md", "README.md"), (IN / "tree_3050eaec.txt", "tree.txt")], False),
    ("c_extract_changed", [], [(IN / "freeze_namestatus.txt", "freeze_namestatus.txt"), (IN / "tree_3050eaec.txt", "tree_3050eaec.txt"), (IN / "freeze_dirs.tar", "freeze_dirs.tar")], False),
    ("c_check6_home_path", [], [(IN / "home_path_literal_baseline.json", "home_path_literal_baseline.json"), (IN / "freeze_namestatus.txt", "freeze_namestatus.txt")], True),
    ("c_run_home_path_checker", [], [(IN / "freeze_namestatus.txt", "freeze_namestatus.txt"), (IN / "home_path_literal_check.py", "home_path_literal_check.py"), (IN / "home_path_literal_baseline.json", "home_path_literal_baseline.json")], True),
    ("c_run_prescreen", [str(LIST55)], [(IN / "2026-10-05_codeql_python_prescreen.py", "2026-10-05_codeql_python_prescreen.py")], False),
    ("c_check6_md_links", [], [(IN / "tree_3050eaec.txt", "tree_3050eaec.txt"), (IN / "ledger_diff.txt", "ledger_diff.txt"), (IN / "freeze_namestatus.txt", "freeze_namestatus.txt")], True),
    ("c_check6_basic_hooks", [], [(IN / "freeze_namestatus.txt", "freeze_namestatus.txt")], True),
    ("c_check6_secrets", ["changed"], [], True),
    ("c_check6_symbol_loss", [], [(IN / n, n) for n in ("main_census_live.py", "main_census_shim.py", "main_release_trace.py", "main_alias_replay.py")], True),
    ("c_check1_categories", [], [(IN / "freeze_namestatus.txt", "local_namestatus.txt")], False),
    ("c_check2_headers", ["ledger.md", "F-CANOPY-016", "F-CANOPY-019", "F-CANOPY-070", "F-CANOPY-073"], [(IN / "ledger_3050.md", "ledger.md")], False),
    ("c_check2_markdown", ["ledger.md", "13337-14256", "1-400"], [(IN / "ledger_3050.md", "ledger.md")], False),
    ("c_check3_census_windows", ["census.jsonl"], [(IN / "census_totals_rerun.jsonl", "census.jsonl")], False),
    ("c_check5_port_source", [], [(IN / "ledger_a0c7.md", "ledger_a0c7.md"), (IN / "ledger_base.md", "ledger_base.md"), (IN / "port_source_2026-10-10_text.md", "p16port/port_source_2026-10-10_text.md")], False),
    ("a_probes_p09_injection_figures", ["fi1.json", "fi2.json"], [(IN / "2026-10-10_failure_injection.json", "fi1.json"), (IN / "2026-10-10_failure_injection_run2_shim.json", "fi2.json")], False),
    ("a_probes_p11_full_cadence", ["c1.json", "c2.json", "c3.json"], [(IN / "2026-10-10_full_mode_cadence.json", "c1.json"), (IN / "2026-10-10_full_mode_cadence_demo_merge-25c5c887.json", "c2.json"), (IN / "2026-10-10_full_mode_cadence_demo_parent-4f69524b.json", "c3.json")], False),
]


def snapshot(d):
    out = {}
    for dp, _dn, fn in os.walk(d):
        for f in fn:
            p = os.path.join(dp, f)
            with open(p, "rb") as fh:
                out[os.path.relpath(p, d)] = hashlib.sha256(fh.read()).hexdigest()
    return out


if PAIRS.exists():
    shutil.rmtree(PAIRS)
allsame = True
n_cases = 0
for case, args, inputs, needs_changed in CASES:
    suffix = case.split("#")[0]
    probe = P + suffix + ".py"
    res = {}
    for label, src_dir in (("fixed", AD), ("orig", ORIG)):
        d = PAIRS / case.replace("#", "_") / label
        d.mkdir(parents=True)
        shutil.copy(src_dir / probe, d / probe)
        for src, rel in inputs:
            (d / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(src, d / rel)
        if needs_changed:
            shutil.copytree(CHANGED / "changed", d / "changed")
        real_args = [a if os.path.isabs(a) or a.startswith("F-") or a[0].isdigit() else str(d / a) for a in args]
        env = dict(os.environ, TMPDIR=str(d))
        r = subprocess.run([sys.executable, "-B", "-I", str(d / probe), *real_args], cwd=d, capture_output=True, env=env, timeout=900)
        so = r.stdout.replace(str(d).encode(), b"<D>")
        se = r.stderr.replace(str(d).encode(), b"<D>")
        files = snapshot(d)
        files.pop(probe, None)
        res[label] = (r.returncode, so, se, files)
    f, o = res["fixed"], res["orig"]
    same = f == o
    allsame &= same
    n_cases += 1
    print(f"{case:<34} {'IDENTICAL' if same else 'DIFFER'}  rc={f[0]}/{o[0]} stdout={len(f[1])}B/{len(o[1])}B sha={hashlib.sha256(f[1]).hexdigest()[:12]}/{hashlib.sha256(o[1]).hexdigest()[:12]} stderr={len(f[2])}B/{len(o[2])}B files={len(f[3])}/{len(o[3])}")
    if not same:
        if f[0] != o[0]:
            print("    rc differs")
        if f[2] != o[2]:
            print("    stderr fixed tail:", f[2][-300:])
            print("    stderr orig  tail:", o[2][-300:])
        diff_files = sorted(k for k in set(f[3]) | set(o[3]) if f[3].get(k) != o[3].get(k))
        print("    differing files:", diff_files[:10])
    elif f[0] != 0 or f[2]:
        print(f"    (both: rc={f[0]}, stderr tail: {f[2][-200:]!r})")
print(f"{n_cases} cases;", "ALL IDENTICAL" if allsame else "SOME DIFFER")
