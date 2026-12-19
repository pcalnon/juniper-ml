# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/rebuild_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33A (probes fork): rebuild each of round 32's 150 archived ``.py`` files from its lane source under the
archiver's header and compare with the copy at the freeze (extracted by ``git archive`` into ``arch36/``), the pre-fix
copies (``orch/pre_codeql/``, ``orch/pre_codeql_o/``) and the G5 before copies (``g5_before/``); for each file that
differs, print the classic ``diff`` of the pre-fix copy against the freeze's copy and compare it with the recorded
diff file. Usage, from this fork's scratch directory:
    python3 -B rebuild_check.py
"""

import re
import subprocess  # nosec B404 - runs /usr/bin/diff with fixed argv
import sys
from pathlib import Path

WT = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
R32 = WT / "tmp/phase16-round32"
ARCH = Path(__file__).resolve().parent / "arch36/util/ad-hoc"
LANES = {"a": R32 / "lane16PR32A", "b": R32 / "lane16PR32B", "o": R32 / "o"}
RUNS = {"a": R32 / "r32_archive_run.txt", "b": R32 / "r32_archive_run.txt", "o": R32 / "o/r32_archive_run.txt"}
PRE = {"a": R32 / "orch/pre_codeql", "b": R32 / "orch/pre_codeql", "o": R32 / "orch/pre_codeql_o"}
G5B = R32 / "g5_before"
DIFFS_LANE = {
    "2026-11-09_phase16_r32_a_f_probes_never_ran_usage.py": R32 / "r32_codeql_diff_never_ran_usage.txt",
    "2026-11-09_phase16_r32_a_f_shape_narrowed.py": R32 / "r32_codeql_diff_narrowed.txt",
    "2026-11-09_phase16_r32_a_f_shape_short_added2.py": R32 / "r32_codeql_diff_short_added2.txt",
    "2026-11-09_phase16_r32_b_lists_check.py": R32 / "r32_codeql_diff_lists_check.txt",
    "2026-11-09_phase16_r32_b_pack_sim.py": R32 / "r32_codeql_diff_pack_sim.txt",
}


def header(lane, label, rel):
    return (
        f"# Archived 2026-11-09: Phase 16 review, round 32, {label} (lane '{lane}').\n"
        f"# Its own probe, copied from the lane's scratch path '{rel}'; content unchanged below this header.\n"
        "# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.\n"
    )


def expected(lane, label, rel):
    text = (LANES[lane] / rel).read_bytes().decode("utf-8", errors="replace")
    shebang = ""
    if text.startswith("#!"):
        first, _, text = text.partition("\n")
        shebang = first + "\n"
    return shebang + header(lane, label, rel) + text


def classic_diff(a, b):
    r = subprocess.run(["/usr/bin/diff", str(a), str(b)], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    return r.stdout


def main():
    plan = []
    for lane in ("a", "b", "o"):
        for raw in RUNS[lane].read_text(encoding="utf-8").splitlines():
            m = re.match(r"ARCHIVE +(\w): (\S+) -> (\S+)$", raw)
            if m and m.group(1) == lane:
                plan.append((lane, m.group(2), m.group(3)))
    print(f"planned: {len(plan)} (a {sum(p[0] == 'a' for p in plan)}, b {sum(p[0] == 'b' for p in plan)}, o {sum(p[0] == 'o' for p in plan)})")
    on_disk = sorted(p.name for p in ARCH.glob("*.py"))
    print(f"archived .py at the freeze: {len(on_disk)}; planned targets present: {sum((ARCH / t).exists() for _l, _r, t in plan)}")
    missing = sorted(set(on_disk) - {t for _l, _r, t in plan})
    print(f"archived but not planned: {missing}")
    labels = {}
    for lane, _rel, target in plan:
        # The header's first line is the file's first, or its second after a shebang or the G5 tool's marker line.
        first = next(ln for ln in (ARCH / target).read_text(encoding="utf-8").split("\n")[:3] if ln.startswith("# Archived "))
        m = re.match(r"# Archived 2026-11-09: Phase 16 review, round 32, (.*) \(lane '(\w)'\)\.$", first)
        labels.setdefault(lane, set()).add(m.group(1) if m else f"BAD: {first[:80]}")
    for lane, ls in labels.items():
        print(f"lane {lane}: {len(ls)} distinct label(s), length {[len(x) for x in ls]}")
    label = {lane: next(iter(ls)) for lane, ls in labels.items()}
    counts = {"same": 0, "codeql": 0, "g5": 0, "other": 0}
    for lane, rel, target in plan:
        exp = expected(lane, label[lane], rel)
        final = (ARCH / target).read_bytes().decode("utf-8")
        pre = PRE[lane] / target
        pre_ok = pre.exists() and pre.read_bytes().decode("utf-8") == exp
        g5b = G5B / target
        g5_ok = g5b.exists() and g5b.read_bytes().decode("utf-8") == exp
        if not pre_ok:
            print(f"PRE-COPY DIFFERS from rebuild: {target} (exists {pre.exists()})")
        if g5b.exists() and not g5_ok:
            print(f"G5 BEFORE COPY DIFFERS from rebuild: {target}")
        if final == exp:
            counts["same"] += 1
            continue
        d = classic_diff(pre, ARCH / target)
        if target in DIFFS_LANE:
            rec = DIFFS_LANE[target].read_text(encoding="utf-8")
            print(f"CODEQL {target}: diff equals the recorded diff: {d == rec}")
            counts["codeql"] += 1
        elif lane == "o":
            name = target.split("_r32_o_r32_", 1)[1][:-3]
            rec_path = R32 / f"orch/r32_o_codeql_diff_{name}.txt"
            if rec_path.exists():
                print(f"CODEQL o {target}: diff equals the recorded diff: {d == rec_path.read_text(encoding='utf-8')}")
                counts["codeql"] += 1
            else:
                print(f"OTHER o {target}: differs, no recorded diff:\n{d}")
                counts["other"] += 1
        elif g5b.exists():
            hunks = [ln for ln in d.splitlines() if re.match(r"^\d", ln)]
            print(f"G5 {target}: {len(hunks)} hunk(s): {hunks}")
            counts["g5"] += 1
        else:
            print(f"OTHER {target}: differs, no recorded edit:\n{d}")
            counts["other"] += 1
    print(counts)


if __name__ == "__main__":
    sys.exit(main())
