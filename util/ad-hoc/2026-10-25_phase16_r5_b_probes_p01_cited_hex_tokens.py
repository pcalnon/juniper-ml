# Archived 2026-10-25: Phase 16 review, round 5, Lane 16P-R5B (adversarial on round 4's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p01_cited_hex_tokens.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R5B p01: extract hex tokens (7-40 chars) cited in the freeze's ledger, the parent handoff, h1021, h1025 and
the round-4 handoff, with the line numbers they appear on, and write one token per line for git cat-file.

Usage: python3 -I p01_cited_hex_tokens.py <ext_dir> <out_dir>
"""
import re
import sys
from pathlib import Path

ext = Path(sys.argv[1])
out = Path(sys.argv[2])
files = ["ledger.md", "parent_handoff.md", "h1021.md", "h1025_linux.md", "h1025_round4.md"]
tok_re = re.compile(r"(?<![0-9A-Za-z_./-])([0-9a-f]{7,40})(?![0-9A-Za-z_-])")
where = {}
for f in files:
    for n, line in enumerate((ext / f).read_text(encoding="utf-8").splitlines(), 1):
        for m in tok_re.finditer(line):
            t = m.group(1)
            if not re.search(r"[a-f]", t):  # all digits: a number, not a sha
                continue
            where.setdefault(t, []).append(f"{f}:{n}")
toks = sorted(where)
(out / "cited_tokens.txt").write_text("\n".join(toks) + "\n", encoding="utf-8")
with (out / "cited_tokens_where.tsv").open("w", encoding="utf-8") as fh:
    for t in toks:
        fh.write(t + "\t" + " ".join(where[t]) + "\n")
print(f"{len(toks)} distinct tokens")
