# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_pre_pull_windows.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34, pre-launch pass (the orchestrator's fork): run the two actor probes, ``r36_pull_actor.py`` and
``r36_window_activity.py``, once per window of a list, so that every HEAD move of a primary since round 33's last
recorded pull (2026-11-09 14:19:32Z) that pulls or merges ``main`` is probed the same way. For each window it writes
``tmp/phase16-round36/orch/pass_facts/r36_pull_actor_<label>.txt`` (the wide window) and
``…/r36_window_activity_<label>.txt`` (the tight one), and prints one line: the label, the pull-actor probe's hit
count, the tight window's total tool calls and the transcripts with any call in it. It reads transcripts only through
those two tools, which print no prompt text. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/o/r36_pre_pull_windows.py <windows file>
The windows file holds one window per line: ``label wide_start wide_end tight_start tight_end`` (ISO times ending in
``Z``); blank lines and lines opening with ``#`` are skipped.
"""

import subprocess  # nosec B404 - runs the round's own probes with fixed argv
import sys
from pathlib import Path

O = Path("tmp/phase16-round36/o")
F = Path("tmp/phase16-round36/orch/pass_facts")


def run(tool, start, end, out):
    r = subprocess.run([sys.executable, "-B", str(O / tool), start, end], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    (F / out).write_text(r.stdout + r.stderr, encoding="utf-8")
    return r.stdout.splitlines()


def main():
    rows = [ln.split() for ln in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.startswith("#")]
    for label, wide_a, wide_b, tight_a, tight_b in rows:
        actor = run("r36_pull_actor.py", wide_a, wide_b, f"r36_pull_actor_{label}.txt")
        hits = next((ln for ln in actor if ln.startswith("hits:")), "hits: ?")
        activity = run("r36_window_activity.py", tight_a, tight_b, f"r36_window_activity_{label}.txt")
        total = next((ln for ln in activity if ln.startswith("total tool calls")), "total ?")
        busy = [ln.split(": tool calls in window")[0].rsplit("/", 1)[-1] + ln.split(": tool calls in window")[1][:40] for ln in activity if ": tool calls in window " in ln and ": tool calls in window 0 " not in ln]
        print(f"{label}: wide {wide_a}..{wide_b} {hits}; tight {tight_a}..{tight_b} {total}; busy {busy}")


if __name__ == "__main__":
    main()
