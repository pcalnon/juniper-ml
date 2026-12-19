#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 13, Lane 16P-R13A (replay and re-derivation of round 12's pass, records, probes, the G5 tool's ast change and p06's fix) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p09_archive_30.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R13A probe 9: round 12's 30 archived files at cc2bd0ba against their sources in tmp/phase16-round12/.

For each util/ad-hoc/2026-10-27_phase16_r12_*.py in adhoc_cc2.tar:
- it compiles;
- its three header lines (after any shebang) have the archiver's exact form for date 2026-10-27, round 12;
- shebang + header + the source's body equals the archived file byte for byte (the source read read-only from
  tmp/phase16-round12/lane16PR12{A,B}/ or, for lane o, tmp/phase16-round12/);
- G5: no line holds the home-directory needle; G-TMP: #2360's checker's literal_lines (tools/gtmp_96c5.py).
Writes each archived file to arch30/ for the prescreen run.
"""

import importlib.util
import re
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
R12 = HERE.parent.parent / "phase16-round12"
SRC = {"a": R12 / "lane16PR12A", "b": R12 / "lane16PR12B", "o": R12}
spec = importlib.util.spec_from_file_location("gtmp", HERE / "tools" / "gtmp_96c5.py")
gtmp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gtmp)
NEEDLE = "/home/" + "pcalnon"
H1 = re.compile(r"^# Archived 2026-10-27: Phase 16 review, round 12, (?P<label>.+) \(lane '(?P<lane>[abo])'\)\.$")
H2 = re.compile(r"^# Its own probe, copied from the lane's scratch path '(?P<rel>[^']+)'; content unchanged below this header\.$")
H3 = "# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py."

out = HERE / "arch30"
out.mkdir(exist_ok=True)
with tarfile.open(HERE / "adhoc_cc2.tar") as tf:
    arch = {Path(m.name).name: tf.extractfile(m).read() for m in tf.getmembers() if m.isfile() and Path(m.name).name.startswith("2026-10-27_phase16_r12_")}
print("archived files named 2026-10-27_phase16_r12_*:", len(arch), "(py:", sum(n.endswith(".py") for n in arch), ")")
labels = {}
gtmp_total, gtmp_files, bad = 0, [], []
for name in sorted(arch):
    data = arch[name]
    (out / name).write_bytes(data)
    text = data.decode("utf-8")
    try:
        compile(text, name, "exec")
    except SyntaxError as e:
        bad.append((name, f"SyntaxError {e}"))
    lines = text.splitlines(keepends=True)
    shebang = lines[0] if lines[0].startswith("#!") else ""
    k = 1 if shebang else 0
    m1, m2 = H1.match(lines[k].rstrip("\n")), H2.match(lines[k + 1].rstrip("\n"))
    if not (m1 and m2 and lines[k + 2].rstrip("\n") == H3):
        bad.append((name, "header form"))
        continue
    lane, rel = m1["lane"], m2["rel"]
    labels.setdefault(lane, set()).add(m1["label"])
    if name != f"2026-10-27_phase16_r12_{lane}_{rel.replace('/', '_')}":
        bad.append((name, f"name vs rel {rel}"))
    src = SRC[lane] / rel
    if not src.exists():
        bad.append((name, f"source missing {src}"))
        continue
    s = src.read_bytes().decode("utf-8")
    s_she = ""
    body = s
    if body.startswith("#!"):
        first, _, body = body.partition("\n")
        s_she = first + "\n"
    rebuilt = s_she + "".join(lines[k:k + 3]) + body
    if rebuilt != text:
        bad.append((name, "differs from header+source"))
    if s_she != shebang:
        bad.append((name, "shebang differs"))
    if any(NEEDLE in ln for ln in lines):
        bad.append((name, "G5 needle"))
    lit = gtmp.literal_lines(data)
    if lit:
        gtmp_total += len(lit)
        gtmp_files.append((name, [n for n, _t in lit]))
print("problems:", bad if bad else "none")
for lane, ls in sorted(labels.items()):
    print(f"label lane {lane}: {sorted(ls)}")
print(f"G-TMP: {gtmp_total} lines in {len(gtmp_files)} files: {gtmp_files}")
