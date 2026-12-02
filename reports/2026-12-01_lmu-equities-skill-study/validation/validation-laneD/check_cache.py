"""Lane D validation: the live equities cache (README's CACHE) vs the archived cache members.

argv: MANIFEST_JSON LIVE_CACHE_DIR
"""
import hashlib
import json
import os
import sys

with open(sys.argv[1]) as fh:
    man = json.load(fh)
live = sys.argv[2]


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for c in iter(lambda: fh.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


cache_members = [m for m in man["members"] if m["arcname"].startswith("equities-cache/")]
same = diff = missing = 0
sources = set()
for m in cache_members:
    rel = m["arcname"][len("equities-cache/"):]
    sources.add(os.path.dirname(m["source"]).rsplit("/equities-cache", 1)[0])
    p = os.path.join(live, rel)
    if not os.path.exists(p):
        missing += 1
        print("MISSING in live cache:", rel)
    elif sha(p) == m["sha256"]:
        same += 1
    else:
        diff += 1
        print("DIFFERS from archive:", rel)
print(f"cache members={len(cache_members)} identical_in_live={same} differ={diff} missing={missing}")
print("manifest cache source roots:", sources)
n_live = sum(len(f) for _, _, f in os.walk(live))
print("files in live cache now:", n_live)
