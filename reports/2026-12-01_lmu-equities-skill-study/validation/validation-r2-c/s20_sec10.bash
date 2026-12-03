#!/usr/bin/env bash
# Round-2 lane c: README section 10, the corrections check.
#  1) as written, in this worktree (the committed registries' study-host paths resolve here);
#  2) "another host", emulated in a scratch checkout under tmp/validation-r2-c/scratch/: the committed registries'
#     paths are rewritten to a prefix that does not exist (what a host without the study's run roots sees), then
#     2a) the README's advice taken literally: the rehomed registry copied over datasets.json only;
#     2b) both registries replaced by their rehomed copies.
set -u
export PYTHONDONTWRITEBYTECODE=1
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/streamed-gathering-pretzel || exit 9
V=tmp/validation-r2-c
PY=/opt/miniforge3/envs/JuniperCascor1/bin/python
R=reports/2026-12-01_lmu-equities-skill-study
echo "=== 1) as written $(date -u +%H:%M:%SZ)"
$PY util/ad-hoc/2026-12-02_lmu_equities_note_corrections_check.py > $V/corrections_check_round1.txt
echo "exit $?"
cmp $V/corrections_check_round1.txt $R/validation/corrections_check_round1.txt && echo "corrections_check_round1.txt: BYTE"
echo "=== 2) scratch checkout"
SC=$V/scratch
rm -rf $SC && mkdir -p $SC/util/ad-hoc $SC/reports
cp -p util/ad-hoc/2026-12-02_lmu_equities_note_corrections_check.py util/ad-hoc/2026-12-01_lmu_equities_harness.py $SC/util/ad-hoc/
cp -rp $R $SC/reports/
python3 - $SC/$R <<'EOF'
import json, os, sys
d = sys.argv[1]
for name in ("datasets.json", "datasets_confirmation.json"):
    p = os.path.join(d, name)
    reg = json.load(open(p))
    for v in reg.values():
        v["path"] = "/nonexistent-study-host" + v["path"]
    json.dump(reg, open(p, "w"), indent=2, sort_keys=True)
print("scratch registries now point at /nonexistent-study-host/...")
EOF
echo "--- 2a) README advice literally: rehomed registry over datasets.json only"
cp $V/datasets.rehomed.json $SC/$R/datasets.json
$PY $SC/util/ad-hoc/2026-12-02_lmu_equities_note_corrections_check.py > $V/corrections_check_scratch_2a.txt 2> $V/corrections_check_scratch_2a.err
echo "exit $?"
tail -3 $V/corrections_check_scratch_2a.err
cmp $V/corrections_check_scratch_2a.txt $R/validation/corrections_check_round1.txt && echo "2a: BYTE"
echo "--- 2b) both registries rehomed"
cp $V/datasets_confirmation.rehomed.json $SC/$R/datasets_confirmation.json
$PY $SC/util/ad-hoc/2026-12-02_lmu_equities_note_corrections_check.py > $V/corrections_check_scratch_2b.txt 2> $V/corrections_check_scratch_2b.err
echo "exit $?"
tail -3 $V/corrections_check_scratch_2b.err
cmp $V/corrections_check_scratch_2b.txt $R/validation/corrections_check_round1.txt && echo "2b: BYTE"
echo "end $(date -u +%H:%M:%SZ)"
