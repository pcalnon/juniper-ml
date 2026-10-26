#!/usr/bin/env python3
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-10-26: Phase 16 review, round 8, Lane 16P-R8B (adversarial on round 7's changes: the guard rule, O13, the canopy removal and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p06_stage_and_gitleaks.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R8B probe p06: stage the branch's 606 changed paths at 33d3605e (from ext_tar/branch_33d.tar, a
`git archive` of the freeze) into gl/stage/, write one deliberate control file into gl/control/ (its marker built by
concatenation, so this probe never holds it whole), and run the pre-commit cache's gitleaks with main's
.gitleaks.toml (a829804b, fetched by `gh api` GET) over each, with --redact. Prints counts and rule ids only."""
import json
import shutil
import subprocess  # nosec B404
import sys
import tarfile
from pathlib import Path

D = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round8/lane16PR8B"
GL = str(Path.home()) + "/.cache/pre-commit/repotw5tescj/golangenv-system/bin/gitleaks"
CONF = D / "gl" / "main_gitleaks.toml"
paths = [ln.split("\t")[1] for ln in (D / "branch_namestatus.txt").read_text(encoding="utf-8").splitlines() if ln.strip()]
stage = D / "gl" / "stage"
control = D / "gl" / "control"
for d in (stage, control):
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
want = set(paths)
got = 0
with tarfile.open(D / "ext_tar" / "branch_33d.tar") as tf:
    for m in tf.getmembers():
        if m.name in want and m.isfile():
            data = tf.extractfile(m).read()
            out = stage / m.name
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(data)
            got += 1
print(f"staged {got} of {len(paths)} paths")
# Control: one assignment the juniper-secret-assignment rule must fire on (a quoted multi-word value, 2026-10-25 form).
name = "PASS" + "PHRASE"
value = "brisk" + " walnut" + " ladder" + " quorum"
(control / "control.env.txt").write_text(f'{name}="{value}"\n', encoding="utf-8")


def scan(src, report):
    r = subprocess.run([GL, "dir", str(src), "--config", str(CONF), "--redact", "--no-banner", "--exit-code", "0",
                        "--report-format", "json", "--report-path", str(report)], capture_output=True, text=True)  # nosec B603
    findings = json.loads(Path(report).read_text(encoding="utf-8") or "[]")
    return r.returncode, findings


for label, src in (("branch", stage), ("control", control)):
    rc, f = scan(src, D / "gl" / f"report_{label}.json")
    rules = {}
    for x in f:
        rules[x.get("RuleID")] = rules.get(x.get("RuleID"), 0) + 1
    print(f"{label}: exit {rc}; findings {len(f)}; by rule {rules}")
    for x in f[:20]:
        print(f"   {x.get('RuleID')} {str(x.get('File')).replace(str(D), '<lane>')}:{x.get('StartLine')}")
sys.exit(0)
