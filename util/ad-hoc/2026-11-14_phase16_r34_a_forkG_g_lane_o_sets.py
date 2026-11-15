#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkG/g_lane_o_sets.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34A, fork G: compare the SETS of round 33's lane-`o` files: the scratch o/ directory, the archive at
4963cb52, the tools-run count's names, the fork's fork_rd/ probes, and the archive section's four classes of scripts
not invoked by name (eleven through another, the fork's sixteen, r33_banners.py, twenty never run), with a static
caller check: which archived lane-`o` script (or the gate script) names which other.

usage: g_lane_o_sets.py <ref_4963 root> <tmp/phase16-round33 dir>
Reads only; prints the comparisons.
"""
import re
import sys
from pathlib import Path

REF, R33 = Path(sys.argv[1]), Path(sys.argv[2])
ADHOC = REF / "util" / "ad-hoc"
PFX = "2026-11-09_phase16_r33_o_"

o_py = sorted(p.name for p in (R33 / "o").glob("*.py"))
o_bash = sorted(p.name for p in (R33 / "o").glob("*.bash"))
arch_py = sorted(p.name[len(PFX):] for p in ADHOC.glob(PFX + "*.py"))
arch_bash = sorted(p.name[len(PFX):] for p in ADHOC.glob(PFX + "*.bash"))
print(f"o/: {len(o_py)} .py, {o_bash}; archived lane o: {len(arch_py)} .py, {arch_bash}")
print("  o/ .py == archived .py names:", o_py == arch_py, "| only in o/:", sorted(set(o_py) - set(arch_py)), "| only archived:", sorted(set(arch_py) - set(o_py)))

# tools-run count
ran, never = [], []
for ln in (R33 / "orch" / "r33_r33_tools_run.txt").read_text(encoding="utf-8").splitlines():
    parts = ln.split()
    if parts and parts[0] == "RAN":
        ran.append(parts[1])
    elif parts and parts[0] == "NEVER":
        never.append(parts[1])
names = sorted(ran + never)
print(f"tools-run count: {len(ran)} RAN, {len(never)} NEVER, {len(names)} names; == o/ .py + .bash: {names == sorted(o_py + o_bash)}")

# the fork's probes
rd_src = sorted(p.name for p in (R33 / "orch" / "fork_rd").glob("*.py"))
rd_o = sorted(n for n in o_py if n.startswith("r33_rd_"))
print(f"fork_rd/: {len(rd_src)} .py; o/ r33_rd_*: {len(rd_o)}")
missing = sorted(n for n in rd_src if "r33_" + n not in rd_o)
print("  fork probes with no r33_rd_ copy in o/:", missing)
neq = [n for n in rd_o if (R33 / "o" / n).read_bytes() != (R33 / "orch" / "fork_rd" / n[len("r33_"):]).read_bytes()]
print(f"  o/r33_rd_X.py byte-equal to fork_rd/rd_X.py: {len(rd_o) - len(neq)} of {len(rd_o)}; differing: {neq}")

# the archive section's classes (probe_archive_runs.md :1701-1717 at 4963cb52)
ELEVEN = ["r33_main_overlap.py", "r33_count_2360_vs_main.py", "r33_open_pr_paths.py", "r33_2360_shared.py", "r33_para_sweep.py", "r33_build_pass.py", "r33_wrap_q.py", "r33_width_gate.py", "r33_spec_build.py", "r33_rewrap_item.py", "r33_fill_facts.py"]
TWENTY = ["r33_agent_launches.py", "r33_approval_records.py", "r33_archive_py_by_hand.py", "r33_ask_options.py", "r33_block_words.py", "r33_brief_widths.py", "r33_ctx.py", "r33_grep_paths.py", "r33_o13_told.py", "r33_pass_checks.py", "r33_phrase_records.py", "r33_record_times.py", "r33_replace_lines.py", "r33_session_activity.py", "r33_session_cmds.py", "r33_show_lines.py", "r33_since_launch2_edits.py", "r33_transcript_grep.py", "r33_window_heads.py", "r33_writer_version.py"]
classes = set(ELEVEN) | set(rd_o) | {"r33_banners.py"} | set(TWENTY)
print(f"classes: eleven {len(ELEVEN)}, sixteen {len(rd_o)}, banners 1, twenty {len(TWENTY)}; union {len(classes)}; == NEVER set: {classes == set(never)}; RAN + union = {len(ran) + len(classes)}")
print("  in NEVER but in no class:", sorted(set(never) - classes), "| in a class but RAN:", sorted(classes & set(ran)))

# static callers: who names whom (word-boundary match of the scratch name r33_X.py, in the archived files)
texts = {n: (ADHOC / (PFX + n)).read_text(encoding="utf-8") for n in arch_py}
texts.update({n: (ADHOC / (PFX + n)).read_text(encoding="utf-8") for n in arch_bash})


def callers(name):
    pat = re.compile(r"(?<![A-Za-z0-9_])" + re.escape(name) + r"(?![A-Za-z0-9_])")
    stem = re.compile(r"(?<![A-Za-z0-9_])" + re.escape(name[:-3]) + r"(?![A-Za-z0-9_.])") if name.endswith(".py") else None
    out = []
    for other, text in texts.items():
        if other == name:
            continue
        # code lines only: drop the module docstring and comment lines for the "code" count
        hits = len(pat.findall(text))
        if stem is not None:
            hits += len(stem.findall(text))
        if hits:
            out.append(other)
    return sorted(out)


for label, group in (("eleven (through another)", ELEVEN), ("banners", ["r33_banners.py"]), ("twenty (never ran)", TWENTY)):
    print(f"== {label}: scripts naming each (in the archived lane-o files and the gate script)")
    for n in group:
        cs = callers(n)
        tag = ""
        if label.startswith("twenty"):
            run_callers = [c for c in cs if c in ran]
            tag = f"   <-- named by a script that RAN: {run_callers}" if run_callers else ""
        print(f"   {n}: {cs}{tag}")
