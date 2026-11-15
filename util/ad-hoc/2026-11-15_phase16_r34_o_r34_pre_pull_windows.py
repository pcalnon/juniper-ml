# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_pre_pull_windows.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34, pre-launch pass (the orchestrator's fork): run the two actor probes, ``r34_pull_actor.py`` and
``r34_window_activity.py``, once per window of a list, so that every HEAD move of a primary since round 33's last
recorded pull (2026-11-09 14:19:32Z) that pulls or merges ``main`` is probed the same way. For each window it writes
``tmp/phase16-round34/orch/pass_facts/r34_pull_actor_<label>.txt`` (the wide window) and
``…/r34_window_activity_<label>.txt`` (the tight one), and prints one line: the label, the pull-actor probe's hit
count, the tight window's total tool calls and the transcripts with any call in it. It reads transcripts only through
those two tools, which print no prompt text. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/o/r34_pre_pull_windows.py <windows file>
The windows file holds one window per line: ``label wide_start wide_end tight_start tight_end`` (ISO times ending in
``Z``); blank lines and lines opening with ``#`` are skipped.
"""

import subprocess  # nosec B404 - runs the round's own probes with fixed argv
import sys
from pathlib import Path

O = Path("tmp/phase16-round34/o")
F = Path("tmp/phase16-round34/orch/pass_facts")


def run(tool, start, end, out):
    r = subprocess.run([sys.executable, "-B", str(O / tool), start, end], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    (F / out).write_text(r.stdout + r.stderr, encoding="utf-8")
    return r.stdout.splitlines()


def main():
    rows = [ln.split() for ln in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.startswith("#")]
    for label, wide_a, wide_b, tight_a, tight_b in rows:
        actor = run("r34_pull_actor.py", wide_a, wide_b, f"r34_pull_actor_{label}.txt")
        hits = next((ln for ln in actor if ln.startswith("hits:")), "hits: ?")
        activity = run("r34_window_activity.py", tight_a, tight_b, f"r34_window_activity_{label}.txt")
        total = next((ln for ln in activity if ln.startswith("total tool calls")), "total ?")
        busy = [ln.split(": tool calls in window")[0].rsplit("/", 1)[-1] + ln.split(": tool calls in window")[1][:40] for ln in activity if ": tool calls in window " in ln and ": tool calls in window 0 " not in ln]
        print(f"{label}: wide {wide_a}..{wide_b} {hits}; tight {tight_a}..{tight_b} {total}; busy {busy}")


if __name__ == "__main__":
    main()
