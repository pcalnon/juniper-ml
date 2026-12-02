"""Extract each suite's cells.tar.gz into its own directory under tmp/validation-laneA/cells/ (data filter)."""
import os
import tarfile

R = "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/mossy-swimming-beaver/reports/2026-12-01_lmu-equities-skill-study"

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cells")
base = os.path.join(R, "service", "suites")
for s in sorted(os.listdir(base)):
    tgz = os.path.join(base, s, "cells.tar.gz")
    dst = os.path.join(OUT, s)
    os.makedirs(dst, exist_ok=True)
    with tarfile.open(tgz, "r:gz") as tf:
        names = tf.getnames()
        tf.extractall(dst, filter="data")
    print(s, len(names), "members; first:", names[:3])
