#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3A (replay and re-derivation of round 2's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'pairs/run_pairs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run fixed probes (the freeze's text) against their originals rebuilt by inverting the fixer, on the same inputs.

For each case: two run directories, `fixed/` and `orig/`, each holding its probe (and any input the probe reads
beside itself). Both run with the same arguments; exit code, stdout, stderr and any written file are compared, with
the run directory's own path normalised.

Usage: run_pairs.py <pairs_dir> <freeze_adhoc> <rebuilt_dir> <inputs_dir> <freeze_reports> <canopy_dir> <ledger_copy>
"""
import shutil
import subprocess
import sys
from pathlib import Path

pairs, adhoc, rebuilt, inputs, reports, canopy, ledger = (Path(x) for x in sys.argv[1:8])
P = "2026-10-24_phase16_"
CASES = [
    # (name, probe file, args (may use {RUN}), files to place beside the probe as (src, name), outputs to compare)
    ("landing_check (r2, unused-local)", P + "r2_a_landing_check.py", [str(inputs)], [], []),
    ("p10_restored_unchanged (r2, unused-local)", P + "r2_b_p10_restored_unchanged.py", [],
     [(inputs / "tree_1c38266a.txt", "lstree_1c38.txt"), (inputs / "tree_486e05ba.txt", "lstree_486.txt"), (inputs / "restored_candidates.txt", "restored_candidates.txt")], []),
    ("pair_unfix (r2, read + write)", P + "r2_a_pair_unfix.py", [str(adhoc / (P + "r1_c_check4_refs.py")), "{RUN}/out.py"], [], ["out.py"]),
    ("range_compare (r2, two reads)", P + "r2_a_range_compare.py", [str(canopy / "25c5c887/dashboard_manager.py"), str(canopy / "afed03f0/dashboard_manager.py"), "2645:2647", "4943-4952:4945-4954", "6855:6864", "588:588"], [], []),
    ("hand_tally (r2, iterated open)", P + "r2_a_hand_tally.py", [str(reports / "phase16-port/relocation_25c5c887_to_afed03f0.jsonl")], [], []),
    ("fi_injections (r2, json.load)", P + "r2_a_fi_injections.py", [str(reports / "pacer-merged-live/2026-10-10_failure_injection.json")], [], []),
    ("check2_markdown (r1, read + global rename)", P + "r1_c_check2_markdown.py", [str(ledger), "13368-14506"], [], []),
]
allsame = True
for name, probe, args, beside, outputs in CASES:
    res = {}
    for kind, src in (("fixed", adhoc / probe), ("orig", rebuilt / probe)):
        run = pairs / probe.replace(".py", "") / kind
        if run.exists():
            shutil.rmtree(run)
        run.mkdir(parents=True)
        shutil.copy2(src, run / probe)
        for s, n in beside:
            shutil.copy2(s, run / n)
        a = [x.replace("{RUN}", str(run)) for x in args]
        r = subprocess.run([sys.executable, "-I", "-B", str(run / probe), *a], capture_output=True, text=True, cwd=str(run), check=False)
        outs = {o: (run / o).read_bytes() if (run / o).exists() else None for o in outputs}
        norm = lambda s: s.replace(str(run), "<RUN>")  # noqa: E731
        res[kind] = (r.returncode, norm(r.stdout), norm(r.stderr), outs)
    same = res["fixed"] == res["orig"]
    allsame &= same
    rc, out, err, outs = res["fixed"]
    print(f"{'SAME' if same else 'DIFFERENT'}  {name}: exit {rc}, stdout {len(out)} chars / {len(out.splitlines())} lines, stderr {len(err)} chars, outputs {[(k, len(v) if v else None) for k, v in outs.items()]}")
    if not same:
        print("   fixed:", res["fixed"][:3])
        print("   orig :", res["orig"][:3])
print("ALL SAME" if allsame else "SOME DIFFER")
