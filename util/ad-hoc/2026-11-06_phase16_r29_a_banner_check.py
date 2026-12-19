#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'banner_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Check r28rp's banner: the archived wrap_q (blockquote mode, width 117) of banner_r28rp.txt against banner_r28rp_q.txt;
r28rp at 2c433c1b against its writer's version with only the banner and one blank line inserted; each banner line's
prefix, width and greedy tightness; and the first placement's texts against the second's. Then the same rule (one
blockquote paragraph at 117, '> ' prefix, greedy) on the four banners the pass changed, at 2c433c1b.
"""
import importlib.util
import subprocess  # nosec B404
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WT = HERE.parents[2]
ORCH = WT / "tmp/phase16-round28/orch"
WRAPQ = HERE / "build/tmp/phase16-round28/o/r28_wrap_q.py"
spec = importlib.util.spec_from_file_location("b28", HERE / "build/tmp/phase16-round28/o/r28_spec_build.py")
b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)
r = subprocess.run([sys.executable, "-B", str(WRAPQ), str(ORCH / "banner_r28rp.txt"), "117"], capture_output=True, text=True, check=False)  # nosec B603
kept_q = (ORCH / "banner_r28rp_q.txt").read_text(encoding="utf-8")
print("wrap_q(banner_r28rp.txt, 117) == banner_r28rp_q.txt:", r.stdout == kept_q, "|", r.stderr.strip())
D = "prompts/thread-handoff_automated-prompts/"
final = (HERE / "ref2c43" / D / "HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md").read_text(encoding="utf-8")
writer = (ORCH / "r28rp_before_banner.md").read_text(encoding="utf-8")
wl, fl = writer.split("\n"), final.split("\n")
qlines = kept_q.rstrip("\n").split("\n")
rebuilt = wl[:2] + qlines + [""] + wl[2:]
print("r28rp == writer's lines[:2] + banner + blank + writer's lines[2:]:", rebuilt == fl, f"(writer {len(wl)} lines, final {len(fl)})")
first_q = (ORCH / "banner_first/banner_r28rp_q.txt").read_text(encoding="utf-8")
first_repl = (ORCH / "banner_first/banner_r28rp_repl.txt").read_text(encoding="utf-8")
print("first placement: _repl == '\\n' + _q:", first_repl == "\n" + first_q, "| orch/_repl == banner_first/_repl:",
      (ORCH / "banner_r28rp_repl.txt").read_text(encoding="utf-8") == first_repl)


def check_banner(lines, label):
    # banner = the lines from 3 that start with '>'
    bl = []
    for ln in lines[2:]:
        if not ln.startswith(">"):
            break
        bl.append(ln)
    bad = [i for i, ln in enumerate(bl) if not ln.startswith("> ") or ln.startswith(">  ")]
    over = [(i + 3, len(ln)) for i, ln in enumerate(bl) if len(ln) > 117]
    text = " ".join(ln[2:].strip() for ln in bl)
    rewrap = b.wrap(text, 117, "> ", "> ")
    print(f"{label}: banner lines 3-{len(bl) + 2}; prefix ok {not bad}; over 117 {over}; "
          f"equals the builder's greedy wrap of its own words at 117: {rewrap == bl}; blank after: {lines[len(bl) + 2] == ''}")


check_banner(fl, "r28rp")
for name in ("HANDOFF_2026-11-04_canopy-phase16-round25-reports-in-pass-next.md",
             "HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md",
             "HANDOFF_2026-11-04_canopy-phase16-round26-reports-in-pass-next.md",
             "HANDOFF_2026-11-04_canopy-phase16-round27-reports-in-pass-next.md"):
    check_banner((HERE / "ref2c43" / D / name).read_text(encoding="utf-8").split("\n"), name.split("phase16-")[1][:30])
