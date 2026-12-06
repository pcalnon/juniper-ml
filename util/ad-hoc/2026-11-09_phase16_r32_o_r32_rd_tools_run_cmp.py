# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_rd_tools_run_cmp.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Round 32 (fork of session 6290230e): compare a round's recorded tools-run list (``r<N>_tools_run.py``'s output,
``RAN``/``NEVER`` lines) with ``rd_tools_run_fixed.py``'s re-count, tool by tool, and say for each tool the two
disagree on whether the fixed count's first invocation falls before a cut-off time, so a recorded run-class count can
be checked as a SET, not only as a number. Writes nothing. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round32/orch/fork_rd/rd_tools_run_cmp.py <recorded.txt> <fixed.txt> <cut-off, ISO UTC>
"""

import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()



def main():
    rec_path, fix_path, cut = sys.argv[1], sys.argv[2], sys.argv[3]
    rec = {}
    for ln in _p16_read(rec_path, encoding="utf-8").splitlines():
        m = re.match(r"(RAN|NEVER)\s+(\S+)", ln)
        if m:
            rec[m.group(2)] = m.group(1)
    fix, first, cur = {}, {}, None
    for ln in _p16_read(fix_path, encoding="utf-8").splitlines():
        m = re.match(r"(RAN|NEVER)\s+(\S+)", ln)
        if m:
            cur = m.group(2)
            fix[cur] = m.group(1)
            continue
        m = re.match(r"\s+invoked \S+ ~?(\S+)", ln)
        if m and cur and cur not in first:
            first[cur] = m.group(1)
    before = {t for t, ts in first.items() if ts != "None" and ts < cut}
    n = 0
    for t in sorted(set(rec) | set(fix)):
        r = rec.get(t, "-")
        f = "RAN" if t in before else ("RAN-AFTER" if fix.get(t) == "RAN" else fix.get(t, "-"))
        if r != f.replace("-AFTER", "") or f == "RAN-AFTER":
            print(f"{t}: recorded {r}, fixed {f} (first invocation {first.get(t, '-')})")
        n += f == "RAN"
    print(f"invoked by name before {cut}: {n}; recorded RAN: {sum(1 for v in rec.values() if v == 'RAN')}")


if __name__ == "__main__":
    main()
