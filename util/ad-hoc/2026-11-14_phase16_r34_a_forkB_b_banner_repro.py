#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkB/b_banner_repro.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 5 open() closed.
"""Lane 16P-R34A fork B (item 4): rebuild the relaunch handoff's SUPERSEDED banner by the builder's rule and compare.

Imports wrap() and opens() from a scratch COPY of tmp/phase16-round34/o/r34_spec_build.py (argv[1]); fills the
banner's source (argv[2]) with KEY=value arguments; collapses whitespace to one paragraph; wraps at 117 with "> "
before every line, retrying 1 to 10 narrower while a continuation line would open a block (the banner tool's own
rule, re-stated here, not imported); then compares with
  - the kept wrapped banner (argv[3], orch/r34_pre_banner_q.txt) and the kept filled text (argv[4]),
  - origin/main's bannered blob (argv[5]) and the writer's version (argv[6]): writer[:2] + banner + [""] + writer[2:].
Writes nothing.

usage: b_banner_repro.py <builder copy> <src> <kept q> <kept filled> <bannered> <writer> KEY=value [...]
"""
import importlib.util
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


builder, src_p, q_p, filled_p, ban_p, wr_p = sys.argv[1:7]
values = dict(a.split("=", 1) for a in sys.argv[7:])
spec = importlib.util.spec_from_file_location("bld", builder)
bld = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bld)

src = _p16_read(src_p, encoding="utf-8")
keys = sorted(set(re.findall(r"@@([A-Z0-9_]+)@@", src)))
print("placeholders in the source:", keys, "| given:", sorted(values))
for k, v in values.items():
    src = src.replace(f"@@{k}@@", v)
left = sorted(set(re.findall(r"@@([A-Z0-9_]+)@@", src)))
print("left unfilled:", left)
text = re.sub(r"\s+", " ", src).strip()
print("filled text equals the kept filled file:", text + "\n" == _p16_read(filled_p, encoding="utf-8"))

WIDTH = 117
chosen = None
for w in range(WIDTH, WIDTH - 11, -1):
    out = bld.wrap(text, w, "> ", "> ")
    if not any(bld.opens(ln[2:], "> ") for ln in out[1:]):
        chosen = (w, out)
        break
w, lines = chosen
print(f"wrapped: {len(lines)} lines at width {w}, widest {max(map(len, lines))}, last {len(lines[-1])}")
kept_q = _p16_read(q_p, encoding="utf-8")
print("equals the kept wrapped banner (orch/r34_pre_banner_q.txt):", "\n".join(lines) + "\n" == kept_q)
ban = _p16_read(ban_p, encoding="utf-8")
wr = _p16_read(wr_p, encoding="utf-8")
rows = wr.split("\n")
rebuilt = "\n".join(rows[:2] + lines + [""] + rows[2:])
print("writer[:2] + banner + [''] + writer[2:] equals origin/main's bannered blob:", rebuilt == ban)
print("writer line 1 is the title:", rows[0].startswith("# HANDOFF 2026-11-12"), "| line 2 blank:", rows[1] == "", "| line 3 starts **Written**:", rows[2].startswith("**Written**"))
b = ban.split("\n")
print("bannered line 3 starts '> **SUPERSEDED**':", b[2].startswith("> **SUPERSEDED**"))
print("bannered line", 2 + len(lines) + 1, "is blank:", b[2 + len(lines)] == "", "| next starts **Written**:", b[2 + len(lines) + 1].startswith("**Written**"))
print("every banner line starts '> ' then a non-space:", all(ln.startswith("> ") and ln[2] != " " for ln in lines))
print("no banner line ends in a space:", all(not ln.endswith(" ") for ln in lines))
print("odd backtick counts in banner lines:", [i + 3 for i, ln in enumerate(lines) if ln.count("`") % 2])
# would the next word have fit on each line (a short line where the next text fits)?
short = []
for i in range(len(lines) - 1):
    nxt = lines[i + 1][2:].split(" ")[0]
    if len(lines[i]) + 1 + len(nxt) <= w:
        short.append((i + 3, len(lines[i]), nxt[:40]))
print("lines where the next line's first word would fit:", short)
