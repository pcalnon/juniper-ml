#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3A (replay and re-derivation of round 2's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'arch/classify_r2_scratch.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Check 5: classify every .py file in round 2's two scratch directories.

Each file is one of:
  ARCHIVED     the source of an archived util/ad-hoc/2026-10-24_phase16_r2_<lane>_*.py at the freeze; its archived
               text is rebuilt here (shebang, the archiver's header, the body) and the freeze's CodeQL fixer is
               re-applied to it, and the result must equal the freeze's file byte for byte;
  COPY         its git blob id is a juniper-ml file at one of the listed commits, or a canopy file at one of the
               listed revisions;
  OTHER        neither: printed for a by-hand reading against the round-2 record's exclude categories.

Usage: classify_r2_scratch.py <scratch_root> <freeze_adhoc_dir> <blobs_dir> <fixer_workdir>
  <fixer_workdir> holds copies of the freeze's fixer and prescreen (the fixer finds the prescreen beside itself).
"""
import hashlib
import importlib.util
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

scratch, adhoc, blobs_dir, work = (Path(x) for x in sys.argv[1:5])
LANES = {"a": scratch / "lane16PR2A", "b": scratch / "lane16PR2B"}
LABELS = {"a": "Lane 16P-R2A (replay and re-derivation of round 1's pass)", "b": None}


def blob_id(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


known = {}
for p in sorted(blobs_dir.glob("ml_*.txt")):
    for line in p.read_text(encoding="utf-8").splitlines():
        oid, _, path = line.partition(" ")
        known.setdefault(oid, f"{p.stem}:{path}")
for p in sorted(blobs_dir.glob("canopy_*.raw")):
    for line in p.read_text(encoding="utf-8").splitlines():
        meta, _, path = line.partition("\t")
        oid = meta.split()[3]
        known.setdefault(oid, f"{p.stem}:{path}")
print("known blob ids:", len(known))

# The archived round-2 probes and their sources, read from their headers.
archived = {}
for f in sorted(adhoc.glob("2026-10-24_phase16_r2_*.py")):
    t = f.read_text(encoding="utf-8")
    m1 = re.search(r"^# Archived 2026-10-24: Phase 16 review, round 2, (.*) \(lane '(\w)'\)\.$", t, re.M)
    m2 = re.search(r"^# Its own probe, copied from the lane's tmpfs scratch path '([^']+)'; content unchanged below this header\.$", t, re.M)
    if not (m1 and m2):
        print("UNPARSED HEADER", f.name)
        continue
    archived[(m1.group(2), m2.group(1))] = (f, m1.group(1))
print("archived round-2 probes:", len(archived), Counter(k[0] for k in archived))

spec = importlib.util.spec_from_file_location("cqfix", work / "2026-10-24_phase16_probes_codeql_fixes.py")
cq = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cq)


def header(lane, label, rel):
    return (
        f"# Archived 2026-10-24: Phase 16 review, round 2, {label} (lane '{lane}').\n"
        f"# Its own probe, copied from the lane's tmpfs scratch path '{rel}'; content unchanged below this header.\n"
        f"# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.\n"
    )


cats = Counter()
others = defaultdict(list)
seen_archived = set()
content_problems = []
for lane, root in LANES.items():
    for f in sorted(root.rglob("*.py")):
        if "__pycache__" in f.parts:
            continue
        rel = f.relative_to(root).as_posix()
        data = f.read_bytes()
        key = (lane, rel)
        if key in archived:
            seen_archived.add(key)
            target, label = archived[key]
            text = data.decode("utf-8", errors="replace")
            shebang = ""
            body = text
            if body.startswith("#!"):
                first, _, body = body.partition("\n")
                shebang = first + "\n"
            rebuilt = shebang + header(lane, label, rel) + body
            cand = work / target.name
            cand.write_text(rebuilt, encoding="utf-8")
            alerts = cq.prescreen([cand])
            fixed = cq.fix_file(cand, alerts) if alerts else rebuilt
            want = target.read_text(encoding="utf-8")
            if fixed == want:
                cats["ARCHIVED (rebuilt + fixer == freeze)"] += 1
            else:
                cats["ARCHIVED but DIFFERS"] += 1
                content_problems.append((lane, rel, target.name, len(alerts)))
            cand.unlink()
            continue
        oid = blob_id(data)
        if oid in known:
            cats["COPY"] += 1
            continue
        cats["OTHER"] += 1
        top = rel.split("/")[0] if "/" in rel else "(top)"
        others[(lane, top)].append(rel)

print(dict(cats))
print("archived sources not found in scratch:", sorted(set(archived) - seen_archived))
print("content problems:", content_problems if content_problems else "none")
for (lane, top), rels in sorted(others.items()):
    print(f"OTHER lane {lane} {top}: {len(rels)}")
    for r in rels:
        print("     ", r)
    if len(rels) > 12:
        print("      ...")
