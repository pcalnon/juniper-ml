# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_banners.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34 (orchestrator): fill, wrap and insert the SUPERSEDED banners of the two handoffs round 34's pass supersedes
that the tree does not yet hold: the handoff of round 34's pre-launch freeze and relaunch
(``HANDOFF_2026-11-13_canopy-phase16-round34-prelaunch-frozen-relaunched-reports-next.md``, ``h1113``) and the round-34
reports-in handoff (``HANDOFF_2026-11-15_canopy-phase16-round34-reports-in-pass-next.md``, ``h1115``). Round 33's
``r33_banners.py`` with its one handoff replaced by these two, as round 32's ``r32_banners.py`` took two, its names
moved to round 34, and its test for an unfilled ``@@NAME@@`` made a pattern (Lane 16P-R34A's NIT 21), written whole by
the session that writes round 34's pass; its copied form, ``tmp/phase16-round34/orch/pre_hand/r34_banners.py.txt``,
names a handoff that does not exist, the copy tool having moved ``round33`` to ``round34`` in the round-33 reports-in
handoff's name. No banner file is written by an inline command. Each ``orch/banner_<key>_src.txt`` (one paragraph) is
filled from ``KEY=value`` arguments (every ``@@KEY@@`` in a source must be given, and every key given must occur in at
least one) into ``orch/banner_<key>_filled.txt``; wrapped by the spec builder's own ``wrap()`` at 117 with ``> ``
before every line, retried 1 to 10 characters narrower while a continuation line would open a block (the builder's
``opens()``), into ``orch/banner_<key>_q.txt``; and, unless ``--check`` is given, inserted into its handoff after the
title and the blank line below it, followed by one blank line, so that each file is its writer's version with only
the banner and one blank line inserted at line 3. A handoff whose line 3 already begins ``> **SUPERSEDED**`` is
refused. Each pre-banner copy must already be kept as ``orch/<key>_before_banner.md`` and equal its file, or nothing
is written. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/o/r34_banners.py [--check] KEY=value [KEY=value ...]
"""

import importlib.util
import re
import sys
from pathlib import Path

ORCH = Path("tmp/phase16-round34/orch")
D = Path("prompts/thread-handoff_automated-prompts")
HANDOFFS = {
    "h1113": D / "HANDOFF_2026-11-13_canopy-phase16-round34-prelaunch-frozen-relaunched-reports-next.md",
    "h1115": D / "HANDOFF_2026-11-15_canopy-phase16-round34-reports-in-pass-next.md",
}
WIDTH = 117
# Every unfilled name, whatever stands before it (Lane 16P-R34A's NIT 21).
PLACEHOLDER = re.compile(r"@@([A-Z][A-Z0-9_]*)@@")

spec = importlib.util.spec_from_file_location("b34", Path("tmp/phase16-round34/o/r34_spec_build.py"))
b34 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b34)


def wrap(text):
    for w in range(WIDTH, WIDTH - 11, -1):
        out = b34.wrap(text, w, "> ", "> ")
        if not any(b34.opens(ln[2:], "> ") for ln in out[1:]):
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
        left = sorted(set(PLACEHOLDER.findall(src)))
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
        sys.exit(f"keys in no banner: {unused}")
    for key, (path, text, _w, lines, new) in plans.items():
        (ORCH / f"banner_{key}_filled.txt").write_text(text + "\n", encoding="utf-8")
        (ORCH / f"banner_{key}_q.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        if not check:
            path.write_text(new, encoding="utf-8")
            print(f"{key}: banner inserted at line 3 of {path}")


if __name__ == "__main__":
    main()
