#!/usr/bin/env python3
"""Round-2 lane b: compare a regenerated *_service_tables.json with the committed one, byte for byte and by content
(the content comparison drops the path-valued fields ``suite``, ``run`` and ``stored_run``)."""
from __future__ import annotations

import json
import sys


def strip(obj):
    if isinstance(obj, dict):
        return {k: strip(v) for k, v in obj.items() if k not in ("suite", "run", "stored_run")}
    if isinstance(obj, list):
        return [strip(v) for v in obj]
    return obj


def main() -> int:
    new_path, old_path = sys.argv[1], sys.argv[2]
    new_bytes, old_bytes = open(new_path, "rb").read(), open(old_path, "rb").read()
    new, old = json.loads(new_bytes), json.loads(old_bytes)
    print(f"{old_path}: byte-identical={new_bytes == old_bytes} content-identical={strip(new) == strip(old)}")
    if strip(new) != strip(old):
        for key in ("cells", "duplicates", "harness_comparison"):
            a, b = strip(new.get(key)), strip(old.get(key))
            print(f"  {key}: equal={a == b} new={len(a or [])} old={len(b or [])}")
            if a != b and a and b:
                for i, (x, y) in enumerate(zip(a, b)):
                    if x != y:
                        diff = sorted(k for k in set(x) | set(y) if x.get(k) != y.get(k))
                        print(f"    first differing row {i}: keys {diff}")
                        for k in diff[:6]:
                            print(f"      {k}: new={json.dumps(x.get(k))[:160]} old={json.dumps(y.get(k))[:160]}")
                        break
    return 0 if strip(new) == strip(old) else 1


if __name__ == "__main__":
    raise SystemExit(main())
