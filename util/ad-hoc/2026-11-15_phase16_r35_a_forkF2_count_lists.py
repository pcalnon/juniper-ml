# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF2/count_lists.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Count round-handoff names in h1025's Supersedes line (to 'which each carry a SUPERSEDED banner'), h1025's Changed
list entry and the PR body draft's Files entry, at 1e5ac104 and 57ab577a, and print the count words near them."""
import re
from pathlib import Path

F2 = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round35/lane16PR35A/forkF2"
H = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md"
P = "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md"
NAME = re.compile(r"`(HANDOFF_[0-9-]+_canopy-phase1[26]-[^`]*\.md)`")


def seg(text, start_pat, end_pat):
    i = re.search(start_pat, text)
    if not i:
        return None
    j = text.find(end_pat, i.start())
    return text[i.start():j + len(end_pat)]


for tree in ("t1e5a", "t57ab", "t9645"):
    h = (F2 / tree / H)
    p = (F2 / tree / P)
    if h.exists():
        t = h.read_text(encoding="utf-8")
        s = seg(t, r"\*\*Supersedes\*\*", "which each carry a SUPERSEDED banner")
        names = NAME.findall(s)
        rh = [n for n in names if "phase16" in n]
        cw = re.findall(r"the ([a-z-]+) round\s+handoffs", s)
        print(f"{tree} h1025 Supersedes: {len(names)} names, {len(rh)} phase16, count word {cw}, dup {len(rh) - len(set(rh))}")
        # Changed list: the entry ending '(new; each SUPERSEDED by this file);'
        k = t.find("(new; each SUPERSEDED by this file);")
        st = t.rfind("\n  - ", 0, k)
        s2 = t[st:k]
        n2 = [n for n in NAME.findall(s2) if "phase16" in n]
        print(f"{tree} h1025 Changed list entry: {len(n2)} phase16 names; head: {s2[:110]!r}")
        print(f"   set equal to Supersedes' phase16 names: {set(n2) == set(rh)}; only-in-changed {sorted(set(n2) - set(rh))[:3]} only-in-supersedes {sorted(set(rh) - set(n2))[:3]}")
    if p.exists():
        t = p.read_text(encoding="utf-8")
        k = t.find("(new; each SUPERSEDED by it);")
        st = t.rfind("\n  - ", 0, k)
        s3 = t[st:k]
        n3 = [n for n in NAME.findall(s3) if "phase16" in n]
        print(f"{tree} PR draft Files entry: {len(n3)} phase16 names; head: {s3[:120]!r}")
