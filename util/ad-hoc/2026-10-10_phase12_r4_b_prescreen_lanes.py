<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 4 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, /tmp/tmp.ejIeInSlRr/prescreen_lanes.py
# Written by Lane 12-R4B (analysis review, adversarial, on round 3's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round4.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Run the CodeQL prescreen on round 3's lane probes as they sit in the lanes' scratch dirs (read-only), and on the
archived copies at 5996ef22, to check the record's "10 CodeQL alerts the prescreen predicted on them" and "16 files"."""
import os
import subprocess
import sys
<<<<<<< HEAD
<<<<<<< HEAD
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

S = "/tmp/tmp.ejIeInSlRr"
SP = "/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/scratchpad"
WT = str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
=======

S = "/tmp/tmp.ejIeInSlRr"
SP = "/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/scratchpad"
WT = "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

S = "/tmp/tmp.ejIeInSlRr"
SP = "/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/scratchpad"
WT = str(Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke")
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
A = ["cadence_periods", "census_peek", "cmp_archive", "cmp_replay", "extract", "handler_gate", "inflight", "inj_dump", "inj_summary", "prescreen_all", "req_window", "shape"]
B = ["extract_probes", "inj", "periods", "reverse_r2_edits"]
lane_files = [os.path.join(SP, "lane12R3A.LICwzA", "bin", f + ".py") for f in A] + [os.path.join(SP, "tmp.ARbJPNm0rf", "bin", f + ".py") for f in B]
missing = [f for f in lane_files if not os.path.exists(f)]
print("lane files", len(lane_files), "missing", missing)
env = dict(os.environ, TMPDIR=S)
present = [f for f in lane_files if os.path.exists(f)]
r = subprocess.run([sys.executable, "-B", "-I", os.path.join(S, "prescreen.py")] + present, capture_output=True, text=True, env=env, cwd=S)
print("verbatim lane copies:", r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stdout, r.stderr.strip()[-200:])
arch = os.path.join(S, "arch_r3")
os.makedirs(arch, exist_ok=True)
paths = []
for lane, names in (("a", A), ("b", B)):
    for n in names:
        rel = f"util/ad-hoc/2026-10-10_phase12_r3_{lane}_{n}.py"
        out = subprocess.run(["git", "-C", WT, "show", f"5996ef22:{rel}"], capture_output=True)
        p = os.path.join(arch, os.path.basename(rel))
        with open(p, "wb") as fh:
            fh.write(out.stdout)
        paths.append(p)
r = subprocess.run([sys.executable, "-B", "-I", os.path.join(S, "prescreen.py")] + paths, capture_output=True, text=True, env=env, cwd=S)
print("archived copies:", r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stdout, r.stderr.strip()[-200:])
