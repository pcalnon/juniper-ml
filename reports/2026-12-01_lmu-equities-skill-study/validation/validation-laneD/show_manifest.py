"""Lane D validation: print provenance keys of one archived run manifest. argv: MANIFEST_JSON"""
import json
import sys

with open(sys.argv[1]) as fh:
    m = json.load(fh)
for key in ("git", "packages", "dataset", "environment", "driver"):
    print(key, json.dumps(m.get(key))[:1500])
    print()
