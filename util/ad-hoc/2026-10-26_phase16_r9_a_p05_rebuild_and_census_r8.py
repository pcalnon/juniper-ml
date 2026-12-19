#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 9, Lane 16P-R9A (replay and re-derivation of round 8's pass, records, probes, archiver change and fifth helper) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p05_rebuild_and_census_r8.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R9A probe p05: rebuild round 8's 28 archived probes from their lane sources, and census round 8's lanes.

Rebuild: for each archived round-8 probe (from the freeze, unpacked by p03), take its lane source, prepend the header
the freeze's archiver writes for round 8 (its own header(), imported from tools/), then apply, only where the archived
header records it, the CodeQL fixer's fix_file() (alerts from the freeze's prescreen on the staged rebuilt text) and
the G5 rewrite's rewrite(); compare bytes. Also checks that the rewrite's reverse() of the archived text gives the
pre-rewrite rebuild, and that the prescreen on all 28 pre-fix rebuilds predicts exactly the alerts the fixer fixed.

Census: every .py in the two lane directories is classed as archived, a copy (its git blob id is in a round-8
listing), or matched by an exclude glob the archive record lists for round 8; anything else is reported.

Usage: p05_rebuild_and_census_r8.py R8_SCRATCH FROZEN_PROBES TOOLS STAGE
Writes only under STAGE (a scratch directory of this lane).
"""
import fnmatch
import hashlib
import importlib.util
import subprocess
import sys
from pathlib import Path

LABELS = {
    "a": "Lane 16P-R8A (replay and re-derivation of round 7's pass, records, probes and gate helpers)",
    "b": "Lane 16P-R8B (adversarial on round 7's changes: the guard rule, O13, the canopy removal and the landing)",
}
LANE_DIRS = {"a": "lane16PR8A", "b": "lane16PR8B"}
# The record's round-8 excludes (reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md at 76d5f2c7).
EXCLUDES = {
    "a": ["replay/*", "after/*", "before/*", "ext_f694/*", "ext_33d/*", "frozen_probes/*", "frozen_r7/*",
          "rebuild_stage/*", "triage/*", "pass_r7.py", "p04_turing_named_msgs.py"],
    "b": ["control_gctest/*", "ext33/*", "ext9c/*", "ext_tar/*", "replay/*", "gl/*", "codeql_prescreen.py",
          "e2e_finding_triage.py", "list_runs.py", "push_tool.py", "safe_merge.py", "soak_run_probe.py",
          "wait_for_checks.py"],
}
DATE = "2026-10-26"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def blob_id(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def main(r8, frozen, tools, stage):
    r8, frozen, tools, stage = Path(r8), Path(frozen), Path(tools), Path(stage)
    stage.mkdir(parents=True, exist_ok=True)
    arch = load("p16_archiver", tools / "2026-10-24_archive_phase16_lane_probes.py")
    fixer = load("p16_fixer", tools / "2026-10-24_phase16_probes_codeql_fixes.py")
    g5 = load("p16_g5", tools / "2026-10-24_phase16_home_path_literal_rewrite.py")
    known = arch.load_blobs(sorted((r8 / "blobs").glob("*.txt")))
    print(f"listings {len(list((r8 / 'blobs').glob('*.txt')))}, blob ids {len(known)}")

    archived = {p.name: p for p in frozen.iterdir() if p.name.startswith(f"{DATE}_phase16_r8_")}
    # Forward map every lane file to its would-be target name.
    census = {"archived": [], "copy": [], "excluded_copy": [], "excluded_own": [], "none": []}
    sources = {}
    for lane, d in LANE_DIRS.items():
        root = r8 / d
        for f in sorted(root.rglob("*.py")):
            if "__pycache__" in f.parts:
                continue
            rel = f.relative_to(root).as_posix()
            data = f.read_bytes()
            excl = any(fnmatch.fnmatch(rel, g) for g in EXCLUDES[lane])
            is_copy = blob_id(data) in known
            target = f"{DATE}_phase16_r8_{lane}_{rel.replace('/', '_')}"
            if excl:
                census["excluded_copy" if is_copy else "excluded_own"].append((lane, rel))
            elif is_copy:
                census["copy"].append((lane, rel))
            elif target in archived:
                census["archived"].append((lane, rel))
                sources[target] = (lane, rel, data)
            else:
                census["none"].append((lane, rel))
    total = sum(len(v) for v in census.values())
    print(f"lane .py files {total}: archived {len(census['archived'])}, copies not excluded {len(census['copy'])}, "
          f"excluded {len(census['excluded_copy']) + len(census['excluded_own'])} "
          f"(by content: {len(census['excluded_copy'])} copies, {len(census['excluded_own'])} not), none {len(census['none'])}")
    for lane, rel in census["excluded_own"]:
        print(f"  excluded, not a recognised copy: {lane}: {rel}")
    for lane, rel in census["none"]:
        print(f"  NONE OF THESE: {lane}: {rel}")
    missing = sorted(set(archived) - set(sources))
    print(f"archived files with no lane source: {missing}")

    # Rebuild.
    pre_fix_paths = []
    results = []
    for target in sorted(archived):
        if target not in sources:
            continue
        lane, rel, data = sources[target]
        text = data.decode("utf-8")
        shebang = ""
        body = text
        if body.startswith("#!"):
            first, _, body = body.partition("\n")
            shebang = first + "\n"
        rebuilt = shebang + arch.header(DATE, 8, lane, LABELS[lane], rel) + body
        frozen_text = archived[target].read_text(encoding="utf-8")
        steps = []
        g5_marked = "Rewritten 2026-10-24 for gate G5" in "\n".join(frozen_text.split("\n")[:3])
        fixed_marked = any(ln.startswith("# CodeQL fixes by") for ln in frozen_text.split("\n")[:8])
        if g5_marked:
            rev_ok = g5.reverse(frozen_text) == rebuilt
            rebuilt_g5, changes = g5.rewrite(rebuilt)
            steps.append(f"G5 rewrite ({len(changes)} change(s)); reverse(archived)==rebuild: {rev_ok}")
            after = rebuilt_g5
        else:
            after = rebuilt
        staged = stage / target
        staged.write_text(after, encoding="utf-8")
        pre_fix_paths.append(staged)
        if fixed_marked:
            alerts = fixer.prescreen([staged])
            after = fixer.fix_file(staged, alerts)
            steps.append(f"fixer on {len(alerts)} alert(s): {[(a[2], a[3]) for a in alerts]}")
        same = after.encode("utf-8") == archived[target].read_bytes()
        results.append((target, same, steps))
    nsame = sum(1 for _t, s, _st in results if s)
    print(f"rebuilt {len(results)}: identical {nsame}")
    for target, same, steps in results:
        if steps or not same:
            print(f"  {'OK  ' if same else 'DIFF'} {target}: {'; '.join(steps) if steps else 'header only'}")
    # The prescreen on all 28 pre-fix rebuilds (G5 already applied where the archive applied it).
    r = subprocess.run([sys.executable, "-B", str(tools / "2026-10-05_codeql_python_prescreen.py"), *map(str, pre_fix_paths)],
                       capture_output=True, text=True, check=False)
    print("prescreen on the 28 pre-fix rebuilds:")
    for ln in r.stdout.strip().splitlines():
        print("   ", ln.replace(str(stage) + "/", ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:5]))
