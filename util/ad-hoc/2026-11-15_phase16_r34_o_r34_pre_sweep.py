# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_pre_sweep.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34, pre-launch pass (the orchestrator's fork): run the paragraph sweep, ``r34_para_sweep.py``, once per phrase
class that the pre-launch pass may change, over the five living documents and the thirty-four round handoffs (the
fork's lists, ``tmp/phase16-round34/orch/fork_pre/{living_docs,round_handoffs}.txt``), keep each class's output as
``tmp/phase16-round34/orch/fork_pre/sweep_<class>.txt`` and print each class's match count per list, with the count of
the ledger's matches that lie outside its Consensus record's entries for rounds 1 to 32 (its lines 14330 to 17384 at
``4963cb52``), which are those rounds' records and are not rewritten. ``r34_sweep_classes.py``'s form with the
pre-launch pass's classes. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/o/r34_pre_sweep.py [class ...]
"""

import re
import subprocess  # nosec B404 - runs the round's own sweep with fixed argv
import sys
from pathlib import Path

O = Path("tmp/phase16-round34/o")
PRE = Path("tmp/phase16-round34/orch/fork_pre")
LISTS = {"living": PRE / "living_docs.txt", "handoffs": PRE / "round_handoffs.txt"}
LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
OLD_RECORDS = (14330, 17384)
CLASSES = {
    # juniper-ml#2360's order against Phase 16 (the owner's ruling of 2026-11-12: #2360 first; merged 02:18:03Z)
    "order2360": r"merges? last|lands? last|land(s|ed)? first|#2360 last|Phase 16 first|before this PR has merged|after this PR has merged|once this PR is on `main`|If it has merged|if #2360 merges first|has not merged",
    # #2360's state as an open pull request
    "state2360": r"armed since|auto-merge|re-arm|DIRTY|BEHIND|`0b256139`|`96c54b9f`|update-branch` on it|resolve none of its conflicts",
    # #2360's baseline, figures and follow-ups, which it no longer owes as an open pull request
    "owes2360": r"update-baseline|regenerate its baseline|314 files|452 lines|\(227 suites\)|follow-up 2|follow-up issue|still owes|Last Updated",
    # the gate's count against this branch's files
    "gtmpcount": r"literal lines?|such lines in|recount on the final tree|allow pragma",
    # the suite counts that #2360's merge moved on main
    "suites": r"full ordered list of|`main`'s 23[0-9]|23[0-9] at `|\b23[0-9] suites",
    # O13's list and its date rule; the pulls' last entry and read time
    "o13list": r"14:19:32Z|as read at 15:08:53Z|on each date on which|who made the pulls|no actor recorded|no session's transcript record",
    # the repositories directly under Juniper/ (juniper-harcot cloned 2026-11-10 01:12:13Z)
    "repos": r"eleven repositor|eleven primar|the eleven\b|twelve repositor",
    # main's head and counts at round 33's freeze
    "mainhead": r"`f85fbc8b`|`1710ea90`|`a03680c8`|12[01] commits|62[01] paths|`4bae7520`",
    # the sibling mains and the canopy primary's head
    "siblings": r"`d2cc7cd1`|`609a26a3`|`b4b01904`|`7640d420`|`272ff615`|`c4245a33`|`857efbc5`",
    # the open pull requests' counts
    "openprs": r"\b4[0-3] open PRs|open PRs\b|share a path with #2360|sharing (nine|eight) paths",
    # round 34, its launch and its session
    "round34": r"round 34|lane16PR34|16P-R34|next round",
    # the sessions and handoffs a round runs from
    "sessions": r"4d06bd18|07e7105d|runs? in that same session|no handoff was written|round-33 reports-in|r33rp",
    # an ask sweep and a call awaiting its answer
    "askmiss": r"awaiting (its|an) answer|no sweep can|fourteen AskUserQuestion|eighteen calls|AskUserQuestion calls",
    # merge approval
    "approval": r"merge approval|approval granted|does not carry",
    # the juniper-ml primary's place (h1025's Git state)
    "gitstate": r"stands on `main`|still stands on|juniper-ml primary (checkout )?(is|stands|stood|was)|left that checkout|primary on #2360",
    # the landing: its base, its shared paths, its push
    "landing": r"create the remote branch|--base <full|path is shared|shared path|touch none of this branch's paths|push_phase9_signed_groups|If no PR exists|refuses a dirty tree|untracked file",
    # the trio, its guards and the four legs
    "trio": r"e2e-trio-2026-09-22|P3-05|2902773|2913427|2913613|2913899",
    # the triage figures
    "triage": r"86 / 64|86/64|86 findings",
    # the weekly limit and the relaunch
    "limit": r"weekly|rate limit|relaunch(ed)? round|launch1_ratelimited",
    # the drivers' defaults menu and where its ruling is recorded
    "menu": r"menu below|menu for the|14 undated|undated `e2e_\*` drivers|where they point",
    # the G5 account and the archive's figures the pass may need to restate
    "paths": r"2,196|1,781|PR paths|link-checked",
}


def main():
    wanted = sys.argv[1:] or list(CLASSES)
    for name in wanted:
        rx = CLASSES[name]
        parts, counts = [], []
        for label, lst in LISTS.items():
            r = subprocess.run([sys.executable, "-B", str(O / "r34_para_sweep.py"), str(lst), rx], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
            lines = [ln for ln in r.stdout.splitlines() if ln.strip()]
            living = 0
            for ln in lines:
                m = re.match(r"(\S+?):(\d+)-(\d+): ", ln)
                if m and not (m.group(1) == LEDGER and OLD_RECORDS[0] <= int(m.group(2)) <= OLD_RECORDS[1]):
                    living += 1
            counts.append(f"{label} {len(lines)} ({living} outside rounds 1-32's records)")
            parts.append(f"== {label} ({lst}) regex {rx!r}: {len(lines)} match(es), exit {r.returncode}\n" + r.stdout + r.stderr)
        (PRE / f"sweep_{name}.txt").write_text("\n".join(parts), encoding="utf-8")
        print(f"{name}: " + ", ".join(counts))


if __name__ == "__main__":
    main()
