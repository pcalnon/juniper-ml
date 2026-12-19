# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r35_rd_sweep_bytes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35's pass (drafting fork of session 74ae8526): check, byte for byte, what round 34's kept ask-sweep runs hold
(Lane 16P-R35B's MINOR 1): the ten-keyword relaunch run against its relaunch0 and pre2 runs, and the unfiltered
relaunch run against its relaunch0 run and against pre2's bytes as a prefix, with the calls that follow that prefix
named by their header lines (time, session, line). Prints no question or answer text. Read-only. Usage, from the
juniper-ml worktree root:
    python3 -B tmp/phase16-round35/orch/fork_rd/rd_sweep_bytes.py
"""

from pathlib import Path

PF = Path("tmp/phase16-round34/orch/pass_facts")


def read(name):
    return (PF / name).read_bytes()


ten_rl, ten_rl0, ten_pre2 = read("r34_ask_sweep_relaunch.txt"), read("r34_ask_sweep_relaunch0.txt"), read("r34_ask_sweep_pre2.txt")
all_rl, all_rl0, all_pre2 = read("r34_ask_sweep_all_1107_relaunch.txt"), read("r34_ask_sweep_all_1107_relaunch0.txt"), read("r34_ask_sweep_all_1107_pre2.txt")
print(f"ten-keyword: relaunch == relaunch0: {ten_rl == ten_rl0}; relaunch == pre2: {ten_rl == ten_pre2}; {len(ten_rl)} bytes")
print(f"unfiltered: relaunch == relaunch0: {all_rl == all_rl0}; pre2 is a prefix of relaunch: {all_rl.startswith(all_pre2)}; {len(all_pre2)} + {len(all_rl) - len(all_pre2)} bytes")
tail = all_rl[len(all_pre2):].decode("utf-8")
heads = [ln for ln in tail.split("\n") if ln.startswith("=== ")]
print(f"headers after the prefix: {len(heads)}")
for h in heads:
    print("  " + h)
for name in ("r34_ask_sweep_pre2.txt", "r34_ask_sweep_relaunch.txt", "r34_ask_sweep_all_1107_pre2.txt", "r34_ask_sweep_all_1107_relaunch.txt"):
    text = read(name).decode("utf-8")
    print(f"{name}: {sum(1 for ln in text.split(chr(10)) if ln.startswith('=== '))} calls")
