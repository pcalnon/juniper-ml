# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 5 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R5A.a1GyI5/bin/pair_run.py
# Written by Lane 12-R5A (measurement re-creation, on round 4's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round5.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Run each CodeQL-edited round-4 probe and its verbatim copy on the same inputs; compare stdout, stderr and exit.

replay3 writes under its lane's scratch directory, so both of its versions are run against a COPY of the four
files it reads (S is rewritten identically in both), never against the lane's own directory.
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

S = Path(__file__).resolve().parent.parent
V = S / "verbatim_r4"
F = S / "rebuild" / "util" / "ad-hoc"
EV = S / "ev"
env = dict(os.environ, TMPDIR=str(S))

# A copy of what replay3 reads from Lane 12-R4B's scratch: pass3.py, ledger_r2.md, readme_r2.md, ledger_r3.md, readme_r3.md.
R4B = Path("/tmp/tmp.ejIeInSlRr")
cases = {
    "2026-10-10_phase12_r4_a_peek_json.py": [
        [str(EV / "fmc.json")],
        [str(EV / "sb_merge.json"), "renderer", "wire"],
        [str(EV / "inj1.json"), "legs.1.base"],
    ],
    "2026-10-10_phase12_r4_a_report_chars.py": [[str(S / "r4reports.md")], [str(S / "r3reports.md")], [str(S / "r2reports.md")]],
    "2026-10-10_phase12_r4_a_show.py": [[str(S / "at7942" / "ledger.md"), "11639-11656", "12000-12010", "--", str(S / "procedure.md"), "102-120"]],
}


def run(script, args, cwd=None):
    r = subprocess.run([sys.executable, "-B", "-I", str(script)] + args, capture_output=True, text=True, env=env, cwd=cwd)
    return r.returncode, r.stdout, r.stderr


ok = bad = 0
for name, arglists in cases.items():
    for args in arglists:
        a = run(V / name, args)
        b = run(F / name, args)
        same = a == b
        ok += same
        bad += not same
        print(f"{'SAME' if same else 'DIFF'} {name} {args[1:] if len(args) > 1 else ''} exit={a[0]} stdout={len(a[1])}B stderr={len(a[2])}B")

# replay3: copy its inputs, and point S at the copy in BOTH versions.
for tag, src in (("verbatim", V), ("fixed", F)):
    work = S / f"replay3_{tag}"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir()
    for f in ("pass3.py", "ledger_r2.md", "readme_r2.md", "ledger_r3.md", "readme_r3.md"):
        shutil.copy(R4B / f, work / f)
    text = (src / "2026-10-10_phase12_r4_b_replay3.py").read_text(encoding="utf-8")
    assert text.count('S = "/tmp/tmp.ejIeInSlRr"') == 1
    (work / "probe.py").write_text(text.replace('S = "/tmp/tmp.ejIeInSlRr"', f'S = "{work}"'), encoding="utf-8")
outs = {}
for tag in ("verbatim", "fixed"):
    work = S / f"replay3_{tag}"
    rc, out, err = run(work / "probe.py", [])
    outs[tag] = (rc, out.replace(str(work), "<W>"), err.replace(str(work), "<W>"))
    print(f"replay3 {tag}: exit={rc}\n{out.strip()}")
same = outs["verbatim"] == outs["fixed"]
ok += same
bad += not same
print(f"{'SAME' if same else 'DIFF'} 2026-10-10_phase12_r4_b_replay3.py (S rewritten to a copy in both)")
print(f"pairs identical={ok} differ={bad}")
