# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r35_ft_banner_trial.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Tools fork of session 74ae8526 (round 35's pass): try ``o/r35_banners.py`` before its sources exist, on scratch
copies only. Builds ``orch/fork_tools/banner_trial/`` holding copies of the two handoffs' kept pre-banner copies (as
the handoffs and as their ``<key>_before_banner.md``) and one synthetic source per handoff with a ``@@FINALT@@``
key, loads the banner tool with its ``ORCH`` and ``HANDOFFS`` pointed there, and runs its ``main()`` three ways: with
``--check`` (nothing inserted), with a key no source holds (refused), and for real into the trial copies; then
checks each trial handoff is its pre-banner copy with the banner and one blank line inserted at line 3, and that a
second run is refused. Touches no file outside ``orch/fork_tools/banner_trial/``. Usage, from the juniper-ml
worktree root:
    python3 -B tmp/phase16-round35/orch/fork_tools/ft_banner_trial.py
"""

import importlib.util
import shutil
import sys
from pathlib import Path

ORCH = Path("tmp/phase16-round35/orch")
TRIAL = ORCH / "fork_tools/banner_trial"
NAMES = {
    "h1115f": "HANDOFF_2026-11-15_canopy-phase16-round34-frozen-round35-next.md",
    "h1115r": "HANDOFF_2026-11-15_canopy-phase16-round35-prelaunch-frozen-reports-in-archive-next.md",
}
SRC = ("**SUPERSEDED** (trial text, never inserted into a tracked file): this banner's source is a stand-in written by "
       "the tools fork, read at @@FINALT@@, to try the banner tool's fill, wrap and insert on scratch copies; the real "
       "sources are the drafting fork's.\n")

if TRIAL.exists():
    shutil.rmtree(TRIAL)
(TRIAL / "orch").mkdir(parents=True)
(TRIAL / "handoffs").mkdir()
for key, name in NAMES.items():
    shutil.copyfile(ORCH / f"{key}_before_banner.md", TRIAL / "handoffs" / name)
    shutil.copyfile(ORCH / f"{key}_before_banner.md", TRIAL / "orch" / f"{key}_before_banner.md")
    (TRIAL / "orch" / f"banner_{key}_src.txt").write_text(SRC, encoding="utf-8")

spec = importlib.util.spec_from_file_location("bn35", Path("tmp/phase16-round35/o/r35_banners.py"))
bn = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bn)
real_handoffs = dict(bn.HANDOFFS)
assert {k: p.name for k, p in real_handoffs.items()} == NAMES, "the tool's handoffs are not the two named here"
bn.ORCH = TRIAL / "orch"
bn.HANDOFFS = {k: TRIAL / "handoffs" / n for k, n in NAMES.items()}


def run(argv):
    sys.argv = ["r35_banners.py", *argv]
    try:
        bn.main()
        return 0
    except SystemExit as exc:
        print(f"   exit: {exc}")
        return 1


print("1. --check:")
rc1 = run(["--check", "FINALT=2026-11-15T12:00:00Z"])
untouched = all((TRIAL / "handoffs" / n).read_bytes() == (ORCH / f"{k}_before_banner.md").read_bytes() for k, n in NAMES.items())
print(f"   exit {rc1}; trial handoffs untouched: {untouched}")
print("2. a key no source holds:")
rc2 = run(["--check", "FINALT=x", "NOSUCHKEY=y"])
print(f"   exit {rc2} (expected 1)")
print("3. for real, into the trial copies:")
rc3 = run(["FINALT=2026-11-15T12:00:00Z"])
ok = True
for key, name in NAMES.items():
    before = (ORCH / f"{key}_before_banner.md").read_text(encoding="utf-8").split("\n")
    q = (TRIAL / "orch" / f"banner_{key}_q.txt").read_text(encoding="utf-8").rstrip("\n").split("\n")
    after = (TRIAL / "handoffs" / name).read_text(encoding="utf-8").split("\n")
    same = after == before[:2] + q + [""] + before[2:]
    ok = ok and same
    print(f"   {key}: banner of {len(q)} lines inserted at line 3, the rest the pre-banner copy's: {same}")
print(f"   exit {rc3}; all as expected: {ok}")
print("4. a second run:")
rc4 = run(["FINALT=2026-11-15T12:00:00Z"])
print(f"   exit {rc4} (expected 1: the pre-banner copy no longer equals the file)")
print("PASS" if (rc1, rc2, rc3, rc4) == (0, 1, 0, 1) and untouched and ok else "FAIL")
