#!/usr/bin/env bash
# Round-2 lane b: run the UNMODIFIED rerun_late_evidence.bash with PY = fake_py.bash (one deliberate difference in
# null_reference_ticker_dev.json) and report its exit status. Run from the worktree root.
chmod +x /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/streamed-gathering-pretzel/tmp/validation-r2-b/fake_py.bash
export PY=/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/streamed-gathering-pretzel/tmp/validation-r2-b/fake_py.bash
bash util/ad-hoc/2026-12-02_lmu_equities_rerun_late_evidence.bash tmp/validation-r2-b/rerun_fake
echo "rerun_late_evidence.bash exit status: $?"
