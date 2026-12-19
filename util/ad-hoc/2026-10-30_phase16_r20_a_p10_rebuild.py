# Archived 2026-10-30: Phase 16 review, round 20, Lane 16P-R20A (replay and re-derivation of round 19's generated pass, its template's assembly, its wrapped texts, records, probes and its archive redo) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p10_rebuild.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R20A probe p10: rebuild each of round 19's 29 archived files from its source under the archiver's header,
and compare byte for byte; compile each archived file (in memory, no .pyc).

Sources: lane a -> <r19>/lane16PR19A/<rel>, lane b -> <r19>/lane16PR19B/<rel>, lane o -> <r19>/o/<rel>. The header is the
archiver's own ``header()`` (imported from the archived archiver at bc31fc3c); the label is read from the archived
file's first header line, and for lanes a and b also checked against round 19's wrapper (o/r19_archive_lanes.py).

Usage: python3 p10_rebuild.py <util/ad-hoc at bc31fc3c> <tmp/phase16-round19>
"""

import ast
import importlib.util
import re
import sys
from pathlib import Path

adhoc, r19 = Path(sys.argv[1]), Path(sys.argv[2])
spec = importlib.util.spec_from_file_location("arch", adhoc / "2026-10-24_archive_phase16_lane_probes.py")
arch = importlib.util.module_from_spec(spec)
sys.argv_backup = sys.argv
spec.loader.exec_module(arch)
wrapper = (r19 / "o" / "r19_archive_lanes.py").read_text(encoding="utf-8")
lane_labels = dict(re.findall(r'"([ab])=lane16PR19[AB]=(.*?)",\n', wrapper))
SRC = {"a": r19 / "lane16PR19A", "b": r19 / "lane16PR19B", "o": r19 / "o"}
names = sorted(p.name for p in adhoc.iterdir() if re.match(r"^2026-10-29_phase16_r19_[abo]_.*\.py$", p.name))
ok = bad = 0
for n in names:
    m = re.match(r"^2026-10-29_phase16_r19_([abo])_(.*\.py)$", n)
    lane, rel = m.group(1), m.group(2)
    arc = (adhoc / n).read_text(encoding="utf-8")
    first_hdr = [ln for ln in arc.split("\n")[:3] if ln.startswith("# Archived ")][0]
    label = re.match(r"^# Archived 2026-10-29: Phase 16 review, round 19, (.*) \(lane '[abo]'\)\.$", first_hdr).group(1)
    if lane in lane_labels and lane_labels[lane] != label:
        print(f"LABEL MISMATCH {n}")
    src_path = SRC[lane] / rel
    text = src_path.read_bytes().decode("utf-8", errors="replace")
    shebang, body = "", text
    if body.startswith("#!"):
        f, _, body = body.partition("\n")
        shebang = f + "\n"
    rebuilt = shebang + arch.header("2026-10-29", 19, lane, label, rel) + body
    same = rebuilt == arc
    try:
        compile(arc, n, "exec")
        ast.parse(arc)
        comp = True
    except SyntaxError as e:
        comp = f"SyntaxError {e}"
    if same and comp is True:
        ok += 1
    else:
        bad += 1
        print(f"{n}: rebuilt equal {same}; compiles {comp}")
print(f"{len(names)} archived files; rebuilt equal and compiling: {ok}; problems: {bad}; labels checked for lanes {sorted(lane_labels)}")
