"""Lane D validation: every binary-archive member against binaries_manifest.json (sha256, size, no extras)."""
import hashlib
import json
import os
import sys

manifest_path, root = sys.argv[1], sys.argv[2]
with open(manifest_path) as fh:
    m = json.load(fh)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for c in iter(lambda: fh.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


bad = 0
ok = 0
size_bad = 0
names = set()
for mem in m["members"]:
    p = os.path.join(root, mem["arcname"])
    names.add(mem["arcname"])
    if not os.path.exists(p):
        print("MISSING", mem["arcname"])
        bad += 1
        continue
    if sha(p) != mem["sha256"]:
        print("SHA MISMATCH", mem["arcname"])
        bad += 1
    else:
        ok += 1
    if "bytes" in mem and os.path.getsize(p) != mem["bytes"]:
        print("SIZE MISMATCH", mem["arcname"])
        size_bad += 1
extra = []
for dp, _dn, fn in os.walk(root):
    for f in fn:
        rel = os.path.relpath(os.path.join(dp, f), root)
        if rel not in names:
            extra.append(rel)
print(f"members={len(m['members'])} sha_ok={ok} bad={bad} size_bad={size_bad} extra_in_archive={len(extra)}")
for e in extra[:10]:
    print("EXTRA", e)
keys = {}
for mem in m["members"]:
    k = tuple(sorted(mem))
    keys[k] = keys.get(k, 0) + 1
for k, v in keys.items():
    print(v, k)
