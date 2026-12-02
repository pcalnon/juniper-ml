#!/usr/bin/env python3
"""Round-2 lane b: run the FIXED copies (tmp/validation-r2-b/fixed/, made by apply_fixes.py from fixes.json) through
the cases that broke the committed files, and check that the fixes change no committed output. Writes only under
tmp/validation-r2-b/. Run from the worktree root."""
from __future__ import annotations

import copy
import glob
import gzip
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tarfile

W = os.getcwd()
B = os.path.join(W, "tmp", "validation-r2-b")
FIXED = os.path.join(B, "fixed")
T = os.path.join(B, "fx_fixed")
R = os.path.join(W, "reports", "2026-12-01_lmu-equities-skill-study")
SUITES = os.path.expanduser("~/.local/state/juniper-experiments/suites")
FH = os.path.join(FIXED, "util", "ad-hoc", "2026-12-01_lmu_equities_harness.py")
REG = os.path.join(R, "datasets.json")


def run(argv: list[str], label: str, tail: int = 3, env: dict | None = None) -> subprocess.CompletedProcess:
    r = subprocess.run(argv, capture_output=True, text=True, env=env)
    print(f"--- {label}: exit {r.returncode}")
    for line in (r.stdout + r.stderr).strip().splitlines()[-tail:]:
        print(f"    {line[:240]}")
    return r


def harness(*args: str, label: str, tail: int = 3) -> subprocess.CompletedProcess:
    return run(["bash", os.path.join(B, "pyharness.bash"), FH, *args], label, tail)


