# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35B (adversarial on round 35's pre-launch pass and round 34's standing changes: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing, the G-TMP step, step 2's pin, O13, C6, item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next) (lane 'b').
# Its own probe, copied from the lane's scratch path 'fork3/f3_dump_subs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F3 of Lane 16P-R35B: dump round 34's pass's 56 substitutions, each as its block comment, its file, and its
old and new text, into one file per substitution under <out_dir>, by importing a copy of the pass (its main() runs
only under __main__, so the import writes nothing). Prints one summary line per substitution; prints no text holding
'@'. Usage: python3 -B f3_dump_subs.py <copy of the pass> <out_dir>
"""

import importlib.util
import re
import sys
from pathlib import Path

src, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
spec = importlib.util.spec_from_file_location("pass_r34_copy", src)
mod = importlib.util.module_from_spec(spec)
sys.modules["pass_r34_copy"] = mod
spec.loader.exec_module(mod)
lines = src.read_text(encoding="utf-8").split("\n")
comments = [(i + 1, ln.strip()[7:]) for i, ln in enumerate(lines) if re.match(r"^    # ====", ln)]
subs = mod.SUBS
assert len(subs) == len(comments), (len(subs), len(comments))
for k, ((path, old, new), (cl, com)) in enumerate(zip(subs, comments)):
    f = out / f"sub{k:02d}.txt"
    f.write_text(f"# {com}\n# file: {path}\n# pass line {cl}\n=== OLD\n{old}\n=== NEW\n{new}\n", encoding="utf-8")
    tag = path.split("/")[-1][:40]
    print(f"sub{k:02d} :{cl} {tag} old {len(old)} new {len(new)} | {com[:90]}")
