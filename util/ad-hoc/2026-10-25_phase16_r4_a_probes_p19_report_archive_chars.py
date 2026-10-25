# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4A (replay and re-derivation of round 3's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p19_report_archive_chars.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4A probe p19: the round-3 report archive records, per lane, "<n> chars" of last-assistant-text. Measure
each lane's archived text (from its VERDICT line to the line before the next '---' separator), in characters, with and
without the trailing newline, to see whether the archive holds the whole message as recorded (a check of internal
consistency only; the transcripts themselves are not a permitted source)."""
import re
from pathlib import Path

T = (Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15/scratchpad/lane16PR4A/objs") / "round3_reports.md").read_text(encoding="utf-8")
parts = re.split(r"\n## (Lane 16P-R3[AB]) — [^\n]*\n", T)
for i in range(1, len(parts), 2):
    name, body = parts[i], parts[i + 1]
    m = re.search(r"\*agent `[0-9a-f]+` · round \d+ · [^·]+ · (\d+) chars\*\n\n", body)
    want = int(m.group(1))
    text = body[m.end():]
    text = text.split("\n---\n")[0]
    print(f"{name}: recorded {want}; archived {len(text)} (stripped {len(text.strip())}, +1 {len(text.strip()) + 1})")
