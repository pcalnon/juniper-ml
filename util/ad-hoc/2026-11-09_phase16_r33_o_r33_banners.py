# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_banners.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 33 (orchestrator): fill, wrap and insert the SUPERSEDED banner of the one handoff round 33's pass supersedes
that the tree does not yet hold, the round-33 reports-in handoff (``r33rp``); round 33 ran in the session that froze
round 32's pass, so no frozen handoff came between them. Round 32's ``r32_banners.py`` with its two handoffs cut to
that one and its names moved to round 33 (its copied form is ``tmp/phase16-round33/orch/pre_hand/r33_banners.py.txt``),
so that no banner file is written by an inline command. ``orch/banner_r33rp_src.txt`` (one paragraph) is filled from
``KEY=value`` arguments (every ``@@KEY@@`` in it must be given, and every key given must occur in it) into
``orch/banner_r33rp_filled.txt``; wrapped by the spec builder's own ``wrap()`` at 117 with ``> `` before every line,
retried 1 to 10 characters narrower while a continuation line would open a block (the builder's ``opens()``), into
``orch/banner_r33rp_q.txt``; and, unless ``--check`` is given, inserted into the handoff after its title and the
blank line below it, followed by one blank line, so that the file is its writer's version with only the banner and
one blank line inserted at line 3. A handoff whose line 3 already begins ``> **SUPERSEDED**`` is refused. Its
pre-banner copy must already be kept as ``orch/r33rp_before_banner.md`` and equal the file, or nothing is written.
Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round33/o/r33_banners.py [--check] KEY=value [KEY=value ...]
"""

import importlib.util
import re
import sys
from pathlib import Path

ORCH = Path("tmp/phase16-round33/orch")
D = Path("prompts/thread-handoff_automated-prompts")
HANDOFFS = {
    "r33rp": D / "HANDOFF_2026-11-09_canopy-phase16-round33-reports-in-pass-next.md",
}
WIDTH = 117

spec = importlib.util.spec_from_file_location("b33", Path("tmp/phase16-round33/o/r33_spec_build.py"))
b33 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b33)


def wrap(text):
    for w in range(WIDTH, WIDTH - 11, -1):
        out = b33.wrap(text, w, "> ", "> ")
        if not any(b33.opens(ln[2:], "> ") for ln in out[1:]):
            return w, out
    sys.exit(f"no width from {WIDTH} down to {WIDTH - 10} wraps without opening a block")


def main():
    args = [a for a in sys.argv[1:] if a != "--check"]
    check = "--check" in sys.argv[1:]
    values = dict(a.split("=", 1) for a in args)
    used = set()
    plans = {}
    for key, path in HANDOFFS.items():
        src = (ORCH / f"banner_{key}_src.txt").read_text(encoding="utf-8")
        for k, v in values.items():
            if f"@@{k}@@" in src:
                used.add(k)
                src = src.replace(f"@@{k}@@", v)
        left = sorted(set(t for t in src.split("@@")[1::2] if t.isupper() and f"@@{t}@@" in src))
        if left:
            sys.exit(f"{key}: unfilled: {left}")
        text = re.sub(r"\s+", " ", src).strip()
        width, lines = wrap(text)
        doc = path.read_text(encoding="utf-8")
        kept = (ORCH / f"{key}_before_banner.md").read_text(encoding="utf-8")
        if doc != kept:
            sys.exit(f"{key}: {path} differs from its kept pre-banner copy")
        rows = doc.split("\n")
        if rows[2].startswith("> **SUPERSEDED**"):
            sys.exit(f"{key}: {path} already carries a banner at line 3")
        if rows[1] != "":
            sys.exit(f"{key}: {path}'s line 2 is not blank")
        plans[key] = (path, text, width, lines, "\n".join(rows[:2] + lines + [""] + rows[2:]))
        print(f"{key}: {len(lines)} lines at width {width}, widest {max(map(len, lines))}, last {len(lines[-1])}")
    unused = sorted(set(values) - used)
    if unused:
        sys.exit(f"keys not in the banner: {unused}")
    for key, (path, text, _w, lines, new) in plans.items():
        (ORCH / f"banner_{key}_filled.txt").write_text(text + "\n", encoding="utf-8")
        (ORCH / f"banner_{key}_q.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        if not check:
            path.write_text(new, encoding="utf-8")
            print(f"{key}: banner inserted at line 3 of {path}")


if __name__ == "__main__":
    main()