def load(path: str, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def sweep_cases() -> None:
    print("=== fixed harness: sweep resume check")
    d = os.path.join(T, "sweep")
    os.makedirs(d)
    one = {"datasets": ["aapl_2015-2022_lb8"], "blocks": [{"name": "t", "base": {"readout": "linear", "ridge": 1000.0, "d": 2, "theta": None}}]}
    two = {"datasets": ["aapl_2015-2022_lb8"], "blocks": [{"name": "t", "base": {"readout": "linear", "ridge": 1000.0, "d": 2, "theta": None}}, {"name": "u", "base": {"readout": "linear", "ridge": 1000.0, "d": 3, "theta": None}}]}
    for name, g in (("one.json", one), ("two.json", two)):
        json.dump(g, open(os.path.join(d, name), "w"))
    own = os.path.join(d, "own.jsonl")
    harness("sweep", "--registry", REG, "--grid", os.path.join(d, "one.json"), "--out", own, "--workers", "1", label="fresh sweep")
    harness("sweep", "--registry", REG, "--grid", os.path.join(d, "one.json"), "--out", own, "--workers", "1", label="resume into own records (expect exit 0, 0 tasks)")
    rec = json.loads(open(own).readline())
    foreign = copy.deepcopy(rec)
    foreign["fingerprint"]["harness_sha256"] = "f" * 64
    f1 = os.path.join(d, "foreign.jsonl")
    open(f1, "w").write(json.dumps(foreign) + "\n")
    harness("sweep", "--registry", REG, "--grid", os.path.join(d, "one.json"), "--out", f1, "--workers", "1", label="resume into a foreign harness record (expect exit 2)")
    f2 = os.path.join(d, "foreign_repeat.jsonl")
    open(f2, "w").write(json.dumps(foreign) + "\n")
    harness("sweep", "--registry", REG, "--grid", os.path.join(d, "one.json"), "--out", f2, "--workers", "1", "--repeat", label="--repeat into a foreign record (expect exit 2)")
    harness("--blas-threads", "2", "sweep", "--registry", REG, "--grid", os.path.join(d, "two.json"), "--out", own, "--workers", "1", label="resume at 2 BLAS threads (expect exit 2)")
    harness("sweep", "--registry", REG, "--grid", os.path.join(d, "two.json"), "--out", own, "--workers", "1", label="resume at 1 thread, same code, new task (expect exit 0, 1 task)")


def parity_cases() -> None:
    print("=== fixed harness: parity cell ids, NPZ pick and skip reporting")
    d = os.path.join(T, "parity")
    os.makedirs(d)
    harness("--blas-threads", "2", "parity", "--harcot-study", os.path.join(SUITES, "lmu-equities-c3-confirmation-2019-2026-20261202T013704Z"), "--cells", "c011", "--out", os.path.join(d, "c3_c011.jsonl"), label="live C3 suite, --cells c011 (expect 1 compared, EXACT)")
    rec = json.loads(open(os.path.join(d, "c3_c011.jsonl")).readline())
    print(f"    record cell_id {rec['cell_id']}, exact {rec['exact']}")
    harness("--blas-threads", "2", "parity", "--harcot-study", os.path.join(B, "fx_parity", "P5"), "--out", os.path.join(d, "p5.jsonl"), label="single FOREIGN NPZ fixture (expect skipped, exit 1)", tail=4)
    harness("--blas-threads", "2", "parity", "--harcot-study", os.path.join(SUITES, "lmu-equities-c1-confirmation-2015-2022-20261202T013550Z"), "--out", os.path.join(d, "c1first.jsonl"), label="first C1 run (expect every skip named)", tail=8)


def service_tables_cases() -> None:
    print("=== fixed service_tables")
    st = os.path.join(FIXED, "util", "ad-hoc", "2026-12-01_lmu_equities_service_tables.py")
    fx = os.path.join(B, "fx_service_tables")
    for h in ("harness_default_last", "harness_nondefault_last", "harness_nondefault_only"):
        out = os.path.join(T, f"st_{h}.json")
        run(["python3", st, "--suite", os.path.join(fx, "suite"), "--harcot-study", os.path.join(fx, "harcot"), "--compare-harness", os.path.join(fx, f"{h}.jsonl"), "--registry", os.path.join(fx, "registry.json"), "--out", out], f"fixture {h}", tail=3)
        hc = json.load(open(out))["harness_comparison"]
        print(f"    paired {len(hc)}: {[(c['exact'], c['max_abs_fold_r2_diff']) for c in hc]}")
    harcot = "/home/pcalnon/Development/python/Juniper/juniper-harcot/reports/studies/first-readout-sweep-20261118T010315Z"
    cases = (
        ("l1_service_tables", "lmu-equities-l1-lookback-datasets-20261202T003343Z", ["--harcot-study", harcot]),
        ("c3_confirmation_service_tables", "lmu-equities-c3-confirmation-2019-2026-20261202T013704Z", ["--compare-harness", os.path.join(R, "results", "g06_confirmation.jsonl.gz"), "--registry", os.path.join(R, "datasets_confirmation.json")]),
        ("c1_confirmation_service_tables", "lmu-equities-c1-confirmation-2015-2022-20261202T014235Z", ["--compare-harness", os.path.join(R, "results", "g06_confirmation.jsonl.gz"), "--registry", os.path.join(R, "datasets_confirmation.json")]),
    )
    for table, sid, extra in cases:
        out = os.path.join(T, f"{table}.json")
        r = subprocess.run(["python3", st, "--suite", os.path.join(SUITES, sid), *extra, "--out", out], capture_output=True, text=True)
        same_json = open(out, "rb").read() == open(os.path.join(R, "service", f"{table}.json"), "rb").read()
        line = f"    {table}: JSON byte-identical to the committed one={same_json}"
        if table == "l1_service_tables":
            line += f"; stdout byte-identical to l1_service_tables.md={r.stdout.encode() == open(os.path.join(R, 'service', 'l1_service_tables.md'), 'rb').read()}"
        print(line)
        if table == "c3_confirmation_service_tables":
            print("    C3 table now:\n      " + "\n      ".join(r.stdout.strip().splitlines()[:8]))


def archive_cases() -> None:
    print("=== fixed archive_evidence")
    ae_path = os.path.join(FIXED, "util", "ad-hoc", "2026-12-01_lmu_equities_archive_evidence.py")
    ae = load(ae_path, "fixed_archive_evidence")
    import calendar
    import time

    mtime = calendar.timegm(time.strptime("2026-12-02T00:00:00Z", "%Y-%m-%dT%H:%M:%SZ"))

    def members(tgz):
        out = []
        with tarfile.open(tgz, "r:gz") as tar:
            for m in tar.getmembers():
                out.append((m.name, m.type, m.mode, m.size, m.mtime, m.uid, m.gid, m.uname, m.gname, hashlib.sha256(tar.extractfile(m).read()).hexdigest() if m.isfile() else None))
        return out

    for tgz in sorted(glob.glob(os.path.join(R, "service", "suites", "*", "cells.tar.gz"))):
        sid = os.path.basename(os.path.dirname(tgz))
        work = os.path.join(T, "pack", sid)
        os.makedirs(work)
        with tarfile.open(tgz, "r:gz") as tar:
            assert all((m.isfile() or m.isdir()) and m.name.split("/")[0] == "cells" and ".." not in m.name.split("/") for m in tar.getmembers())
            tar.extractall(work, filter="fully_trusted")
        packed = ae.pack_cells(work, mtime)
        print(f"    {sid}: members equal to the committed tarball's={members(packed) == members(tgz)} ({len(members(packed))}); uncompressed tar identical={gzip.decompress(open(packed, 'rb').read()) == gzip.decompress(open(tgz, 'rb').read())}")
    probe = os.path.join(T, "pack", "probe-dotfile")
    os.makedirs(os.path.join(probe, "cells", "c000-x", "run"))
    for rel in ("cells/c000-x/run/manifest.json", "cells/c000-x/run/.hidden_note", "cells/.cellsindex"):
        open(os.path.join(probe, rel), "w").write("x")
    print(f"    dot-file probe: members {[m[0] for m in members(ae.pack_cells(probe, mtime))]}")
    # the pruned-run-root re-run, with the fixed script
    shutil.copy2(os.path.join(B, "t_archive_rerun.py"), os.path.join(T, "t_archive_rerun_fixed.py"))
    src = open(os.path.join(T, "t_archive_rerun_fixed.py")).read()
    src = src.replace('AE = os.path.join(W, "util", "ad-hoc", "2026-12-01_lmu_equities_archive_evidence.py")', f'AE = {ae_path!r}').replace('FX = os.path.join(W, "tmp", "validation-r2-b", "fx_archive")', 'FX = os.path.join(W, "tmp", "validation-r2-b", "fx_fixed", "fx_archive")')
    open(os.path.join(T, "t_archive_rerun_fixed.py"), "w").write(src)
    run(["python3", os.path.join(T, "t_archive_rerun_fixed.py")], "pruned-run-root re-run with the fixed script", tail=3)


def rerun_bash_case() -> None:
    print("=== fixed rerun_late_evidence.bash (fake harness, one injected difference)")
    env = dict(os.environ)
    env["PY"] = os.path.join(B, "fake_py.bash")
    run(["bash", os.path.join(FIXED, "util", "ad-hoc", "2026-12-02_lmu_equities_rerun_late_evidence.bash"), os.path.join("tmp", "validation-r2-b", "fx_fixed", "rerun")], "expect exit 1 at the first cmp", tail=3, env=env)


def compare_cases() -> None:
    print("=== fixed compare_results")
    c = os.path.join(FIXED, "util", "ad-hoc", "2026-12-02_lmu_equities_compare_results.py")
    fx = os.path.join(B, "fx_compare")
    run(["python3", c, os.path.join(fx, "fresh.jsonl"), os.path.join(fx, "committed_same.jsonl")], "(1) identical (expect 0)", tail=1)
    run(["python3", c, os.path.join(fx, "fresh.jsonl"), os.path.join(fx, "committed_dup.jsonl")], "(2) wrong duplicate copy (expect 1)", tail=2)
    run(["python3", c, os.path.join(fx, "fresh_err.jsonl"), os.path.join(fx, "committed_ok.jsonl")], "(3) fresh error record (expect 1, no traceback)", tail=2)
    run(["python3", c, os.path.join(fx, "fresh_extra.jsonl"), os.path.join(fx, "committed_3.jsonl")], "(4) extra fresh task (expect 0, extra 1)", tail=1)
    run(["python3", c, os.path.join(B, "gz", "g10_posthoc_dev.jsonl"), os.path.join(R, "results", "g10_posthoc_dev.jsonl.gz")], "committed g10 dev vs its own decompression (expect 0)", tail=1)
    run(["python3", c, os.path.join(B, "gz", "s1_ofat.jsonl"), os.path.join(R, "results", "s1_ofat.jsonl.gz")], "committed S1 vs its own decompression, 12 duplicated tasks (expect 0)", tail=1)


def kcheck_cases() -> None:
    print("=== fixed corrections check (K17): committed output unchanged, a null fold difference no longer crashes")
    root = os.path.join(T, "kroot")
    os.makedirs(os.path.join(root, "util", "ad-hoc"))
    os.makedirs(os.path.join(root, "reports"))
    shutil.copy2(os.path.join(FIXED, "util", "ad-hoc", "2026-12-02_lmu_equities_note_corrections_check.py"), os.path.join(root, "util", "ad-hoc"))
    os.symlink(os.path.join(W, "util", "ad-hoc", "2026-12-01_lmu_equities_harness.py"), os.path.join(root, "util", "ad-hoc", "2026-12-01_lmu_equities_harness.py"))
    os.symlink(R, os.path.join(root, "reports", "2026-12-01_lmu-equities-skill-study"))
    out = os.path.join(T, "corrections_check_fixed.txt")
    with open(out, "w") as fh:
        subprocess.run(["bash", os.path.join(B, "pyharness.bash"), os.path.join(root, "util", "ad-hoc", "2026-12-02_lmu_equities_note_corrections_check.py")], stdout=fh, check=True)
    print(f"    output byte-identical to validation/corrections_check_round1.txt: {open(out, 'rb').read() == open(os.path.join(R, 'validation', 'corrections_check_round1.txt'), 'rb').read()}")
    t = open(os.path.join(B, "t_k17_none.py")).read().replace('os.path.join(W, "util", "ad-hoc", "2026-12-02_lmu_equities_note_corrections_check.py")', repr(os.path.join(root, "util", "ad-hoc", "2026-12-02_lmu_equities_note_corrections_check.py"))).replace('FX = os.path.join(W, "tmp", "validation-r2-b", "fx_k17")', 'FX = os.path.join(W, "tmp", "validation-r2-b", "fx_fixed", "fx_k17")')
    open(os.path.join(T, "t_k17_none_fixed.py"), "w").write(t)
    run(["bash", os.path.join(B, "pyharness.bash"), os.path.join(T, "t_k17_none_fixed.py")], "K17 with a null fold difference", tail=3)


def suites_case() -> None:
    print("=== fixed suite comments: cell ids unchanged (dry run)")
    for base in glob.glob(os.path.join(W, "util", "ad-hoc", "2026-12-01_lmu_equities_base_*.yaml")):
        shutil.copy2(base, os.path.join(FIXED, "util", "ad-hoc"))
    for name in ("c0-confirmation-mint", "c3-confirmation-2019-2026"):
        a = subprocess.run(["python3", os.path.join(W, "util", "experiments", "run_suite.py"), "--suite", os.path.join(W, "util", "experiments", "suites", "lmu-equities", f"{name}.yaml"), "--dry-run"], capture_output=True, text=True).stdout
        b = subprocess.run(["python3", os.path.join(W, "util", "experiments", "run_suite.py"), "--suite", os.path.join(FIXED, "util", "experiments", "suites", "lmu-equities", f"{name}.yaml"), "--dry-run"], capture_output=True, text=True).stdout
        ids = lambda s: [ln.split()[0] for ln in s.splitlines() if ln.startswith("  c")]  # noqa: E731
        print(f"    {name}: cell ids identical={ids(a) == ids(b)} ({len(ids(b))})")


def main() -> int:
    shutil.rmtree(T, ignore_errors=True)
    os.makedirs(T)
    sweep_cases()
    parity_cases()
    service_tables_cases()
    archive_cases()
    rerun_bash_case()
    compare_cases()
    kcheck_cases()
    suites_case()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
