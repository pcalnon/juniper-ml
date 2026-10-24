# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 10 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R10A.q2NCDN/src/pair_runs.py
# Written by Lane 12-R10A (measurement re-creation, on round 9's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round10.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Lane 12-R10A: run each round-9 CodeQL-edited probe verbatim and fixed on identical inputs; compare exit, stdout, stderr, written files.

Usage: python3 -B pair_runs.py <scratch-root>
Copies verbatim_r9/<probe> and rebuild/util/ad-hoc/<probe> into <root>/pairs/<name>/{verbatim,fixed}/bin/, so a probe's
S (= its grandparent directory) is its own pair tree. Lane 12-R9B's two writers read the worktree with `git show` only.
"""

import filecmp
import os
import shutil
import subprocess
import sys
from pathlib import Path

PROBES = {
    "r9_a_census_inflight": [["{ev}/census_run1.json", "{ev}/census_run2.json", "{ev}/census_control.json"]],
    "r9_a_own_counts": [["{root}/at80/notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"], ["{root}/at2c/notes/ledger.md"]],
    # latency_json writes S/latency_drive.json, which latency_epochs then reads: run in that order in each tree.
    "r9_b_latency_json": [[]],
    "r9_b_latency_epochs": [[]],
    "r9_b_phase9": [[]],
}


def main():
    root = Path(sys.argv[1])
    ev = root / "ev"
    pairs = root / "pairs"
    for side in ("verbatim", "fixed"):
        d = pairs / "b_chain" / side / "bin"
        d.mkdir(parents=True, exist_ok=True)
    results = {}
    for name, argsets in PROBES.items():
        fn = f"2026-10-10_phase12_{name}.py"
        for side, src in (("verbatim", root / "verbatim_r9" / fn), ("fixed", root / "rebuild" / "util" / "ad-hoc" / fn)):
            tree = pairs / ("b_chain" if name.startswith("r9_b_latency") else name) / side
            (tree / "bin").mkdir(parents=True, exist_ok=True)
            dst = tree / "bin" / fn
            shutil.copyfile(src, dst)
            outs = []
            for a in argsets:
                argv = [x.format(ev=ev, root=root) for x in a]
                p = subprocess.run([sys.executable, "-B", str(dst), *argv], capture_output=True, cwd=str(tree), env={**os.environ, "TMPDIR": str(root / "tmp")})
                outs.append((p.returncode, p.stdout.replace(str(tree).encode(), b"<TREE>"), p.stderr.replace(str(tree).encode(), b"<TREE>")))
            results[(name, side)] = outs
    for name in PROBES:
        v, f = results[(name, "verbatim")], results[(name, "fixed")]
        same = v == f
        print(f"{name}: runs {len(v)}; exit codes {[o[0] for o in v]} / {[o[0] for o in f]}; stdout+stderr identical: {same}; stdout bytes {[len(o[1]) for o in v]}")
    # written files in each tree, compared by content
    for name in ("r9_b_phase9", "b_chain"):
        a, b = pairs / name / "verbatim", pairs / name / "fixed"
        files = sorted(p.name for p in a.iterdir() if p.is_file())
        print(name, "written files:", files, "identical:", all(filecmp.cmp(a / x, b / x, shallow=False) for x in files) and files == sorted(p.name for p in b.iterdir() if p.is_file()))


if __name__ == "__main__":
    main()
