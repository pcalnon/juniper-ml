#!/usr/bin/env bash
# Round-2 lane c: negative tests of the README's guard claims.
#  a) rehome registry: "exits 1 naming any file that is missing or differs" (one NPZ corrupted, one deleted)
#  b) rehome suite: a run dir absent from the cells root
#  c) sweep: "refuses to resume into records written by another harness version unless given --allow-foreign-resume"
#  d) compare script: an EXTRA fresh task, and a fresh file holding a SUBSET of the committed tasks
set -u
export GIT_OPTIONAL_LOCKS=0 PYTHONDONTWRITEBYTECODE=1
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/streamed-gathering-pretzel || exit 9
V=tmp/validation-r2-c
N=$V/neg; rm -rf $N; mkdir -p $N/archive
PY=/opt/miniforge3/envs/JuniperCascor1/bin/python
R=reports/2026-12-01_lmu-equities-skill-study
H=util/ad-hoc/2026-12-01_lmu_equities_harness.py
echo "=== a) rehome registry with one corrupted and one missing NPZ"
cp -rp $V/lmu-archive/datasets $N/archive/
printf 'x' >> $N/archive/datasets/aapl_2015-2022_lb8__equities_seq-6.0.0-edc519de0e86a01c.npz
rm $N/archive/datasets/sector5_2017-2024_lb256__equities_seq-6.0.0-0c732d7226389b53.npz
python3 util/ad-hoc/2026-12-01_lmu_equities_rehome.py registry --archive-root $N/archive --manifest $R/binaries_manifest.json --registry $R/datasets.json --out $N/should_not_exist.json
echo "exit $?; out written: $([ -e $N/should_not_exist.json ] && echo yes || echo no)"
echo "=== b) rehome suite with one run dir removed"
mkdir -p $N/cells && tar -xzf $R/service/suites/lmu-equities-c3-confirmation-2019-2026-20261202T013704Z/cells.tar.gz -C $N/cells
rm -rf $N/cells/cells/c005-327cd75f
python3 util/ad-hoc/2026-12-01_lmu_equities_rehome.py suite --cells-root $N/cells/cells --suite-registry $R/service/suites/lmu-equities-c3-confirmation-2019-2026-20261202T013704Z/registry.jsonl --out $N/cells/registry.jsonl
echo "exit $?"
echo "=== c) sweep resume into a file another harness version wrote"
gzip -dc $R/results/g06_confirmation.jsonl.gz > $N/g06_foreign.jsonl
$PY $H sweep --registry $V/datasets_confirmation.rehomed.json --grid $R/grids/g06_confirmation.json --out $N/g06_foreign.jsonl --dry-run
echo "exit $? (no flag)"
$PY $H sweep --registry $V/datasets_confirmation.rehomed.json --grid $R/grids/g06_confirmation.json --out $N/g06_foreign.jsonl --dry-run --allow-foreign-resume
echo "exit $? (--allow-foreign-resume)"
echo "=== d) compare script edge cases"
cp $V/g06_confirmation.jsonl $N/g06_plus_extra.jsonl
python3 -c "
import json, sys
r = json.loads(open(sys.argv[1]).readline()); r['task_id'] = 'ffffffffffffffff'; r['result']['cv_r2'] = 123.0
open(sys.argv[1], 'a').write(json.dumps(r) + '\n')" $N/g06_plus_extra.jsonl
python3 util/ad-hoc/2026-12-02_lmu_equities_compare_results.py $N/g06_plus_extra.jsonl $R/results/g06_confirmation.jsonl.gz
echo "exit $? (fresh file with one EXTRA task that is not in the committed file)"
head -20 $V/g06_confirmation.jsonl > $N/g06_subset.jsonl
python3 util/ad-hoc/2026-12-02_lmu_equities_compare_results.py $N/g06_subset.jsonl $R/results/g06_confirmation.jsonl.gz
echo "exit $? (fresh file holding a subset)"
