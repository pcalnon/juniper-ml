#!/usr/bin/env python3
"""Round-2 lane b: K16 of the corrections check judges "runs alive together" only for runs holding BOTH ports.json
and teardown.json. Count, per archived suite, the runs with ports.json but no teardown.json (invisible to K16's
shared-port test), reading the committed cells.tar.gz in place."""
import glob
import os
import sys
import tarfile

R = sys.argv[1]
for tgz in sorted(glob.glob(os.path.join(R, "service", "suites", "*", "cells.tar.gz"))):
    ports, tds = set(), set()
    with tarfile.open(tgz, "r:gz") as tf:
        for m in tf.getmembers():
            run = m.name.rsplit("/", 1)[0]
            if m.name.endswith("/ports.json"):
                ports.add(run)
            elif m.name.endswith("/teardown.json"):
                tds.add(run)
    print(f"{os.path.basename(os.path.dirname(tgz))}: runs with ports.json {len(ports)}, with teardown.json {len(tds)}, ports but no teardown {sorted(ports - tds)}")
