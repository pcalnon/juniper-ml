# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_ft_banner_trial.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 36's tools fork (session 5c37c94e): try ``o/r36_banners.py`` on scratch copies only, as round 35's tools fork
tried its banner tool (``orch/fork_tools/banner_trial/``), before the drafting fork's banner sources exist. The tool is
loaded as a module and its ``ORCH`` and ``HANDOFFS`` are pointed at ``tmp/phase16-round36/orch/fork_tools/banner_trial/``,
which holds a copy of each pre-banner handoff (as the handoff and as its kept copy) and a trial source per key using
round 35's three keys (FINALMAIN, FINALT, NPR). It runs the tool's ``--check`` and then its insert on the scratch copies,
and checks: each scratch handoff is the pre-banner copy with only the banner and one blank line inserted at line 3; a
second run refuses (line 3 already a banner); a key in no source is refused; and the two real handoffs still equal
their kept pre-banner copies (sha256). Writes only under ``banner_trial/``. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/orch/fork_tools/ft_banner_trial.py
"""

import hashlib
import importlib.util
import shutil
import sys
from pathlib import Path

ORCH = Path("tmp/phase16-round36/orch")
TRIAL = ORCH / "fork_tools/banner_trial"
TOOL = Path("tmp/phase16-round36/o/r36_banners.py")
SRC = {
    "h1115g": "**SUPERSEDED** trial banner for h1115g: main at @@FINALMAIN@@ read at @@FINALT@@, with @@NPR@@ open PRs. "
    + "word " * 60,
    "h1115s": "**SUPERSEDED** trial banner for h1115s, read at @@FINALT@@. " + "word " * 40,
}
VALUES = ["FINALMAIN=0961e1ab", "FINALT=2026-11-16T08:30:00Z", "NPR=1"]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load():
    spec = importlib.util.spec_from_file_location("r36_banners_trial", TOOL)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.ORCH = TRIAL
    mod.HANDOFFS = {key: TRIAL / f"{key}_handoff.md" for key in mod.HANDOFFS}
    return mod


def run(mod, argv):
    sys.argv = ["r36_banners.py", *argv]
    try:
        mod.main()
    except SystemExit as exc:
        return str(exc)
    return "ok"


def main():
    if TRIAL.exists():
        shutil.rmtree(TRIAL)
    TRIAL.mkdir(parents=True)
    real = {}
    for key in ("h1115g", "h1115s"):
        before = ORCH / f"{key}_before_banner.md"
        shutil.copyfile(before, TRIAL / f"{key}_before_banner.md")
        shutil.copyfile(before, TRIAL / f"{key}_handoff.md")
        (TRIAL / f"banner_{key}_src.txt").write_text(SRC[key] + "\n", encoding="utf-8")
        real[key] = sha(before)
    mod = load()
    fails = 0
    print("check run:", run(mod, ["--check", *VALUES]))
    print("insert run:", run(mod, VALUES))
    for key in ("h1115g", "h1115s"):
        before = (TRIAL / f"{key}_before_banner.md").read_text(encoding="utf-8").split("\n")
        after = (TRIAL / f"{key}_handoff.md").read_text(encoding="utf-8").split("\n")
        q = (TRIAL / f"banner_{key}_q.txt").read_text(encoding="utf-8").rstrip("\n").split("\n")
        same = after == before[:2] + q + [""] + before[2:]
        widest = max(len(ln) for ln in q)
        print(f"{key}: banner {len(q)} lines, widest {widest}; scratch handoff = pre-banner + banner + blank at line 3: {same}")
        fails += (not same) + (widest > 117)
    # A second run refuses: its kept-copy check comes first (the bannered file differs from its kept pre-banner copy).
    snap = {key: (TRIAL / f"{key}_handoff.md").read_bytes() for key in ("h1115g", "h1115s")}
    second = run(load(), VALUES)
    print("second run:", second)
    unchanged = all((TRIAL / f"{key}_handoff.md").read_bytes() == snap[key] for key in snap)
    print(f"second run wrote nothing: {unchanged}")
    fails += ("differs from its kept pre-banner copy" not in second) + (not unchanged)
    # The line-3 check alone: the kept copy made equal to the bannered file, a run must refuse at line 3.
    for key in ("h1115g", "h1115s"):
        shutil.copyfile(TRIAL / f"{key}_handoff.md", TRIAL / f"{key}_before_banner.md")
    third = run(load(), VALUES)
    print("line-3 run:", third)
    fails += "already carries a banner" not in third
    for key in ("h1115g", "h1115s"):
        shutil.copyfile(ORCH / f"{key}_before_banner.md", TRIAL / f"{key}_before_banner.md")
    mod3 = load()
    for key in ("h1115g", "h1115s"):
        shutil.copyfile(TRIAL / f"{key}_before_banner.md", TRIAL / f"{key}_handoff.md")
    extra = run(mod3, [*VALUES, "NOTAKEY=x"])
    print("key in no source:", extra)
    fails += "keys in no banner" not in extra
    for key, p in (("h1115g", "HANDOFF_2026-11-15_canopy-phase16-round35-frozen-round36-next.md"), ("h1115s", "HANDOFF_2026-11-15_canopy-phase16-round36-prelaunch-frozen-reports-in-archive-next.md")):
        now = sha(Path("prompts/thread-handoff_automated-prompts") / p)
        ok = now == real[key]
        print(f"real {key} unchanged (sha256 {now[:8]}…): {ok}")
        fails += not ok
    print("PASS" if not fails else f"FAIL: {fails}")


if __name__ == "__main__":
    main()
