#!/usr/bin/env bash
# Round-2 lane c: emulate another host for the harcot store. Copy two harcot runs WITHOUT their untracked binaries/
# (what a juniper-harcot clone holds), restore each run's NPZ from the archive (by the manifest's dataset_id) into
# binaries/data/, and run section 2's native parity and holdout-parity on the copy.
set -u
export GIT_OPTIONAL_LOCKS=0 PYTHONDONTWRITEBYTECODE=1
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/streamed-gathering-pretzel || exit 9
V=tmp/validation-r2-c
PY=/opt/miniforge3/envs/JuniperCascor1/bin/python
H=util/ad-hoc/2026-12-01_lmu_equities_harness.py
HARCOT=/home/pcalnon/Development/python/Juniper/juniper-harcot/reports/studies/first-readout-sweep-20261118T010315Z
C=$V/harcot_clone
rm -rf $C && mkdir -p $C/cells
for CELL in c003-2d4bb0cb c004-bd6ded51; do
  for RUN in $HARCOT/cells/$CELL/*/; do
    D=$C/cells/$CELL/$(basename $RUN)
    mkdir -p $D
    tar -C $RUN --exclude=./binaries -cf - . | tar -C $D -xf -
  done
done
echo "--- before restoring NPZs: parity on the clone (README claim: exits 1 when it compares nothing)"
$PY $H --blas-threads native parity --harcot-study $C --cells c003 c004 --out $V/harcot_clone_before.jsonl; echo "exit $?"
python3 - $C <<'EOF'
import glob, json, os, shutil, sys
C = sys.argv[1]
W = os.getcwd()
man = json.load(open(os.path.join(W, "reports/2026-12-01_lmu-equities-skill-study/binaries_manifest.json")))
by_id = {m["dataset_id"]: m["arcname"] for m in man["members"] if m["arcname"].endswith(".npz")}
for run in sorted(glob.glob(os.path.join(C, "cells", "*", "*"))):
    ds = json.load(open(os.path.join(run, "manifest.json")))["dataset"]["dataset_id"]
    os.makedirs(os.path.join(run, "binaries", "data"), exist_ok=True)
    shutil.copy2(os.path.join(W, "tmp/validation-r2-c/lmu-archive", by_id[ds]), os.path.join(run, "binaries", "data", ds + ".npz"))
    print("restored", os.path.relpath(run, C), "<-", by_id[ds])
EOF
echo "--- after restoring NPZs from the archive"
$PY $H --blas-threads native parity --harcot-study $C --cells c003 c004 --out $V/harcot_clone_parity.jsonl; echo "parity exit $?"
$PY $H --blas-threads native holdout-parity --harcot-study $C --cells c003 c004 --out $V/harcot_clone_holdout.jsonl; echo "holdout-parity exit $?"
