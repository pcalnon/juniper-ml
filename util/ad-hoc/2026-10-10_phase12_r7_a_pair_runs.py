<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 7 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R7A.5JjGiQ/bin/pair_runs.py
# Written by Lane 12-R7A (measurement re-creation, on round 6's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round7.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/unused-import: an import nothing reads is gone),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Run each CodeQL-edited round-6 probe, verbatim and fixed, on identical inputs in scratch; compare everything.

Compared: exit code, stdout, stderr (with the version's own directory name normalised), and every file the run
wrote under its own directory. Inputs come from the repo/canopy object stores (read-only), never from a lane's dir.
"""
import os
import shutil
import subprocess
import sys
<<<<<<< HEAD
<<<<<<< HEAD
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

W = str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
=======

W = "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

W = str(Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke")
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
S = "/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/scratchpad/lane12R7A.5JjGiQ"
VERB, FIXED = S + "/rebuild_verbatim", S + "/archived_edf"
BASE = S + "/pairs"
PY = sys.executable
ENV = dict(os.environ, TMPDIR=S)


def gshow(rev, path):
    return subprocess.run(["git", "-C", W, "show", f"{rev}:{path}"], capture_output=True, check=True).stdout


def put(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(data)


def snapshot(d):
    out = {}
    for dp, _dn, fn in os.walk(d):
        for f in fn:
            p = os.path.join(dp, f)
            with open(p, "rb") as fh:
                out[os.path.relpath(p, d)] = fh.read()
    return out


if os.path.exists(BASE):
    shutil.rmtree(BASE)
CENSUS_IN = BASE + "/in_census"
D = "reports/e2e-canopy-2026-09-02/pacer-merged-live/"
for n in ("f058-census-25c5c887-run1.json", "f058-census-25c5c887-run2.json", "f058-census-4f69524b-control.json", "f058-census-demo-training-merge-25c5c887.json", "f058-census-demo-training-parent-4f69524b.json"):
    put(os.path.join(CENSUS_IN, (D + n).replace("/", "__")), gshow("edf8984a", D + n))

L = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
R = "reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md"
P5 = "util/ad-hoc/2026-10-10_phase12_ledger_round5_corrections.py"

CASES = {
    "2026-10-10_phase12_r6_b_census_props.py": [[CENSUS_IN]],
    "2026-10-10_phase12_r6_b_cgrep.py": [["grep", "25c5c887", "no freshness guarantee|best-effort", "docs"], ["ls", "25c5c887", "docs/demo"], ["show", "25c5c887", "docs/USER_MANUAL.md", "manual.md"], ["show", "25c5c887", "no/such/file", "x.md"], ["revparse", "25c5c887"]],
    "2026-10-10_phase12_r6_b_replay.py": [[]],
    "2026-10-10_phase12_r6_a_lane_file_census.py": [[]],
}
allsame = True
for probe, runs in CASES.items():
    res = {}
    for label, src in (("verbatim", VERB), ("fixed", FIXED)):
        d = os.path.join(BASE, label, probe[:-3])
        os.makedirs(d)
        shutil.copy(os.path.join(src, probe), os.path.join(d, probe))
        if probe.endswith("_replay.py"):
            put(os.path.join(d, "r4", L.replace("/", "__")), gshow("7942895d", L))
            put(os.path.join(d, "r4", R.replace("/", "__")), gshow("7942895d", R))
            put(os.path.join(d, "r5", L.replace("/", "__")), gshow("3e755469", L))
            put(os.path.join(d, "r5", R.replace("/", "__")), gshow("3e755469", R))
            put(os.path.join(d, "r5", P5.replace("/", "__")), gshow("3e755469", P5))
        outs = []
        for args in runs:
            r = subprocess.run([PY, "-B", "-I", os.path.join(d, probe)] + args, cwd=d, capture_output=True, env=ENV)
            outs.append((r.returncode, r.stdout.replace(d.encode(), b"<D>"), r.stderr.replace(d.encode(), b"<D>")))
        files = snapshot(d)
        files.pop(probe, None)
        res[label] = (outs, files)
    same_out = res["verbatim"][0] == res["fixed"][0]
    same_files = res["verbatim"][1] == res["fixed"][1]
    allsame &= same_out and same_files
    print(f"{probe}: outputs {'IDENTICAL' if same_out else 'DIFFER'}; written files {'IDENTICAL' if same_files else 'DIFFER'} ({len(res['fixed'][1])} files)")
    for i, (rc, so, se) in enumerate(res["fixed"][0]):
        print(f"   run {i}: rc={rc} stdout={len(so)}B stderr={len(se)}B :: {so.decode(errors='replace').strip().splitlines()[-1] if so.strip() else ''}")
print("ALL IDENTICAL" if allsame else "SOME DIFFER")
