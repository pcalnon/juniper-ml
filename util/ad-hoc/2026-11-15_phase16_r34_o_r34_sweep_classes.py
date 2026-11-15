# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_sweep_classes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34 (orchestrator): run the citation sweep, ``r34_para_sweep.py``, once per phrase class that round 34's pass
changes, over the five living documents (``orch/r34_living_docs.txt``) and the thirty-five round handoffs
(``orch/r34_round_handoffs.txt``), each class's output kept as ``orch/r34_para_sweep_<class>_<suffix>.txt``, and print
each class's match count per list, so that an instance of a class the pass does not change is seen before the freeze.
Round 33's ``r33_sweep_classes.py`` with its twenty-six classes replaced by round 34's thirty-nine, those of the
fork's ``tmp/phase16-round34/orch/fork_rd/rd_sweep.py``, which drafted the pass from them (its return said forty; its
own list names thirty-nine), their block copied from that file unchanged by ``awk`` and ``cat``; the rest written
whole by the session that writes round 34's pass (the copied form is
``tmp/phase16-round34/orch/pre_hand/r34_sweep_classes.py.txt``).
Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/o/r34_sweep_classes.py <suffix>
"""

import subprocess  # nosec B404 - runs the round's own sweep with fixed argv
import sys
from pathlib import Path

O = Path("tmp/phase16-round34/o")
ORCH = Path("tmp/phase16-round34/orch")
LISTS = {"living": ORCH / "r34_living_docs.txt", "handoffs": ORCH / "r34_round_handoffs.txt"}
CLASSES = {
    # the landing's resume and its dry run (Lane 16P-R34A's MAJOR 1, Lane 16P-R34B's MAJOR 2)
    "dryrun": r"--dry-run` lists|dry run kept|lists each group",
    # step 2's pin of the stack script (Lane 16P-R34B's MAJOR 1)
    "stackpin": r"equal to `f694a450`|--quiet f694a450|show f694a450:util/isolated_stack|equal to `187e3258`",
    # the baseline pushed again when main moves (Lane 16P-R34B's MAJOR 3)
    "mainmoves": r"push the baseline again|If `main` moves before",
    # the reaper clause (Lane 16P-R34A's MAJOR 2, Lane 16P-R34B's MINOR 17)
    "uptodate": r"until this PR is brought up to date|is and stays",
    # the scripts' lines cited unpinned (Lane 16P-R34A's MINOR 1, Lane 16P-R34B's MINOR 16)
    "stacklines": r"isolated_stack\.bash:\d|reap_pytest_orphans\.bash:\d|launcher's `:\d",
    # the fork-checked claim (Lane 16P-R34A's MINOR 2, Lane 16P-R34B's MINOR 12)
    "forkchecked": r"checked at source by the orchestrator's fork|drafted and checked at source",
    # the arm's body (Lane 16P-R34A's MINOR 3)
    "storedbody": r"stored no body|given no body",
    # the flagged calls (Lane 16P-R34A's MINOR 4)
    "flagged": r"fetch origin` in the cascor|worktree add -b",
    # four figures, not five (Lane 16P-R34A's MINOR 5)
    "figures": r"landing's (five|four) figures|four of the landing's",
    # 60 lines shorter (Lane 16P-R34A's MINOR 6, Lane 16P-R34B's MINOR 21)
    "shorter": r"\b6[04] lines shorter",
    # the add/add reason (Lane 16P-R34A's MINOR 7, Lane 16P-R34B's MINOR 18)
    "addadd": r"add/add",
    # the banner on main (Lane 16P-R34A's MINOR 8)
    "mainbanner": r"line numbers are `4963cb52`'s|51, 418 and 421",
    # round 32's windows' dates (Lane 16P-R34A's MINOR 9)
    "windows": r"`:16690`|`:17001-17042`",
    # tools that never ran (Lane 16P-R34A's MINOR 10)
    "neverran": r"\b(19|20) never ran",
    # the G-TMP lines left for #2360 (Lane 16P-R34A's MINOR 11)
    "gtmpreason": r"#2360's regeneration|for #2360's .{0,20}baseline",
    # r33rp's banner (Lane 16P-R34A's MINORs 12 and 13)
    "r33rpbanner": r"14:59:18Z|15:14:32Z|`f85fbc8b`|11:17:05Z",
    # the /tmp logs (Lane 16P-R34B's MINOR 6)
    "tmplogs": r"which stay there|logs can go from|left in `/tmp` after|whose ten days a read|stood until `/tmp`",
    # harcot's merges (Lane 16P-R34B's MINOR 7)
    "harcot": r"its reflog words|fast-forward merges? of `origin/main`",
    # "Extend, then close" (Lane 16P-R34B's MINOR 8, Lane 16P-R34A's NIT 12)
    "extendclose": r"Extend, then close",
    # the close carried (Lane 16P-R34B's MINOR 9)
    "close": r"would load them|a merge, a pull\)|closes at that read|list of pulls is closed",
    # the pre-launch pass's order (Lane 16P-R34B's MINOR 10; the owner's ruling)
    "prelaunch": r"a pass may precede|Every round|Before a round's launch",
    # line 1265 (Lane 16P-R34B's MINOR 11)
    "line1265": r"line 1265",
    # "on this host" (Lane 16P-R34B's MINOR 13)
    "thishost": r"transcript on this host|session on this host",
    # the ledger's fit (Lane 16P-R34B's MINOR 14)
    "fits": r"only the call shows|`41e58f90`",
    # the sweep's limit (Lane 16P-R34B's MINOR 15)
    "sweepmech": r"only with its answer|each that round's|whose turn has not written",
    # the reaper's roots (Lane 16P-R34B's MINOR 16)
    "roots": r"roots come from",
    # the drivers' issue (Lane 16P-R34B's MINOR 19)
    "issue": r"follow-up issue|opens a juniper-ml issue",
    # the baseline in the Changed lists (Lane 16P-R34B's MINOR 20)
    "baseline": r"tmp_path_literal_baseline\.json",
    # the G-TMP count (Lane 16P-R34A's NIT 9, Lane 16P-R34B's NIT)
    "gtmpcount": r"1,196|1,218|\b168 files|484 files|483 files|1,649|1,671",
    # the first run (Lane 16P-R34B's MINOR 4)
    "firstrun": r"fail gate G-TMP after|from its first run",
    # #2360 owed (Lane 16P-R34B's NIT, Lane 16P-R34A's NIT 31)
    "owes": r"still owes|nothing of #2360 is owed",
    # "On main since" (both lanes' Since the freeze)
    "mainsince": r"On `main` since",
    # the date rule's dates (Lane 16P-R34B's NIT)
    "utc": r"on each date,? (by UTC, )?on which",
    # "each later round's" and "round passes" (Lane 16P-R34B's NIT)
    "laterround": r"each later round's|round passes",
    # the 2026-11-11 return (Lane 16P-R34A's NIT 8)
    "gitignore": r"`fix/gitignore-update`",
    # the 2026-11-13 trio pulls and the primary's path since the close (the orchestrator's)
    "pulls1113": r"09:49:59Z|09:50:0[89]Z|`55ac2168`|`66b39a5c`|`3cf8867c`|`4a786c81`",
    # the other arc's two questions (the owner's rulings of 2026-11-13)
    "otherarc": r"another arc's|Probe per environment|Guarded session pulls",
    # the G5 account (the orchestrator's, from round 34's archive)
    "g5": r"\b(12[3-9]|13[0-6])\b (archived )?probes|makes (12[3-9]|13[0-6]) files|account (stays |becomes |at )?(12[3-9]|13[0-6])\b|\((115|126) by|(eight|ten) (hand edits|by hand)",
    # the Supersedes line's count of round handoffs (the orchestrator's)
    "supersedes": r"thirty(-three|-four|-five)? round",
}


def main():
    sfx = sys.argv[1]
    for name, rx in CLASSES.items():
        out = ORCH / f"r34_para_sweep_{name}_{sfx}.txt"
        parts = []
        counts = []
        for label, lst in LISTS.items():
            r = subprocess.run([sys.executable, "-B", str(O / "r34_para_sweep.py"), str(lst), rx], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
            lines = [ln for ln in r.stdout.splitlines() if ln.strip()]
            counts.append(f"{label} {len(lines)}")
            parts.append(f"== {label} ({lst}) regex {rx!r}: {len(lines)} match(es), exit {r.returncode}\n" + r.stdout + r.stderr)
        out.write_text("\n".join(parts), encoding="utf-8")
        print(f"{name}: " + ", ".join(counts) + f" -> {out}")


if __name__ == "__main__":
    main()
