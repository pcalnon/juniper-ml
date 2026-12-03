"""Lane D validation: archived suite manifests vs the committed suite YAMLs and the dry-run cell ids.

argv: EVIDENCE_DIR SUITES_DIR DRYRUN_DIR
"""
import glob
import hashlib
import json
import os
import re
import sys

ev, suites_dir, dry_dir = sys.argv[1], sys.argv[2], sys.argv[3]
yaml_sha = {}
for p in glob.glob(os.path.join(suites_dir, "*.yaml")):
    with open(p, "rb") as fh:
        yaml_sha[hashlib.sha256(fh.read()).hexdigest()] = os.path.basename(p)
for sd in sorted(glob.glob(os.path.join(ev, "service", "suites", "*"))):
    with open(os.path.join(sd, "suite_manifest.json")) as fh:
        man = json.load(fh)
    name = man["suite"]["name"]
    cur = yaml_sha.get(man["suite_yaml_sha256"])
    print(f"== {os.path.basename(sd)}")
    print(f"   suite_yaml_sha256 {man['suite_yaml_sha256'][:12]} matches committed file: {cur}")
    print(f"   execution: {man['execution']}  shared_equities_cache: {man.get('shared_equities_cache')}")
    ids = [c["cell_id"] for c in man["cells"]]
    short = name.replace("lmu-equities-", "")
    dry = os.path.join(dry_dir, f"dryrun_{short}.txt")
    if os.path.exists(dry):
        with open(dry) as fh:
            dry_ids = re.findall(r"^  (c\d{3}-[0-9a-f]{8})", fh.read(), re.M)
        print(f"   cells archived={len(ids)} dry-run={len(dry_ids)} identical ids/order: {ids == dry_ids}")
    cfg_paths = sorted({c["config_path"] for c in man["cells"]})
    print("   config_path(s):", cfg_paths)
    with open(os.path.join(sd, "registry.jsonl")) as fh:
        rows = [json.loads(line) for line in fh if line.strip()]
    outcomes = {}
    for r in rows:
        outcomes[r.get("outcome")] = outcomes.get(r.get("outcome"), 0) + 1
    tb = sorted({json.dumps(r.get("thread_budget"), sort_keys=True) for r in rows})
    print(f"   registry rows={len(rows)} outcomes={outcomes} thread_budget(s)={tb}")
    rd = sorted({os.path.dirname(r["run_dir"]) for r in rows if r.get("run_dir")})
    print("   run_dir parent(s):", rd[:3])
