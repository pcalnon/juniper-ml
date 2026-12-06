# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_repoint_paths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 36 (orchestrator, session 5c37c94e): repoint the scratch paths that the copy tool (``r36_copy_tools.py``) moved
from round 35's to round 36's in the docstrings and comments of tools this round neither rewrote nor moved, where the
moved path names a file round 36 has not made (Lane 16P-R36A's MINOR 5; Lane 16P-R36B's NIT 9, "Record this at round
36's archive"). Each such path is a round-35 tool's own text naming a round-35 (or older) file, so it is repointed to
an earlier round's path that exists (``phase16-round36`` and ``r36_`` within the path replaced by round N's), one
round for the whole tool: the newest N from 35 down to 20 at which every such path of that tool exists, so that one
docstring never mixes rounds; only where no round holds them all is each path given its own newest existing round
(and marked so). One path named in ``EXTRA`` is repointed although it exists:
``o/r36_fb_cite_check.py``'s usage line names ``tmp/phase16-round36/orch/fork_briefs/fb_cite_check.py``, which round
36's pre-launch fork has since written as a different script, so the line names the wrong file. Skipped: the tools
this round rewrote or moved (``SKIP``), whose paths were made true by their rewrite, and the gate script's
``tmp/phase16-round36/replay``, which it makes when it runs. A path with no existing earlier form is left and listed
as UNRESOLVED. With ``--apply``, each edited tool's pre-edit copy is kept as
``tmp/phase16-round36/orch/pre_repoint/<tool>.txt`` (refused if one exists) and every edit is checked to change only
the named path on the named line. A dry run otherwise.
Correction, after its run (round 36's check fork's MAJOR 1 and MINOR 1): it moves paths in docstrings, comments
and code alike (10 of its 26 on 9 code lines), and its newest-round rule sent two tools that never run to a later
round than their own; their paths, and six live ones naming a round-36 file of the same name, were then repointed
by hand to each tool's home round: ``r36_pass_checks.py``'s to round 28, ``r36_since_launch2_edits.py``'s to round
31 and ``r36_rl_build_head.py``'s line 2 to round 34.
Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/o/r36_repoint_paths.py [--apply]
"""

import re
import shutil
import sys
from pathlib import Path

O = Path("tmp/phase16-round36/o")
KEEP = Path("tmp/phase16-round36/orch/pre_repoint")
PATH_RE = re.compile(r"tmp/phase16-round36/[A-Za-z0-9_./{},*<>@-]+")
SKIP = {
    "r36_build_pass.py", "r36_spec_build.py", "r36_test_builder.py", "r36_rebuild_and_gate.bash", "r36_fill_facts.py",
    "r36_fill_json.py", "r36_gtmp_branch_count.py", "r36_move_tools.py", "r36_banners.py", "r36_sweep_classes.py",
    "r36_sweep_classes_eq.py", "r36_archive_lanes.py", "r36_archive_reports.py", "r36_archive_report_check.py",
    "r36_by_blob.py", "r36_none_diffs.py", "r36_archive_o.py", "r36_copy_fork_scripts.py", "r36_dead_paths.py",
    "r36_was_now.py", "r36_repoint_paths.py",
}
EXTRA = {("r36_fb_cite_check.py", "tmp/phase16-round36/orch/fork_briefs/fb_cite_check.py")}


def at_round(p, n):
    return p.replace("phase16-round36", f"phase16-round{n}").replace("r36_", f"r{n}_")


def exists(p):
    return Path(p.rstrip("/")).exists()


def earlier(p):
    for n in range(35, 19, -1):
        if exists(at_round(p, n)):
            return at_round(p, n)
    return None


def main():
    apply = "--apply" in sys.argv[1:]
    plan, unresolved = [], []
    tools = sorted(list(O.glob("*.py")) + list(O.glob("*.bash")))
    for tool in tools:
        if tool.name in SKIP:
            continue
        found = []
        for n, line in enumerate(tool.read_text(encoding="utf-8").splitlines(), 1):
            for m in PATH_RE.finditer(line):
                p = m.group(0).rstrip(".,;:)`'\"")
                if any(c in p for c in "{}*<>@"):
                    continue
                wrong = (tool.name, p) in EXTRA
                if exists(p) and not wrong:
                    continue
                found.append((n, p, "EXTRA" if wrong else "DEAD"))
        if not found:
            continue
        common = next((r for r in range(35, 19, -1) if all(exists(at_round(p, r)) for _n, p, _w in found)), None)
        for n, p, why in found:
            new = at_round(p, common) if common is not None else earlier(p)
            if new is None:
                unresolved.append((tool.name, n, p))
            else:
                plan.append((tool, n, p, new, why if common is not None else why + "*"))
    for tool, n, p, new, why in plan:
        print(f"REPOINT {why:5} {tool.name}:{n}  {p} -> {new}")
    for name, n, p in unresolved:
        print(f"UNRESOLVED  {name}:{n}  {p}")
    print(f"TOTAL repoint={len(plan)} unresolved={len(unresolved)} in {len(set(t.name for t, *_ in plan))} tools")
    if not apply:
        return 0
    KEEP.mkdir(parents=True, exist_ok=True)
    by_tool = {}
    for tool, n, p, new, _why in plan:
        by_tool.setdefault(tool, []).append((n, p, new))
    for tool, edits in by_tool.items():
        keep = KEEP / f"{tool.name}.txt"
        if keep.exists():
            sys.exit(f"refused: {keep} exists")
        shutil.copy2(tool, keep)
        lines = tool.read_text(encoding="utf-8").split("\n")
        for n, p, new in edits:
            before = lines[n - 1]
            after = before.replace(p, new)
            if after == before or after.replace(new, p) != before:
                sys.exit(f"refused: {tool.name}:{n} would not change only {p}")
            lines[n - 1] = after
        tool.write_text("\n".join(lines), encoding="utf-8")
        old, cur = keep.read_text(encoding="utf-8").split("\n"), tool.read_text(encoding="utf-8").split("\n")
        changed = [i + 1 for i, (a, b) in enumerate(zip(old, cur)) if a != b]
        if len(old) != len(cur) or sorted(set(changed)) != sorted(set(n for n, *_ in edits)):
            sys.exit(f"refused after write: {tool.name} changed lines {changed}, expected {[n for n, *_ in edits]}")
        print(f"APPLIED {tool.name}: lines {sorted(set(changed))} (pre-edit copy {keep})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
