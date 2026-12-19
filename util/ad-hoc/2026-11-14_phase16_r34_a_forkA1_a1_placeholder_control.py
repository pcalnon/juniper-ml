#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkA1/a1_placeholder_control.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork A1 of Lane 16P-R34A: is the build tool's "no ``@@NAME@@`` left behind" check sound? A deliberate control.

usage: a1_placeholder_control.py   (from forkA1/; needs build_final/)

1. Scans the kept filled sources, the kept spec, the kept template, the frozen pass and 1e5ac104's four files for any
   ``@@NAME@@`` left (a regex, not the tool's own function).
2. Imports ``placeholders()`` from a copy of r34_pre_build_pass.py and feeds it synthetic texts: a placeholder after
   no block head, after one ``@@ `` head, after two.
3. Control builds: copies build_final/ to ph_ctl_<n>/, plants the unfilled ``@@ZZLEFT@@`` in a ``>>>`` phrase of the
   h1025 source's block n (n = 1 and 2), and runs the build there: does it stop with "unfilled placeholders"?
"""
import importlib.util
import re
import shutil
import subprocess  # nosec B404 - fixed argv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LANE = HERE.parent
WT = LANE.parent.parent.parent
ORCH = WT / "tmp/phase16-round34/orch"
PH = re.compile(r"@@[A-Z][A-Z0-9_]*@@")
D = "prompts/thread-handoff_automated-prompts"
FOUR = [
    "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    f"{D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    f"{D}/HANDOFF_2026-10-03_canopy-consolidated.md",
]

print("1. placeholders left, by regex")
targets = [ORCH / n for n in ("r34_pre_src_h1025_filled.txt", "r34_pre_src_ledger_filled.txt", "r34_pre_src_rest_filled.txt", "r34_pre_record_src_filled.txt", "r34_pre_doc_src_filled.txt", "r34_pre_spec_src.txt", "r34_pre_spec.txt", "r34_pre_record_wrapped.txt", "r34_pre_doc_wrapped.txt", "pass_r34_pre_template.py.txt")]
targets += [LANE / "ref_1e5a/util/ad-hoc/2026-11-13_phase16_ledger_round34_prelaunch_corrections.py"] + [LANE / "ref_1e5a" / p for p in FOUR]
for t in targets:
    found = sorted(set(PH.findall(t.read_text(encoding="utf-8"))))
    print(f"   {len(found)} in {t.name}{': ' + ', '.join(found) if found else ''}")
print("   placeholders in the unfilled sources:")
for n in ("r34_pre_src_h1025.txt", "r34_pre_src_ledger.txt", "r34_pre_src_rest.txt", "r34_pre_record_part1.txt", "r34_pre_record_part2.txt", "r34_pre_doc_src.txt"):
    found = sorted(set(PH.findall((ORCH / n).read_text(encoding="utf-8"))))
    print(f"   {n}: {', '.join(found) if found else '(none)'}")

print("2. the tool's placeholders() on synthetic texts")
spec = importlib.util.spec_from_file_location("bp", HERE / "build_final/tmp/phase16-round34/o/r34_pre_build_pass.py")
bp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bp)
for label, text in (
    ("no head before it", "text @@ZZLEFT@@ more"),
    ("one '@@ ' head before it", "@@ GROW H_1025 1 2 0 0 118 | c\n<<< a\n>>> b @@ZZLEFT@@ c\n"),
    ("two '@@ ' heads before it", "@@ GROW H_1025 1 2 0 0 118 | c\n<<< a\n>>> b\n@@ GROW H_1025 5 6 0 0 118 | c\n<<< a\n>>> b @@ZZLEFT@@ c\n"),
):
    print(f"   {label}: placeholders() -> {bp.placeholders(text)}")

print("3. control builds with an unfilled @@ZZLEFT@@ planted in the h1025 source")
src_rel = "tmp/phase16-round34/orch/r34_pre_src_h1025.txt"
for n in (1, 2):
    root = HERE / f"ph_ctl_{n}"
    if root.exists():
        shutil.rmtree(root)
    shutil.copytree(HERE / "build_final", root)
    # restore the four files to 4963cb52's (build_final's were not changed by the build, but be sure)
    for rel in FOUR:
        shutil.copyfile(LANE / "ref_4963" / rel, root / rel)
    lines = (root / src_rel).read_text(encoding="utf-8").split("\n")
    heads = [k for k, ln in enumerate(lines) if ln.startswith("@@ ")]
    start = heads[n - 1]
    k = next(i for i in range(start, len(lines)) if lines[i].startswith(">>> "))
    lines[k] = lines[k] + " @@ZZLEFT@@"
    (root / src_rel).write_text("\n".join(lines), encoding="utf-8")
    r = subprocess.run([sys.executable, "-B", "tmp/phase16-round34/o/r34_pre_build_pass.py", "tmp/phase16-round34/orch/r34_pre_values_final.json", "2,197", "1,781"], cwd=root, capture_output=True, text=True, check=False)  # nosec B603
    tail = (r.stderr.strip().splitlines() or [""])[-1][:200]
    passfile = root / "util/ad-hoc/2026-11-13_phase16_ledger_round34_prelaunch_corrections.py"
    in_pass = passfile.is_file() and "@@ZZLEFT@@" in passfile.read_text(encoding="utf-8")
    print(f"   planted in block {n} (source line {k + 1}): build exit {r.returncode}; last stderr line: {tail!r}; the built pass holds @@ZZLEFT@@: {in_pass}")
