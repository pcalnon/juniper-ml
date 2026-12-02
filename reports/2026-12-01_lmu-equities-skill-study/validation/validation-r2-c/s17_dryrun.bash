#!/usr/bin/env bash
# Round-2 lane c: README sections 1 and 7, the suite runs, replaced by `run_suite.py --dry-run` (validates and prints
# the plan; launches and writes nothing). Each suite three ways:
#   a) CACHE = the README's first form ($HOME/.local/state/juniper-harcot/equities-cache), JUNIPER_EXP_PROJECT_DIR unset
#   b) the same with JUNIPER_EXP_PROJECT_DIR=/home/pcalnon/Development/python/Juniper (the README's worktree advice)
#   c) CACHE = the README's alternative "tmp/lmu-archive/equities-cache" (here tmp/validation-r2-c/lmu-archive/...)
set -u
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/streamed-gathering-pretzel || exit 9
V=tmp/validation-r2-c/dryrun
mkdir -p $V
PY=/opt/miniforge3/envs/JuniperCascor1/bin/python
for SU in l1-lookback-datasets c0-confirmation-mint c1-confirmation-2015-2022 c3-confirmation-2019-2026; do
  CACHE="$HOME/.local/state/juniper-harcot/equities-cache"
  env -u JUNIPER_EXP_PROJECT_DIR $PY util/experiments/run_suite.py --suite util/experiments/suites/lmu-equities/$SU.yaml --shared-equities-cache "$CACHE" --dry-run > $V/$SU.a.out 2>&1
  echo "$SU a) exit $? lines $(wc -l < $V/$SU.a.out)"
  JUNIPER_EXP_PROJECT_DIR=/home/pcalnon/Development/python/Juniper $PY util/experiments/run_suite.py --suite util/experiments/suites/lmu-equities/$SU.yaml --shared-equities-cache "$CACHE" --dry-run > $V/$SU.b.out 2>&1
  echo "$SU b) exit $? lines $(wc -l < $V/$SU.b.out)"
  CACHE=tmp/validation-r2-c/lmu-archive/equities-cache
  env -u JUNIPER_EXP_PROJECT_DIR $PY util/experiments/run_suite.py --suite util/experiments/suites/lmu-equities/$SU.yaml --shared-equities-cache "$CACHE" --dry-run > $V/$SU.c.out 2>&1
  echo "$SU c) exit $?: $(head -c 300 $V/$SU.c.out)"
  # the suite dir in the printed plan carries a timestamp; drop it before comparing a) with b)
  sed -E 's/[0-9]{8}T[0-9]{6}Z//g' $V/$SU.a.out > $V/$SU.a.norm
  sed -E 's/[0-9]{8}T[0-9]{6}Z//g' $V/$SU.b.out > $V/$SU.b.norm
  cmp -s $V/$SU.a.norm $V/$SU.b.norm && echo "$SU a) == b) after dropping timestamps" || { echo "$SU a) != b):"; diff $V/$SU.a.norm $V/$SU.b.norm | head -6; }
  head -2 $V/$SU.a.out
done
