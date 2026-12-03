#!/usr/bin/env python3
"""Round-2 lane c: CONTENT comparison of two service-table JSON files, the README's definition: "equal after dropping
path-valued fields". Path-valued fields: the top-level `suite`, each cell's `run`, each duplicate's `stored_run`.
Prints what differs (by section and key), exits 1 when anything does. Usage: python3 -I s12_content_cmp.py FRESH COMMITTED"""

import json
import sys

PATH_KEYS = {"suite", "run", "stored_run"}


def strip(x):
    if isinstance(x, dict):
        return {k: strip(v) for k, v in x.items() if k not in PATH_KEYS}
    if isinstance(x, list):
        return [strip(v) for v in x]
    return x


a, b = (json.load(open(p)) for p in sys.argv[1:3])
sa, sb = strip(a), strip(b)
if sa == sb:
    print(f"CONTENT-identical: {sys.argv[1]} vs {sys.argv[2]} (cells {len(a.get('cells', []))}, duplicates {len(a.get('duplicates', []))}, harness_comparison {len(a.get('harness_comparison', []))})")
    sys.exit(0)
print(f"DIFFERS: {sys.argv[1]} vs {sys.argv[2]}")
for sec in sorted(set(sa) | set(sb)):
    x, y = sa.get(sec), sb.get(sec)
    if x == y:
        continue
    if isinstance(x, list) and isinstance(y, list):
        print(f"  {sec}: fresh {len(x)} rows, committed {len(y)} rows")
        for i, (p, q) in enumerate(zip(x, y)):
            if p != q:
                keys = sorted(k for k in set(p) | set(q) if p.get(k) != q.get(k))
                print(f"    row {i} ({p.get('cell_id')}): keys differ {keys}; " + "; ".join(f"{k}: {json.dumps(p.get(k))[:90]} vs {json.dumps(q.get(k))[:90]}" for k in keys[:3]))
    else:
        print(f"  {sec}: {json.dumps(x)[:200]} vs {json.dumps(y)[:200]}")
sys.exit(1)
