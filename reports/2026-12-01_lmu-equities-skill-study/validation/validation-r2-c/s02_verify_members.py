#!/usr/bin/env python3
"""Round-2 lane c, step 1b: verify the extraction against binaries_manifest.json, member by member.

Checks: the archive sha256; every manifest member exists in the extraction with the manifest's sha256 and byte size;
no extra file in the extraction; the counts the README states (104 members = 44 NPZs + 60 equities-cache files);
the archived mtimes (from the tar headers, UTC) versus the extracted mtimes (after -m); and, for each NPZ member, that
the manifest's `checksum` / `dataset_id` agree with the registries.
Standard library only. Usage: python3 -I s02_verify_members.py WORKTREE_ROOT
"""

import collections
import datetime
import hashlib
import json
import os
import sys
import tarfile

W = sys.argv[1]
R = os.path.join(W, "reports", "2026-12-01_lmu-equities-skill-study")
X = os.path.join(W, "tmp", "validation-r2-c", "lmu-archive")
ARCH = "/home/pcalnon/Development/python/Juniper/backups/2026-12-01_lmu-equities-skill-study/lmu-equities-skill-study-binaries.tar.gz"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for c in iter(lambda: fh.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


man = json.load(open(os.path.join(R, "binaries_manifest.json")))
print("manifest archive path:", man["archive"])
a = sha(ARCH)
print("archive sha256:", a, "== manifest:", a == man["archive_sha256"])
members = man["members"]
print("manifest members:", len(members))
kinds = collections.Counter("npz" if m["arcname"].endswith(".npz") else m["arcname"].split("/")[0] + "/" + m["arcname"].split("/")[1] for m in members)
print("manifest member kinds:", dict(kinds))
print("manifest keys per member:", sorted({k for m in members for k in m}))
bad = []
for m in members:
    p = os.path.join(X, m["arcname"])
    if not os.path.isfile(p):
        bad.append(("missing", m["arcname"]))
        continue
    d = sha(p)
    if d != m["sha256"]:
        bad.append(("sha256", m["arcname"], d[:12], m["sha256"][:12]))
    if "bytes" in m and os.path.getsize(p) != m["bytes"]:
        bad.append(("bytes", m["arcname"], os.path.getsize(p), m["bytes"]))
print("member mismatches:", len(bad))
for b in bad:
    print("  ", b)
on_disk = set()
for root, _dirs, files in os.walk(X):
    for f in files:
        on_disk.add(os.path.relpath(os.path.join(root, f), X))
extra = sorted(on_disk - {m["arcname"] for m in members})
print("files in the extraction not in the manifest:", len(extra), extra[:10])

# mtimes: archived (tar headers) vs extracted
with tarfile.open(ARCH, "r:gz") as tf:
    tmem = {t.name: t for t in tf.getmembers()}
print("tar members:", len(tmem), "types:", dict(collections.Counter("file" if t.isfile() else "dir" if t.isdir() else "other" for t in tmem.values())))
print("tar member names == manifest arcnames:", set(tmem) == {m["arcname"] for m in members})
by_group = collections.defaultdict(list)
for name, t in tmem.items():
    grp = "datasets" if name.startswith("datasets/") else "/".join(name.split("/")[:3])
    by_group[grp].append(datetime.datetime.fromtimestamp(t.mtime, datetime.timezone.utc))
for grp, ts in sorted(by_group.items()):
    print(f"archived mtime (UTC) {grp:32s} n={len(ts):3d} min {min(ts):%Y-%m-%dT%H:%M:%SZ} max {max(ts):%Y-%m-%dT%H:%M:%SZ}")
old = sorted((datetime.datetime.fromtimestamp(t.mtime, datetime.timezone.utc), n) for n, t in tmem.items() if n.startswith("equities-cache/") and datetime.datetime.fromtimestamp(t.mtime, datetime.timezone.utc) < datetime.datetime(2026, 12, 2, tzinfo=datetime.timezone.utc))
print("equities-cache members with an archived mtime BEFORE 2026-12-02 UTC:", len(old))
for ts, n in old:
    print(f"   {ts:%Y-%m-%dT%H:%M:%SZ} {n}")
ext = [datetime.datetime.fromtimestamp(os.path.getmtime(os.path.join(X, n)), datetime.timezone.utc) for n in tmem]
print(f"extracted mtimes (UTC): min {min(ext):%Y-%m-%dT%H:%M:%SZ} max {max(ext):%Y-%m-%dT%H:%M:%SZ}")

# NPZ members vs the registries
regs = {}
for name in ("datasets.json", "datasets_confirmation.json"):
    reg = json.load(open(os.path.join(R, name)))
    print(f"{name}: {len(reg)} entries")
    for k, v in reg.items():
        regs.setdefault(k, []).append((name, v))
npz = [m for m in members if m["arcname"].endswith(".npz")]
print("NPZ members:", len(npz), "distinct dataset names:", len({m["dataset"] for m in npz}))
names_in_regs = set(regs)
print("registry names (union):", len(names_in_regs), "; NPZ datasets not in any registry:", sorted({m["dataset"] for m in npz} - names_in_regs), "; registry names without an NPZ member:", sorted(names_in_regs - {m["dataset"] for m in npz}))
mm = []
for m in npz:
    for regname, v in regs.get(m["dataset"], []):
        for key, mkey in (("checksum", "checksum"), ("dataset_id", "dataset_id"), ("npz_sha256", "sha256")):
            if v.get(key) != m.get(mkey):
                mm.append((m["dataset"], regname, key, str(v.get(key))[:12], str(m.get(mkey))[:12]))
        if os.path.basename(v["path"]) != m["arcname"].split("__", 1)[1]:
            mm.append((m["dataset"], regname, "basename", os.path.basename(v["path"]), m["arcname"]))
print("NPZ member vs registry disagreements:", len(mm))
for x in mm:
    print("  ", x)
dup = [k for k, v in regs.items() if len(v) > 1]
print("names in BOTH registries:", dup)
