#!/usr/bin/env python3
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35B (adversarial on round 35's pre-launch pass and round 34's standing changes: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing, the G-TMP step, step 2's pin, O13, C6, item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next) (lane 'b').
# Its own probe, copied from the lane's scratch path 'fork1/f1_worktree_regen.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 (Lane 16P-R35B): what would main's ``--update-baseline`` write if run on 9645cbbc's tree?

Step 1 (``list``): from ``lstree_r_9645.txt`` write ``catin_all9645.txt``, every tracked in-scope blob at 9645cbbc.
Step 2 (``count``): read ``batch_all9645.bin`` (``git cat-file --batch`` of it), count each file's literal lines
with the COPY of main's checker's own ``literal_lines`` (imported from ``tmp_path_literal_check_main.py``, the
same function ``update_baseline`` uses), and compare with the copy of main's baseline: raised entries, lowered
entries, dropped entries (listed but absent or clean here) and added files (split into this branch's and others).
"""
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("tplc", HERE / "tmp_path_literal_check_main.py")
tplc = importlib.util.module_from_spec(spec)
sys.modules["tplc"] = tplc
spec.loader.exec_module(tplc)

if sys.argv[1] == "list":
    rels = []
    for ln in (HERE / "lstree_r_9645.txt").read_text().splitlines():
        meta, path = ln.split("\t", 1)
        mode, typ, _sha, _size = meta.split()
        if typ == "blob" and mode != "120000" and tplc.in_scope(path):
            rels.append(path)
    (HERE / "catin_all9645.txt").write_text("".join(f"9645cbbcb368aa7129b9138936d9a1404f10da48:{p}\n" for p in rels))
    print(f"{len(rels)} tracked in-scope files at 9645cbbc")
    sys.exit(0)

names = [ln.split(":", 1)[1] for ln in (HERE / "catin_all9645.txt").read_text().splitlines() if ln]
data = (HERE / "batch_all9645.bin").read_bytes()
pos, counts = 0, {}
for name in names:
    nl = data.index(b"\n", pos)
    _sha, typ, size = data[pos:nl].decode().split()
    size = int(size)
    body = data[nl + 1 : nl + 1 + size]
    pos = nl + 1 + size + 1
    n = len(tplc.literal_lines(body))
    if n:
        counts[name] = n
assert pos == len(data)
base = json.loads((HERE / "tmp_path_literal_baseline_main.json").read_text())["files"]
branch = {ln.split("\t")[1] for ln in (HERE / "ns_9645.txt").read_text().splitlines() if ln}
raised = sorted((r, base[r], counts[r]) for r in base if r in counts and counts[r] > base[r])
lowered = sorted((r, base[r], counts[r]) for r in base if r in counts and counts[r] < base[r])
dropped = sorted(r for r in base if r not in counts)
added = sorted(r for r in counts if r not in base)
print(f"raised {len(raised)}: {raised[:12]}")
print(f"lowered {len(lowered)}: {lowered}")
print(f"dropped {len(dropped)}: {dropped}")
print(f"added {len(added)}: of the branch {sum(1 for r in added if r in branch)}, others {[r for r in added if r not in branch]}")
print(f"would write {len(counts)} files, {sum(counts.values())} lines")
