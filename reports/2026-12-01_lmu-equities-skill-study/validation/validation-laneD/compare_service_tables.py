"""Lane D validation: compare a re-derived service table JSON with the committed one, ignoring path-valued fields.

argv: REDERIVED_JSON COMMITTED_JSON
"""
import json
import sys

PATH_KEYS = {"run", "stored_run", "suite"}


def strip(x):
    if isinstance(x, dict):
        return {k: strip(v) for k, v in x.items() if k not in PATH_KEYS}
    if isinstance(x, list):
        return [strip(v) for v in x]
    return x


with open(sys.argv[1]) as fh:
    a = json.load(fh)
with open(sys.argv[2]) as fh:
    b = json.load(fh)
for key in ("cells", "duplicates", "harness_comparison"):
    sa, sb = strip(a.get(key)), strip(b.get(key))
    print(f"  {key}: {len(sa or [])} vs {len(sb or [])} -> {'EQUAL' if sa == sb else 'DIFFERENT'}")
    if sa != sb and sa and sb:
        for x, y in zip(sa, sb):
            if x != y:
                print("    first diff keys:", [k for k in set(x) | set(y) if x.get(k) != y.get(k)])
                break
