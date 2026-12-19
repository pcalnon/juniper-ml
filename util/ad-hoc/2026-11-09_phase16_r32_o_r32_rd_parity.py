# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_rd_parity.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Round 32 (fork of session 6290230e): read a built spec (EXACT blocks) and report, for every new line that is not in
its block's old text, an odd count of backticks (a code span split across lines) and a width over the given limit, so
that a drafted source can be checked before the orchestrator's gate. Writes nothing. Usage, from the worktree root:
    python3 -B tmp/phase16-round32/orch/fork_rd/rd_parity.py <spec> <width>
"""

import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()



def main():
    spec, width = _p16_read(sys.argv[1], encoding="utf-8").split("\n"), int(sys.argv[2])
    blocks, cur, mode = [], None, None
    for ln in spec:
        if ln.startswith("@@ "):
            cur = {"head": ln, "old": [], "new": []}
            blocks.append(cur)
            mode = None
        elif ln == "<<<":
            mode = "old"
        elif ln == ">>>":
            mode = "new"
        elif cur is not None and mode:
            cur[mode].append(ln)
    bad = 0
    for b in blocks:
        olds = set(b["old"])
        for ln in b["new"]:
            if ln in olds or ln.startswith("{{+ "):
                continue
            limit = 135 if " H_PARENT " in b["head"] else (512 if " PR_DRAFT " in b["head"] else width)
            if ln.count("`") % 2 or len(ln) > limit:
                bad += 1
                print(f"{b['head'][:40]} | {len(ln)} odd={ln.count('`') % 2} | {ln[:90]}")
    print(f"{len(blocks)} blocks, {bad} lines flagged")


if __name__ == "__main__":
    main()
