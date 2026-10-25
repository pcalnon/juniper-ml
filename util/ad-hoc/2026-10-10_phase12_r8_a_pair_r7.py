#!/usr/bin/env python3
<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 8 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R8A.KEhEbh/bin/pair_r7.py
# Written by Lane 12-R8A (measurement re-creation, on round 7's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round8.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Lane 12-R8A: run each CodeQL-edited round-7 probe, verbatim and fixed, on identical inputs in this lane's scratch.

Each version runs in its own directory under <scratch>/pairs/<probe>/<version>/, with cwd and TMPDIR there; any
hard-coded output path into another lane's directory is re-pointed into the run directory by the SAME textual patch
in both versions. Compared: exit code, stdout, stderr (run-directory path normalised to <D>), and every file the run
wrote under its directory. r7_a_pair_runs is not run (it deletes and rewrites a tree in Lane 12-R7A's directory).
"""
import os
import shutil
import subprocess
import sys
<<<<<<< HEAD
<<<<<<< HEAD
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))

S = "/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/scratchpad/lane12R8A.KEhEbh"
VERB, FIXED = S + "/verbatim_r7", S + "/rebuild/util/ad-hoc"
BASE = S + "/pairs"
PY = sys.executable
P = "2026-10-10_phase12_r7_"
R7A = "/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/scratchpad/lane12R7A.5JjGiQ"
<<<<<<< HEAD
<<<<<<< HEAD
OLD_T = str(Path.home()) + "/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke/afdd6855-d0bf-4031-ba5a-00221554bed6/subagents/"
NEW_T = str(Path.home()) + "/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/subagents/"
=======
OLD_T = "/home/pcalnon/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke/afdd6855-d0bf-4031-ba5a-00221554bed6/subagents/"
NEW_T = "/home/pcalnon/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/subagents/"
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
OLD_T = str(Path.home() / ".claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke/afdd6855-d0bf-4031-ba5a-00221554bed6/subagents/")
NEW_T = str(Path.home() / ".claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/subagents/")
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
L7 = S + "/L7.md"
L6 = S + "/L6.md"
R6 = S + "/at_edf/reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md"
REP7 = S + "/at_2df/reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round7.md"


def snapshot(d):
    out = {}
    for dp, _dn, fn in os.walk(d):
        for f in fn:
            p = os.path.join(dp, f)
            with open(p, "rb") as fh:
                out[os.path.relpath(p, d)] = fh.read()
    return out


def prep_extract_a(d, text):
    for sub in ("m", "p", "v081"):
        os.makedirs(os.path.join(d, "canopy", sub), exist_ok=True)
    return text.replace(R7A + "/canopy", d + "/canopy")


def prep_cmp_transcripts(d, text):
    return text.replace(OLD_T, NEW_T)


def prep_mentions(d, text):
    shutil.copy(L6, os.path.join(d, "ledger_r6.md"))
    shutil.copy(R6, os.path.join(d, "readme_r6.md"))
    return text


CASES = {
    "a_headers.py": (None, [[L7, "F-CANOPY-069", "F-CANOPY-070", "F-CANOPY-071"]]),
    "a_lines.py": (None, [[L7, "11627-11652", "12278-12307"]]),
    "a_own_counts.py": (None, [[L7], [L6]]),
    "a_report_lengths.py": (None, [[REP7]]),
    "a_lane_census.py": (None, [[]]),
    "a_cmp_transcripts.py": (prep_cmp_transcripts, [[]]),
    "a_extract.py": (prep_extract_a, [[]]),
    "b_canopy_extract.py": (None, [[]]),
    "b_census_probe.py": (None, [[]]),
    "b_extract.py": (None, [[]]),
    "b_mentions.py": (prep_mentions, [[]]),
}


def main():
    if os.path.exists(BASE):
        shutil.rmtree(BASE)
    allsame = True
    for short, (prep, runs) in CASES.items():
        probe = P + short
        res = {}
        for label, src in (("verbatim", VERB), ("fixed", FIXED)):
            d = os.path.join(BASE, short[:-3], label)
            os.makedirs(d)
            with open(os.path.join(src, probe), encoding="utf-8") as src_fh:
                text = src_fh.read()
            if prep:
                text = prep(d, text)
            with open(os.path.join(d, probe), "w", encoding="utf-8") as fh:
                fh.write(text)
            outs = []
            for args in runs:
                env = dict(os.environ, TMPDIR=d)
                r = subprocess.run([PY, "-B", "-I", os.path.join(d, probe)] + args, cwd=d, capture_output=True, env=env)
                outs.append((r.returncode, r.stdout.replace(d.encode(), b"<D>"), r.stderr.replace(d.encode(), b"<D>")))
            files = snapshot(d)
            files.pop(probe, None)
            res[label] = (outs, files)
        same_out = res["verbatim"][0] == res["fixed"][0]
        same_files = res["verbatim"][1] == res["fixed"][1]
        allsame &= same_out and same_files
        print(f"{probe}: outputs {'IDENTICAL' if same_out else 'DIFFER'}; written files {'IDENTICAL' if same_files else 'DIFFER'} ({len(res['fixed'][1])} files)")
        for i, (rc, so, se) in enumerate(res["fixed"][0]):
            tail = so.decode(errors="replace").strip().splitlines()[-1][:160] if so.strip() else ""
            print(f"   run {i}: rc={rc} stdout={len(so)}B stderr={len(se)}B :: {tail}")
    print("ALL IDENTICAL" if allsame else "SOME DIFFER")


if __name__ == "__main__":
    main()
