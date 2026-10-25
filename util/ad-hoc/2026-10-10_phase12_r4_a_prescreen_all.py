<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 4 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R4A.B86lgL/bin/prescreen_all.py
# Written by Lane 12-R4A (measurement re-creation, on round 3's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round4.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Extract every listed .py at 5996ef22 into the scratch tree and run the repo's prescreen on those copies.

usage (cwd = worktree): python3 -B prescreen_all.py <list-file>
"""
import os
import subprocess
import sys
from pathlib import Path

S = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/scratchpad/lane12R4A.B86lgL")
<<<<<<< HEAD
<<<<<<< HEAD
W = str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
=======
W = "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
W = str(Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke")
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
OUT = S / "at5996"
env = dict(os.environ, TMPDIR=str(S), PYTHONDONTWRITEBYTECODE="1")
paths = [p.strip() for p in Path(sys.argv[1]).read_text().splitlines() if p.strip()]
copies = []
for p in paths:
    blob = subprocess.run(["git", "show", f"5996ef22:{p}"], cwd=W, capture_output=True, check=True).stdout
    t = OUT / p
    t.parent.mkdir(parents=True, exist_ok=True)
    t.write_bytes(blob)
    copies.append(str(t))
pre = S / "prescreen_tool" / "2026-10-05_codeql_python_prescreen.py"
pre.parent.mkdir(parents=True, exist_ok=True)
pre.write_bytes(subprocess.run(["git", "show", "5996ef22:util/ad-hoc/2026-10-05_codeql_python_prescreen.py"], cwd=W, capture_output=True, check=True).stdout)
print("prescreen in the list:", "util/ad-hoc/2026-10-05_codeql_python_prescreen.py" in paths)
r = subprocess.run([sys.executable, "-B", str(pre), *copies], capture_output=True, text=True, env=env)
print(f"files: {len(copies)}; prescreen exit {r.returncode}")
print(r.stdout.strip()[-3000:])
if r.stderr.strip():
    print("STDERR:", r.stderr.strip()[-1000:])
