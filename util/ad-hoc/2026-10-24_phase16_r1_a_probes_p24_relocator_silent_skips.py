# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-A (replay and re-derivation) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p24_relocator_silent_skips.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-A probe 24: replicate the relocator's scan (same regexes, same paragraph split) and list every line
reference it DROPS SILENTLY: a bare `:N` whose paragraph names no file before it (last_file is None), which the
tool `continue`s past without emitting a row. These never enter the 121-row tally."""
import importlib.util
import re
import sys
from pathlib import Path

RUN = Path(sys.argv[1])
spec = importlib.util.spec_from_file_location("reloc", RUN / "2026-10-23_phase16_canopy_line_relocator.py")
reloc = importlib.util.module_from_spec(spec)
sys.modules["reloc"] = reloc
spec.loader.exec_module(reloc)

text = Path(sys.argv[2]).read_text(encoding="utf-8")
dropped = []
emitted = 0
for para in re.split(r"\n\s*\n|\n(?=- )", text):
    last_file = None
    for span in reloc.SPAN.finditer(para):
        body = span.group(1)
        for m in re.finditer(r"%s|%s" % (reloc.NAMED.pattern, reloc.BARE.pattern), body):
            if m.group(1):
                last_file = m.group(1)
                emitted += 1
            elif last_file is not None and m.group(4):
                emitted += 1
            elif m.group(4):
                ctx = " ".join(para[max(0, span.start() - 90):span.end() + 40].split())
                dropped.append((m.group(0), ctx))
print("emitted (should be 121):", emitted)
print("silently dropped bare references:", len(dropped))
for tok, ctx in dropped:
    print(f"  {tok:12} | {ctx[:200]}")
