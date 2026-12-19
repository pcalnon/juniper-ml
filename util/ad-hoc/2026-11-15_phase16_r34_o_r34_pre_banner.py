# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_pre_banner.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34's pre-launch pass (orchestrator): fill and wrap the SUPERSEDED banner of round 34's relaunch handoff and
write the bannered file, which goes to ``main`` by a PR of its own.

That handoff, ``HANDOFF_2026-11-12_canopy-phase16-round33-frozen-round34-relaunch-next.md``, is on ``main``
(juniper-ml#2543) and stays out of this branch, so nothing is inserted in the tree: the banner goes into a copy of
``main``'s bytes. Round 33's ``r33_banners.py`` with its handoff, its paths and its output changed to that.
``orch/r34_pre_banner_src.txt`` (one paragraph) is filled from ``KEY=value`` arguments (every ``@@KEY@@`` in it must
be given, and every key given must occur in it) into ``orch/r34_pre_banner_filled.txt``; wrapped by the spec
builder's own ``wrap()`` at 117 with ``> `` before every line, retried 1 to 10 characters narrower while a
continuation line would open a block (the builder's ``opens()``), into ``orch/r34_pre_banner_q.txt``; and, unless
``--check`` is given, written with the handoff around it to ``orch/r34_pre_relaunch_handoff_bannered.md``: the kept
copy with only the banner and one blank line inserted at line 3, after its title and the blank line below it.

The kept copy is the worktree's former untracked copy, moved to ``orch/`` under its own name. It must hold the bytes
``origin/main`` holds at that path (``git hash-object`` against ``git rev-parse origin/main:<path>``, so fetch
first), its line 2 must be blank, and a line 3 that already begins ``> **SUPERSEDED**`` is refused.
Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/o/r34_pre_banner.py [--check] KEY=value [KEY=value ...]
"""

import importlib.util
import re
import subprocess  # nosec B404 - two fixed git commands that read object ids
import sys
from pathlib import Path

ORCH = Path("tmp/phase16-round34/orch")
NAME = "HANDOFF_2026-11-12_canopy-phase16-round33-frozen-round34-relaunch-next.md"
REPO_PATH = f"prompts/thread-handoff_automated-prompts/{NAME}"
KEPT = ORCH / NAME
OUT = ORCH / "r34_pre_relaunch_handoff_bannered.md"
WIDTH = 117

spec = importlib.util.spec_from_file_location("b33", Path("tmp/phase16-round34/o/r34_spec_build.py"))
b33 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b33)


def wrap(text):
    for w in range(WIDTH, WIDTH - 11, -1):
        out = b33.wrap(text, w, "> ", "> ")
        if not any(b33.opens(ln[2:], "> ") for ln in out[1:]):
            return w, out
    sys.exit(f"no width from {WIDTH} down to {WIDTH - 10} wraps without opening a block")


def git(*argv):
    r = subprocess.run(["git", *argv], capture_output=True, text=True, check=False)  # nosec B603 B607 - fixed argv, no shell
    if r.returncode:
        sys.exit(f"git {' '.join(argv)}: {r.stderr.strip()}")
    return r.stdout.strip()


def main():
    args = [a for a in sys.argv[1:] if a != "--check"]
    check = "--check" in sys.argv[1:]
    values = dict(a.split("=", 1) for a in args)
    src = (ORCH / "r34_pre_banner_src.txt").read_text(encoding="utf-8")
    used = set()
    for k, v in values.items():
        if f"@@{k}@@" in src:
            used.add(k)
            src = src.replace(f"@@{k}@@", v)
    left = sorted(set(t for t in src.split("@@")[1::2] if t.isupper() and f"@@{t}@@" in src))
    if left:
        sys.exit(f"unfilled: {left}")
    unused = sorted(set(values) - used)
    if unused:
        sys.exit(f"keys not in the banner: {unused}")
    text = re.sub(r"\s+", " ", src).strip()
    width, lines = wrap(text)
    mine, mains = git("hash-object", str(KEPT)), git("rev-parse", f"origin/main:{REPO_PATH}")
    if mine != mains:
        sys.exit(f"{KEPT} is blob {mine[:8]}, origin/main holds {mains[:8]} at {REPO_PATH}")
    rows = KEPT.read_text(encoding="utf-8").split("\n")
    if rows[2].startswith("> **SUPERSEDED**"):
        sys.exit(f"{KEPT} already carries a banner at line 3")
    if rows[1] != "":
        sys.exit(f"{KEPT}'s line 2 is not blank")
    print(f"banner: {len(lines)} lines at width {width}, widest {max(map(len, lines))}, last {len(lines[-1])}; the kept copy is origin/main's blob {mains[:8]}")
    (ORCH / "r34_pre_banner_filled.txt").write_text(text + "\n", encoding="utf-8")
    (ORCH / "r34_pre_banner_q.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    if not check:
        OUT.write_text("\n".join(rows[:2] + lines + [""] + rows[2:]), encoding="utf-8")
        print(f"bannered file written: {OUT}")


if __name__ == "__main__":
    main()
