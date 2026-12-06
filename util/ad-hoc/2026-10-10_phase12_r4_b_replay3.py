# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 4 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, /tmp/tmp.ejIeInSlRr/replay3.py
# Written by Lane 12-R4B (analysis review, adversarial, on round 3's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round4.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Replay round 3's pass on 3a929ce9's two files inside scratch and compare with 5996ef22's; count substitutions per file."""
import ast
import filecmp
import os
import shutil
import subprocess
import sys

S = "/tmp/tmp.ejIeInSlRr"
R = os.path.join(S, "replay")
L = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
M = "reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md"
shutil.rmtree(R, ignore_errors=True)
os.makedirs(os.path.join(R, os.path.dirname(L)))
os.makedirs(os.path.join(R, os.path.dirname(M)))
shutil.copy(os.path.join(S, "ledger_r2.md"), os.path.join(R, L))
shutil.copy(os.path.join(S, "readme_r2.md"), os.path.join(R, M))
env = dict(os.environ, TMPDIR=S)
for extra in (["--check"], []):
    r = subprocess.run([sys.executable, "-B", "-I", os.path.join(S, "pass3.py")] + extra, cwd=R, capture_output=True, text=True, env=env)
    print(r.returncode, r.stdout.strip(), r.stderr.strip()[-300:])
print("ledger identical:", filecmp.cmp(os.path.join(R, L), os.path.join(S, "ledger_r3.md"), shallow=False))
print("readme identical:", filecmp.cmp(os.path.join(R, M), os.path.join(S, "readme_r3.md"), shallow=False))
# count SUBS by target
with open(os.path.join(S, "pass3.py"), encoding="utf-8") as fh:
    tree = ast.parse(fh.read())
for node in tree.body:
    if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "SUBS":
        tgt = [elt.elts[0].id for elt in node.value.elts]
        print("SUBS total", len(tgt), {k: tgt.count(k) for k in set(tgt)})
