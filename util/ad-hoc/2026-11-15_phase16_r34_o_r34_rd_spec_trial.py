# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_rd_spec_trial.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34's fork: concatenate the named spec sources (default: the three of ``orch/``) into
``fork_rd/spec_src_<tag>.txt`` and run the round's builder on it with the eight file constants of
``orch/template_mid_consts.txt``, writing ``fork_rd/spec_<tag>.txt`` and keeping its stdout as
``fork_rd/spec_<tag>_stdout.txt``; prints the stdout's WARNING lines and its last line. Placeholders (``@@KEY@@``)
are left in the sources: the builder copies them as text. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/orch/fork_rd/rd_spec_trial.py <tag> [source ...]
"""

import re
import subprocess  # nosec B404 - runs the round's builder with fixed argv
import sys
from pathlib import Path

ORCH = Path("tmp/phase16-round34/orch")
D = ORCH / "fork_rd"
BUILDER = "tmp/phase16-round34/o/r34_spec_build.py"


def main():
    tag = sys.argv[1]
    srcs = sys.argv[2:] or [str(ORCH / n) for n in ("r34_src_h1025.txt", "r34_src_ledger.txt", "r34_src_rest.txt")]
    text = "".join(Path(s).read_text(encoding="utf-8") for s in srcs)
    (D / f"spec_src_{tag}.txt").write_text(text, encoding="utf-8")
    consts = re.findall(r'^([A-Z_0-9]+) = "([^"]+)"', (ORCH / "template_mid_consts.txt").read_text(encoding="utf-8"), re.M)
    argv = [sys.executable, "-B", BUILDER, str(D / f"spec_src_{tag}.txt"), str(D / f"spec_{tag}.txt")] + [f"{c}={p}" for c, p in consts]
    r = subprocess.run(argv, capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    (D / f"spec_{tag}_stdout.txt").write_text(r.stdout + r.stderr, encoding="utf-8")
    for ln in (r.stdout + r.stderr).splitlines():
        if "WARNING" in ln or "occurs" in ln or "not prefixed" in ln or "unique" in ln or "no width" in ln:
            print(ln[:300])
    print(f"exit {r.returncode}; last: {(r.stdout + r.stderr).strip().splitlines()[-1][:300] if (r.stdout + r.stderr).strip() else ''}")


if __name__ == "__main__":
    main()
