"""Run the census references of util/ad-hoc/2026-12-23_orch_o5_shadow_check_validation.py with gates.optional_files dropped.

Project:     juniper-ml
Sub-Project: orchestrator (phase O5, second half)
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-23
Status:      ad-hoc -- run once, before juniper-ml#3074 deployed, whose gate runner first accepts optional_files
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record

Output: reports/orchestrator-o5-shadow-2026-12-23/validation-census-pre.txt. Run from the repository root.
"""

import importlib.util, json, sys
from pathlib import Path
spec = importlib.util.spec_from_file_location("v", "util/ad-hoc/2026-12-23_orch_o5_shadow_check_validation.py")
v = importlib.util.module_from_spec(spec); spec.loader.exec_module(v)
orig = v.task_for
def task_for(key):
    t = orig(key); t = dict(t); g = dict(t.get("gates") or {}); g.pop("optional_files", None); t["gates"] = g; return t
v.task_for = task_for
import yaml
refs = yaml.safe_load(v.REFERENCES.read_text())
cfg = v.config.load(v.ROOT / "conf" / "orchestrator")
rows = []
for key in [k for k in refs if k.startswith("2026-10-03_logging-arc.yaml#") and int(k.split("#")[1]) <= 10]:
    row = v.validate(key, refs[key], "e30d71b8a", Path(v.config.checkout()), cfg); rows.append(row)
    print(("OK  " if row.get("ok") else "FAIL"), key, row.get("base_check_exit"), row.get("gates"), json.dumps(row.get("failed", ""))[:600], flush=True)
Path("tmp/orch-o5b/validation-census-pre.json").write_text(json.dumps(rows, indent=2))
