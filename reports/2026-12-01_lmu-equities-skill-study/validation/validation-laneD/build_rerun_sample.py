"""Lane D validation: build a small re-run sample (one record per result file x harness version x block, on a
couple of datasets) so the COMMITTED harness can be checked against records written by EARLIER harness versions.

Writes OUT_DIR/registry_archive.json (registry with paths re-pointed into the extracted binary archive),
OUT_DIR/grid_sample.json and OUT_DIR/expected.jsonl.
argv: RESULTS_DIR(decompressed) EVIDENCE_DIR ARCHIVE_ROOT OUT_DIR
"""
import json
import os
import sys

res_dir, ev, archive_root, out = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
os.makedirs(out, exist_ok=True)
with open(os.path.join(ev, "binaries_manifest.json")) as fh:
    man = json.load(fh)
arc = {m["dataset"]: os.path.abspath(os.path.join(archive_root, m["arcname"])) for m in man["members"] if "dataset" in m}
reg = {}
for name in ("datasets.json", "datasets_confirmation.json"):
    with open(os.path.join(ev, name)) as fh:
        for k, v in json.load(fh).items():
            reg[k] = {**v, "path": arc[k]}
with open(os.path.join(out, "registry_archive.json"), "w") as fh:
    json.dump(reg, fh, indent=1, sort_keys=True)

WANT_DS = ("aapl_2017-2024_lb64", "sector5_2015-2022_lb32", "c1_2015-2022_lb32")
picked = {}
for f in sorted(os.listdir(res_dir)):
    if not f.endswith(".jsonl") or f.startswith("g07"):
        continue
    with open(os.path.join(res_dir, f)) as fh:
        for line in fh:
            r = json.loads(line)
            if not r.get("ok") or r["dataset"] not in WANT_DS:
                continue
            key = (f, r["fingerprint"]["harness_sha256"][:12], r["tags"].get("block"), r["dataset"])
            # prefer the cheapest record of each key
            if key not in picked or r["wall"] < picked[key]["wall"]:
                picked[key] = r
blocks = []
expected = []
seen = set()
for key, r in sorted(picked.items()):
    if r["task_id"] in seen:
        continue
    seen.add(r["task_id"])
    blocks.append({"name": f"{key[0]}|{key[1]}|{key[2]}|{key[3]}", "base": r["cfg"]})
    expected.append(r)
# one block per cfg; block_datasets pins each block to the dataset its expected record ran on
grid = {"description": "lane D re-run sample", "datasets": list(WANT_DS), "blocks": blocks, "block_datasets": {b["name"]: [e["dataset"]] for b, e in zip(blocks, expected)}}
with open(os.path.join(out, "grid_sample.json"), "w") as fh:
    json.dump(grid, fh, indent=1)
with open(os.path.join(out, "expected.jsonl"), "w") as fh:
    for e in expected:
        fh.write(json.dumps(e) + "\n")
tot = sum(e["wall"] for e in expected)
print(f"{len(expected)} sample tasks, original wall sum {tot:.0f}s")
by = {}
for (f, h, _b, _d) in picked:
    by[(f, h)] = by.get((f, h), 0) + 1
print(by)
