"""Lane D validation: registries vs the binary manifest, vs the archived NPZs, and vs archived dataset meta files.

argv: EVIDENCE_DIR ARCHIVE_ROOT META_ROOT
META_ROOT holds the extracted service/suites/*/cells.tar.gz trees (one dir per suite).
"""
import glob
import hashlib
import json
import os
import sys

ev, archive_root, meta_root = sys.argv[1], sys.argv[2], sys.argv[3]


def load(p):
    with open(p) as fh:
        return json.load(fh)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for c in iter(lambda: fh.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


man = load(os.path.join(ev, "binaries_manifest.json"))
by_ds = {m["dataset"]: m for m in man["members"] if "dataset" in m}
regs = {"datasets.json": load(os.path.join(ev, "datasets.json")), "datasets_confirmation.json": load(os.path.join(ev, "datasets_confirmation.json"))}
all_names = set()
problems = 0
for rname, reg in regs.items():
    print(f"== {rname}: {len(reg)} datasets")
    path_prefixes = {}
    src_prefixes = {}
    for name, e in sorted(reg.items()):
        all_names.add(name)
        pre = e["path"].split("/")[:6]
        path_prefixes["/".join(pre)] = path_prefixes.get("/".join(pre), 0) + 1
        spre = "/".join(e["source_run"].split("/")[:6])
        src_prefixes[spre] = src_prefixes.get(spre, 0) + 1
        m = by_ds.get(name)
        if m is None:
            print("  NOT IN MANIFEST", name)
            problems += 1
            continue
        if m["checksum"] != e["checksum"]:
            print("  CHECKSUM differs reg vs manifest", name)
            problems += 1
        if m["sha256"] != e["npz_sha256"]:
            print("  NPZ sha differs reg vs manifest", name)
            problems += 1
        if m["dataset_id"] != e["dataset_id"]:
            print("  dataset_id differs", name)
            problems += 1
        if os.path.realpath(m["source"]) != os.path.realpath(e["path"]):
            print("  manifest source != registry path", name, m["source"], e["path"])
        local = os.path.join(archive_root, m["arcname"])
        if sha(local) != e["npz_sha256"]:
            print("  archived NPZ sha != registry npz_sha256", name)
            problems += 1
        exists = os.path.exists(e["path"])
        if not exists:
            print("  registry path does not exist on host:", name, e["path"])
    print("  path prefixes:", path_prefixes)
    print("  source_run prefixes:", src_prefixes)
extra = set(by_ds) - all_names
print("manifest datasets not in any registry:", sorted(extra))

# meta files from the archived cells.tar.gz
metas = glob.glob(os.path.join(meta_root, "**", "data", "*.meta.json"), recursive=True)
print(f"== {len(metas)} archived meta files")
by_id = {}
for p in metas:
    mj = load(p)
    by_id.setdefault(mj["dataset_id"], set()).add(mj["checksum"])
multi = {k: v for k, v in by_id.items() if len(v) > 1}
print("dataset_ids with >1 checksum across archived metas:", multi)
matched = 0
unmatched = []
for rname, reg in regs.items():
    for name, e in reg.items():
        cs = by_id.get(e["dataset_id"])
        if cs is None:
            unmatched.append((rname, name, e["dataset_id"], e["source_run"][:90]))
            continue
        if e["checksum"] in cs and len(cs) == 1:
            matched += 1
        else:
            print("  META CHECKSUM MISMATCH", rname, name, e["checksum"][:12], cs)
            problems += 1
print(f"registry entries whose dataset_id has an archived meta with the same checksum: {matched}")
print(f"registry entries with no archived meta (dataset_id not in any cells.tar.gz): {len(unmatched)}")
for u in unmatched[:20]:
    print("  ", u)
print("problems:", problems)
