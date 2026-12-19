# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'banner_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Check the seven banners round 31 wrote or changed (Lane 16P-R32A item 3).

Usage: python3 -B banner_check.py <frozen tree> <archived r31 spec builder> <writer-version dir>

For each banner: its line range, widest line, whether every banner line starts with exactly "> " (one space), whether
the builder's ``wrap()`` at 117 with "> " prefixes reproduces the banner from its joined text, what follows it (a
blank line, then **Written**), and, for the two handoffs new to the tree, whether the frozen file equals its writer's
version with only the banner block and one blank line inserted after line 2.
"""

import importlib.util
import re
import sys
from pathlib import Path

D = "prompts/thread-handoff_automated-prompts"
FILES = {
    "r25f": "HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md",
    "r28rp": "HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md",
    "r29rp": "HANDOFF_2026-11-06_canopy-phase16-round29-reports-in-pass-next.md",
    "r29f": "HANDOFF_2026-11-07_canopy-phase16-round29-frozen-round30-next.md",
    "r30rp": "HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md",
    "r30f": "HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md",
    "r31rp": "HANDOFF_2026-11-08_canopy-phase16-round31-reports-in-pass-next.md",
}
WRITERS = {"r30f": "r30f_writer_version.md", "r31rp": "r31rp_writer_version.md"}


def load(path):
    spec = importlib.util.spec_from_file_location("b31", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    tree, builder, wdir = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    b = load(builder)
    for key, name in FILES.items():
        lines = (tree / D / name).read_text(encoding="utf-8").split("\n")
        start = next(i for i, ln in enumerate(lines) if ln.startswith("> **SUPERSEDED**"))
        end = start
        while end + 1 < len(lines) and lines[end + 1].startswith(">"):
            end += 1
        block = lines[start : end + 1]
        one_space = all(ln.startswith("> ") and not ln.startswith(">  ") for ln in block)
        text = re.sub(r"\s+", " ", " ".join(ln[2:] for ln in block)).strip()
        rewrapped = b.wrap(text, 117, "> ", "> ")
        same = rewrapped == block
        after = lines[end + 1 : end + 3]
        widest = max(len(ln) for ln in block)
        odd = [start + 1 + i for i, ln in enumerate(block) if ln.count("`") % 2]
        print(f"{key:6s} banner lines {start + 1}-{end + 1} ({len(block)}), widest {widest}, one space after '>': {one_space}, rewraps at 117: {same}, odd-backtick lines {odd}")
        if not same:
            for i, (x, y) in enumerate(zip(block, rewrapped)):
                if x != y:
                    print(f"   first difference at banner line {i + 1} (file line {start + 1 + i}):\n     frozen : {x!r}\n     rewrap : {y!r}")
                    break
            if len(block) != len(rewrapped):
                print(f"   lengths: frozen {len(block)}, rewrap {len(rewrapped)}")
        print(f"       before banner: {lines[start - 1]!r}; after banner: {after[0]!r} then {after[1][:40]!r}")
        if key in WRITERS:
            w = (wdir / WRITERS[key]).read_text(encoding="utf-8").split("\n")
            rebuilt = w[: start] + block + [""] + w[start:]
            print(f"       frozen == writer's version with banner + one blank inserted at line {start + 1}: {rebuilt == lines}; writer lines {len(w)}, frozen lines {len(lines)}")


if __name__ == "__main__":
    main()
