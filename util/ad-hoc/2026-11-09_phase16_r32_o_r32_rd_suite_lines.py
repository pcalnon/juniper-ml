# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_rd_suite_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 32 (fork of session 6290230e): read ``.github/workflows/ci.yml`` and ``AGENTS.md`` at a revision by ``git show``
and print the ``python3 -m unittest`` line count, the distinct suites named on single-suite lines, the lines that name
no single suite or re-run one (with their line numbers and first 100 characters), and ``AGENTS.md``'s "full ordered
list of N", so that Lane 16P-R32B's NIT 4 (the two extra lines re-run suites already counted) is re-derived at
source. Writes nothing. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round32/orch/fork_rd/rd_suite_lines.py <rev>
"""

import re
import subprocess  # nosec B404 - runs git show with fixed argv
import sys


def show(rev, path):
    return subprocess.run(["git", "show", f"{rev}:{path}"], capture_output=True, text=True, check=True).stdout  # nosec B603 B607 - fixed argv


def main():
    rev = sys.argv[1]
    ci = show(rev, ".github/workflows/ci.yml").splitlines()
    agents = show(rev, "AGENTS.md")
    lines = [(n, ln) for n, ln in enumerate(ci, 1) if "python3 -m unittest" in ln]
    seen, extra = {}, []
    for n, ln in lines:
        m = re.search(r"python3 -m unittest(?: -v)? (tests/\S+\.py|tests\.\S+)\s*$", ln.strip())
        if m and m.group(1) not in seen:
            seen[m.group(1)] = n
        else:
            extra.append((n, ln.strip()[:100]))
    print(f"{rev}: unittest lines {len(lines)}; distinct single-suite lines {len(seen)}")
    for n, t in extra:
        print(f"  extra :{n} {t}")
    print("AGENTS.md: " + ", ".join(re.findall(r"full ordered list of (\d+)", agents)))


if __name__ == "__main__":
    main()
