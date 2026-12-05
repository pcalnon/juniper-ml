# Archived 2026-11-01: Phase 16 review, round 21, The orchestrator of round 21 (its assembly of the round-21 common brief, its runs of the report and lane archives with their excludes, its re-derivation of round 21's findings at source, of #2360's conflicts with main, the branch's overlap with main and the stopping session's notice, its diff controls, its width gate, and its building of the round-21 pass from a span-safe spec with the builder's q wrap, # test and window ends fixed) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r21_test_builder.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Test round 21's spec builder before use (the round-21 handoff's step 2): on the four banner windows round 20
wrapped with ``>  `` and on h1025's G-TMP window, which round 20's builder wrapped at 109, compare round 20's
builder with round 21's, with no phrase changed. Run from the juniper-ml worktree root:
    python3 tmp/phase16-round21/o/r21_test_builder.py
"""

import importlib.util
from pathlib import Path

D = "prompts/thread-handoff_automated-prompts"
CASES = [
    ("r12f", f"{D}/HANDOFF_2026-10-27_canopy-phase16-round12-frozen-round13-next.md", 11, 12, "q", "q", 117),
    ("r12rp", f"{D}/HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md", 13, 13, "q", "q", 117),
    ("r13f", f"{D}/HANDOFF_2026-10-28_canopy-phase16-round13-frozen-round14-next.md", 15, 15, "q", "q", 117),
    ("r18f", f"{D}/HANDOFF_2026-10-29_canopy-phase16-round18-frozen-round19-next.md", 11, 11, "q", "q", 117),
    ("h1025", f"{D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md", 151, 207, "5", "5", 118),
]
LANE_A_R12F = [
    "> round 13, not 9 of 9. Its verification command reads #2360's `autoMergeRequest` unfiltered, which prints the stored",
    "> request's email address: filter it, as later round handoffs do, with",
]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    new = load("tmp/phase16-round21/o/r21_spec_build.py", "b21")
    old = load("tmp/phase16-round20/o/r20_spec_build.py", "b20")
    for name, path, a, b, f, r, w in CASES:
        lines = Path(path).read_text(encoding="utf-8").split("\n")
        first, rest = new.prefix(f), new.prefix(r)
        end, out = new.grow(lines, a, b, first, rest, w, [], len(lines))
        old_text = lines[a - 1:end]
        doubled = [i for i, ln in enumerate(out, a) if ln.startswith(">  ")]
        print(f"== {name} {a}-{end} (asked {b}): {len(old_text)} -> {len(out)} lines, widest {max(map(len, out))}, last {len(out[-1])}, '>  ' lines {doubled}")
        same_words = " ".join(" ".join(old_text).replace(">", " ").split()) == " ".join(" ".join(out).replace(">", " ").split())
        print(f"   words unchanged: {same_words}")
        short = [(i, len(ln)) for i, ln in enumerate(out[:-1], a) if len(ln) < 0.8 * w]
        print(f"   short non-last lines: {short}")
        if name == "r12f":
            print(f"   first two lines equal Lane 16P-R21A's MINOR 1 fix: {out[:2] == LANE_A_R12F}")
        if name == "h1025":
            try:
                end20, out20 = old.grow(lines, a, b, first, rest, w, [], len(lines))
                print(f"   round 20's builder: {a}-{end20}, {len(out20)} lines, widest {max(map(len, out20))}")
            except SystemExit as exc:
                print(f"   round 20's builder: {exc}")
            print(f"   lines opening with '#': {[ln.strip()[:12] for ln in out if ln.strip().startswith('#')]}")
        for ln in out[:3]:
            print(f"   | {ln}")


if __name__ == "__main__":
    main()
