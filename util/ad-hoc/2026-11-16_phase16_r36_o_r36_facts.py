# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_facts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""A round's facts since its freeze, read in one run so that each re-read (before a round's launch, and right before
a pass's final build) takes every fact at one time: the UTC time; juniper-ml ``main`` and the four sibling
``main``s by ``gh api``; #2360's and #2498's state; 2026-11-06's to 2026-11-18's HEAD and ``origin/main`` reflogs of the primaries (read as
files by ``r36_head_reflogs.py``); ``main``'s overlap with the branch and #2360's counts against ``main``; the open PRs'
paths and those sharing a path with #2360; and the legs' and the trio's listeners. Every output goes to
``tmp/phase16-round36/orch/pass_facts/`` with the given suffix; a summary is printed. Usage, from the juniper-ml
worktree root:
    python3 -B tmp/phase16-round36/o/r36_facts.py <suffix>
"""

import datetime
import subprocess  # nosec B404 - runs gh, ss and the round's own tools with fixed argv
import sys
from pathlib import Path

O = Path("tmp/phase16-round36/o")
F = Path("tmp/phase16-round36/orch/pass_facts")


def run(argv, out=None):
    r = subprocess.run(argv, capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    if out:
        (F / out).write_text(r.stdout + r.stderr, encoding="utf-8")
    return r.stdout.strip()


def main():
    sfx = sys.argv[1]
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    print(f"time {now}")
    for repo in ("juniper-ml", "juniper-canopy", "juniper-cascor", "juniper-data", "juniper-cascor-client"):
        print(f"main {repo}: " + run(["gh", "api", f"repos/pcalnon/{repo}/commits/main", "--jq", '.sha[0:8]+" "+.commit.committer.date']))
    for pr in ("2360", "2498"):
        print(f"#{pr}: " + run(["gh", "pr", "view", pr, "--repo", "pcalnon/juniper-ml", "--json", "state,mergeStateStatus,headRefOid,autoMergeRequest,mergedAt", "--jq", '"\\(.state) \\(.mergeStateStatus) \\(.headRefOid[0:8]) armed=\\(.autoMergeRequest != null) merged=\\(.mergedAt)"']))
    dates = ["2026-11-06", "2026-11-07", "2026-11-08", "2026-11-09", "2026-11-10", "2026-11-11", "2026-11-12", "2026-11-13", "2026-11-14", "2026-11-15", "2026-11-16", "2026-11-17", "2026-11-18"]
    run([sys.executable, "-B", str(O / "r36_head_reflogs.py"), *dates], f"reflogs_head_{sfx}.txt")
    run([sys.executable, "-B", str(O / "r36_head_reflogs.py"), *dates, "--ref", "refs/remotes/origin/main"], f"reflogs_origin_{sfx}.txt")
    for name in (f"reflogs_head_{sfx}.txt", f"reflogs_origin_{sfx}.txt"):
        lines = (F / name).read_text(encoding="utf-8").splitlines()[1:]
        print(f"{name}: {len(lines)} entries today; last: {lines[-1][:100] if lines else '-'}")
    print(run([sys.executable, "-B", str(O / "r36_main_overlap.py"), "f694a450", "origin/main"], f"r36_main_overlap_{sfx}.txt").splitlines()[-2:])
    print(run([sys.executable, "-B", str(O / "r36_count_2360_vs_main.py"), "0b256139", "origin/main"], f"r36_count_2360_{sfx}.txt").splitlines()[:1])
    run([sys.executable, "-B", str(O / "r36_open_pr_paths.py"), str(F / f"r36_open_pr_paths_bypr_{sfx}.txt"), str(F / f"r36_open_pr_paths_{sfx}.txt")], f"r36_open_pr_stdout_{sfx}.txt")
    print((F / f"r36_open_pr_stdout_{sfx}.txt").read_text(encoding="utf-8").splitlines()[-1])
    print(run([sys.executable, "-B", str(O / "r36_2360_shared.py"), str(F / f"r36_open_pr_paths_bypr_{sfx}.txt"), str(F / f"r36_2360_shared_{sfx}.txt")], f"r36_2360_shared_stdout_{sfx}.txt").splitlines()[-2:])
    ss = run(["ss", "-ltnpH"]).splitlines()
    ports = [ln.split()[3] for ln in ss if any(ln.split()[3].endswith(f":{p}") for p in (8051, 8052, 8053, 8058, 8059, 8101, 8202))]
    print(f"listeners: {sorted(ports)}")
    (F / f"r36_listeners_{sfx}.txt").write_text("\n".join(ln for ln in ss if any(f":{p} " in ln for p in (8051, 8052, 8053, 8058, 8059, 8101, 8202))) + "\n", encoding="utf-8")
    # The legs' guards are pid files under the experiment root (h1025 item 29); each must hold its listener's pid.
    state = Path.home() / ".local/state/juniper-experiments"
    for port in (8052, 8053, 8058, 8059):
        guard = state / "e2e-legs-2026-10-10" / f"canopy-{port}.pid"
        pid = guard.read_text(encoding="utf-8").strip() if guard.exists() else "(none)"
        listener = [ln for ln in ss if ln.split()[3].endswith(f":{port}")]
        print(f"leg {port}: guard pid {pid}; listener pid matches: {bool(listener) and f'pid={pid},' in listener[0]}")
    trio = sorted(p.name for p in (state / "e2e-trio-2026-09-22").iterdir())
    print(f"trio guard directory: {trio if trio else 'empty'}")


if __name__ == "__main__":
    main()
