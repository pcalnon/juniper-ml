# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_sweep_classes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 33 (orchestrator): run the citation sweep, ``r33_para_sweep.py``, once per phrase class that round 33's pass
changes, over the five living documents (``orch/r33_living_docs.txt``) and the thirty-three round handoffs
(``orch/r33_round_handoffs.txt``), each class's output kept as ``orch/r33_para_sweep_<class>_<suffix>.txt``, and print
each class's match count per list, so that an instance of a class the pass does not change is seen before the freeze.
Round 32's ``r32_sweep_classes.py`` with its seventeen classes replaced by round 33's twenty-six, those of the fork's
``tmp/phase16-round33/orch/fork_rd/rd_sweep.py``, which drafted the pass from them; written whole by the session that
writes round 33's pass (the copied form is ``tmp/phase16-round33/orch/pre_hand/r33_sweep_classes.py.txt``).
Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round33/o/r33_sweep_classes.py <suffix>
"""

import subprocess  # nosec B404 - runs the round's own sweep with fixed argv
import sys
from pathlib import Path

O = Path("tmp/phase16-round33/o")
ORCH = Path("tmp/phase16-round33/orch")
LISTS = {"living": ORCH / "r33_living_docs.txt", "handoffs": ORCH / "r33_round_handoffs.txt"}
CLASSES = {
    # the 2026-11-09 pulls after round 32's freeze (Lane 16P-R33A's MAJOR 1, Lane 16P-R33B's MAJOR 1)
    "pulls1109": r"10:37:12Z|10:44:0[68]Z|10:44:1[01]Z|`b4b01904`|`857efbc5`|`7640d420`|`272ff615`",
    # a primary given as not pulled (Lane 16P-R33A's MAJOR 1, Lane 16P-R33B's MINOR 5)
    "notpulled": r"(its )?primary (has )?not (then )?pulled|which its primary has not pulled|not then pulled",
    # O13's date rule and the pulls it leaves out (Lane 16P-R33B's MINOR 1, Lane 16P-R33A's NIT 18; the owner's ruling)
    "daterule": r"dates? (on which |when )?(a |no )?trio primary|19:59:53Z|01:27:31Z|09:16:01Z|neither pulling `main`",
    # the 09:46:20Z pull's class (Lane 16P-R33A's MAJOR 1, Lane 16P-R33B's MAJOR 1)
    "pull0946": r"09:46:(15|20)Z",
    # the final build's time (Lane 16P-R33B's MINOR 5)
    "beforebuild": r"right before the final build|before the final build",
    # the inline-command lists (Lane 16P-R33A's MINOR 1)
    "inline": r"inline_cmds_|inline commands|one `python3 -B -c`",
    # the fork's drafts and the orchestrator's edits (Lane 16P-R33A's MINOR 2)
    "forkdrafts": r"drafted the spec's|orchestrator_edits_to_fork_drafts|edited (them )?in place",
    # the 1.53 MB statement (Lane 16P-R33A's MINOR 3, Lane 16P-R33B's NIT 2)
    "mb": r"1\.53 MB",
    # a transcript line given for a command's own record (Lane 16P-R33A's NIT 9, Lane 16P-R33B's NIT 1)
    "line1453": r"line 145[36]\b",
    # the sweep's times (Lane 16P-R33A's NIT 10)
    "sweeptime": r"at 09:2[02]Z",
    # an ask sweep that cannot list a call awaiting its answer (Lane 16P-R33B's MINOR 2)
    "askmiss": r"af588a27|awaiting (its|an) answer",
    # the landing's REST budget, resume and final check (Lane 16P-R33B's MINOR 3)
    "restbudget": r"rate_limit|REST call|`:142-151`|`:121`",
    # the ledger's size for the landing (Lane 16P-R33B's NIT 3)
    "ledgersize": r"1,555,689|2,074,252|1,581,537|2,108,716",
    # the job the -k RealEngine line runs in (Lane 16P-R33B's NIT 4)
    "jobname": r"gitleaks job|Security Scan",
    # short-line cites dated by the banner's placement (Lane 16P-R33B's NIT 5)
    "placed": r"as round 3[0-9] placed it",
    # O13 lines that name only some dates' pulls (Lane 16P-R33B's NIT 7 and MINOR 6)
    "o13line": r"who made the pulls",
    # the gate scripts in the lists (Lane 16P-R33B's NIT 8)
    "gatescripts": r"gate helpers|rebuild_and_gate",
    # h1025's Git state on the juniper-ml primary (Lane 16P-R33B's MINOR 4, Lane 16P-R33A's NIT 17)
    "gitstate": r"stood at round|`feat/wrote-quick-ad-hoc-pid-attribute-search`|`b9d74619`",
    # "every finding holds" (Lane 16P-R33A's NIT 8)
    "everyfinding": r"every finding holds",
    # the file-set sentence (Lane 16P-R33A's NIT 7)
    "fileset": r"ten less|nine less|less the round-",
    # the G-TMP outputs cited (Lane 16P-R33A's NIT 12)
    "gtmpcite": r"g5_gtmp_lanes\{",
    # the final gate's runs (Lane 16P-R33A's NIT 11)
    "gateruns": r"the gate trial and the final gate",
    # the open PRs after #2522's merge (Lane 16P-R33A's NIT 14, Lane 16P-R33B's NIT 6)
    "openprs": r"overtaken in one",
    # the G5 account (the orchestrator's, from round 33's archive)
    "g5": r"\b(10[0-7]|12[0-3])\b (archived )?probes|makes (10[0-7]|12[0-3]) files|account (stays |becomes |at )?(10[0-7]|12[0-3])\b|(10[0-7]|12[0-3]) \((100|115) by|(seven|eight) (hand edits|by hand)",
    # the Supersedes line's count of round handoffs (the orchestrator's)
    "supersedes": r"thirty(-one|-two|-three)? round",
    # round 33 run from the round-32 reports-in handoff (the orchestrator's)
    "ranround33": r"ran round 33|round 33 from",
}


def main():
    sfx = sys.argv[1]
    for name, rx in CLASSES.items():
        out = ORCH / f"r33_para_sweep_{name}_{sfx}.txt"
        parts = []
        counts = []
        for label, lst in LISTS.items():
            r = subprocess.run([sys.executable, "-B", str(O / "r33_para_sweep.py"), str(lst), rx], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
            lines = [ln for ln in r.stdout.splitlines() if ln.strip()]
            counts.append(f"{label} {len(lines)}")
            parts.append(f"== {label} ({lst}) regex {rx!r}: {len(lines)} match(es), exit {r.returncode}\n" + r.stdout + r.stderr)
        out.write_text("\n".join(parts), encoding="utf-8")
        print(f"{name}: " + ", ".join(counts) + f" -> {out}")


if __name__ == "__main__":
    main()
