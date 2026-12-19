# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_sweep_classes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 32 (orchestrator): run the citation sweep, ``r32_para_sweep.py``, once per phrase class that round 32's pass
changes, over the five living documents (``orch/r32_living_docs.txt``) and the thirty-two round handoffs
(``orch/r32_round_handoffs.txt``), each class's output kept as ``orch/r32_para_sweep_<class>_<suffix>.txt``, and print
each class's match count per list, so that an instance of a class the pass does not change is seen before the freeze.
Round 31's ``r31_sweep_classes.py`` with its nine classes replaced by round 32's seventeen, those of the fork's
``tmp/phase16-round32/orch/fork_rd/rd_sweep.py``, which drafted the pass from them; written whole by the session that
writes round 32's pass (the copied form is ``tmp/phase16-round32/orch/pre_hand/r32_sweep_classes.py.txt``).
Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round32/o/r32_sweep_classes.py <suffix>
"""

import subprocess  # nosec B404 - runs the round's own sweep with fixed argv
import sys
from pathlib import Path

O = Path("tmp/phase16-round32/o")
ORCH = Path("tmp/phase16-round32/orch")
LISTS = {"living": ORCH / "r32_living_docs.txt", "handoffs": ORCH / "r32_round_handoffs.txt"}
CLASSES = {
    # the transcript probes read tool_use records only (Lane 16P-R32B's NIT 6)
    "transcript": r"no session'?s? transcript record",
    # a batch, not a date's batch (Lane 16P-R32A's NIT 8, Lane 16P-R32B's MINOR 1)
    "batch": r"each date's (batch|pulls)",
    # the 14:25Z pull and pulls of a feature branch (Lane 16P-R32B's MINOR 1)
    "branchpull": r"14:25:4[3-7]Z|pull --tags|pulls of no trio primary",
    # the AskUserQuestion unit (Lane 16P-R32A's MINOR 3, Lane 16P-R32B's NIT 5)
    "questions": r"\b(two|three|nine|eleven|twelve|thirteen|\d+) (other |same )?(AskUserQuestion )?questions\b|AskUserQuestion calls",
    # a relocated record given without "last" (Lane 16P-R32A's NIT 6)
    "relocated": r"`relocated` record",
    # the fork's work given to the orchestrator (Lane 16P-R32A's MINOR 1)
    "fork": r"re-derived by the orchestrator|Re-derived at source|re-derived at source|its fork|a fork of",
    # the bound overstated (Lane 16P-R32B's NIT 2)
    "bound": r"bounded by the pass's re-read|each bounded|round 31's record\)?\.?$|being in round 31's record",
    # the 42 credited to round 31's record (Lane 16P-R32A's NIT 1, Lane 16P-R32B's NIT 3)
    "fortytwo": r"\b42\b",
    # the count's present tense (Lane 16P-R32B's NIT 4)
    "count": r"while it runs|run two more|which run two|still at `05f534b4`|`cef03a06`",
    # the check by blob id (Lane 16P-R32B's MINOR 2)
    "blob": r"by blob id|checked equal to `f694a450`",
    # the landing's single call (Lane 16P-R32B's MINOR 3)
    "landing": r"ledger alone and last|createCommitOnBranch",
    # probe line cites at the pre-fix copy (Lane 16P-R32A's NIT 2, Lane 16P-R32B's NIT 1)
    "codeqllines": r"`a_[a-z0-9_]+` \(`:\d+|in its `a_[a-z0-9_]+` \(`:",
    # the tools-run classes (Lane 16P-R32A's MAJOR 1, Lane 16P-R32B's NIT 6)
    "ranbyname": r"invoked by name|ran by name|only through another|first ran in",
    # the git grep count (Lane 16P-R32A's NIT 4)
    "gitgrep": r"git grep -l 'gate G5'",
    # the --to-ref commit unnamed (Lane 16P-R32A's NIT 5)
    "toref": r"--to-ref",
    # the G5 account (the orchestrator's, from round 32's archive)
    "g5": r"\b(9[6-9]|10[0-7])\b (archived )?probes|makes (9[6-9]|10[0-7]) files|account (stays |becomes |at )?(9[6-9]|10[0-7])|(9[6-9]|10[0-7]) \((9[0-9]|100) by",
    # the Supersedes line's count of round handoffs (the orchestrator's)
    "supersedes": r"thirty(-one|-two)? round|twenty-(eight|nine) round",
}


def main():
    sfx = sys.argv[1]
    for name, rx in CLASSES.items():
        out = ORCH / f"r32_para_sweep_{name}_{sfx}.txt"
        parts = []
        counts = []
        for label, lst in LISTS.items():
            r = subprocess.run([sys.executable, "-B", str(O / "r32_para_sweep.py"), str(lst), rx], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
            lines = [ln for ln in r.stdout.splitlines() if ln.strip()]
            counts.append(f"{label} {len(lines)}")
            parts.append(f"== {label} ({lst}) regex {rx!r}: {len(lines)} match(es), exit {r.returncode}\n" + r.stdout + r.stderr)
        out.write_text("\n".join(parts), encoding="utf-8")
        print(f"{name}: " + ", ".join(counts) + f" -> {out}")


if __name__ == "__main__":
    main()
