#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkA1/a1_trial_diff.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork A1 of Lane 16P-R34A: what a trial values file changes in the pass.

usage: a1_trial_diff.py <trial build root> <final build root>

Diffs the pass each build wrote (and each build's spec and wrapped record), and prints, per differing hunk, the two
sides cut to 260 characters, with counts. Also applies the trial pass to a copy of 4963cb52's four files (in a
directory under the trial root) and reports which of the four results differ from 1e5ac104's.
"""
import difflib
import shutil
import subprocess  # nosec B404 - runs the scratch pass with fixed argv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LANE = HERE.parent
PASS = "util/ad-hoc/2026-11-13_phase16_ledger_round34_prelaunch_corrections.py"
ORCH = "tmp/phase16-round34/orch"
D = "prompts/thread-handoff_automated-prompts"
FOUR = [
    "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    f"{D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    f"{D}/HANDOFF_2026-10-03_canopy-consolidated.md",
]


def hunks(a: str, b: str, label: str) -> None:
    al, bl = a.split("\n"), b.split("\n")
    sm = difflib.SequenceMatcher(None, al, bl, autojunk=False)
    n = dl = il = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        n += 1
        dl += i2 - i1
        il += j2 - j1
        print(f"  [{label}] hunk {n}: trial lines {i1 + 1}-{i2} ({i2 - i1}) -> final lines {j1 + 1}-{j2} ({j2 - j1})")
        for ln in al[i1:i2][:8]:
            print("    - " + ln[:260])
        if i2 - i1 > 8:
            print(f"    - … ({i2 - i1 - 8} more)")
        for ln in bl[j1:j2][:8]:
            print("    + " + ln[:260])
        if j2 - j1 > 8:
            print(f"    + … ({j2 - j1 - 8} more)")
    print(f"  [{label}] {n} hunks; trial-only lines {dl}, final-only lines {il}; lines trial {len(al)}, final {len(bl)}")


def main() -> None:
    trial, final = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    for rel, label in ((PASS, "pass"), (f"{ORCH}/r34_pre_spec.txt", "spec"), (f"{ORCH}/r34_pre_record_wrapped.txt", "record")):
        a = (trial / rel).read_text(encoding="utf-8")
        b = (final / rel).read_text(encoding="utf-8")
        print(f"{label}: {'EQUAL' if a == b else 'DIFFER'}")
        if a != b and label != "pass":
            hunks(a, b, label)
        if a != b and label == "pass":
            hunks(a, b, label)
    # apply the trial pass to a fresh copy of 4963cb52's four files
    app = trial / "_applied"
    if app.exists():
        shutil.rmtree(app)
    for rel in FOUR:
        (app / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(LANE / "ref_4963" / rel, app / rel)
    (app / PASS).parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(trial / PASS, app / PASS)
    r = subprocess.run([sys.executable, "-B", PASS], cwd=app, capture_output=True, text=True, check=False)  # nosec B603
    print("apply:", r.returncode, r.stdout.strip(), r.stderr.strip()[:200])
    for rel in FOUR:
        a = (app / rel).read_bytes()
        b = (LANE / "ref_1e5a" / rel).read_bytes()
        print(f"  {'EQUAL ' if a == b else 'DIFFER'} {rel.rsplit('/', 1)[1]}: trial {len(a)} bytes, 1e5ac104 {len(b)} bytes")
        if a != b:
            hunks(a.decode("utf-8"), b.decode("utf-8"), rel.rsplit("/", 1)[1][:28])


if __name__ == "__main__":
    main()
