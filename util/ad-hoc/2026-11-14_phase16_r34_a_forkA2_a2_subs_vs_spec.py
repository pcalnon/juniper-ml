#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkA2/a2_subs_vs_spec.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork A2: are the frozen pass's 22 substitutions exactly the 22 blocks of the built spec that a2_windows.py checked?

Imports the pass from ../ref_1e5a (module-level constants only; its main() is not called) and compares each SUBS
entry's file, old text and new text with the built spec's block (in/r34_pre_spec.txt), the record constant appended
where the block's last new line is {{+ R34_PRE_RECORD}}. Also checks each block's comment against the pass's
"# ==== " comment lines, in order, and that applying the 22 substitutions to 4963cb52's four files gives 1e5ac104's.
"""
import importlib.util
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import a2_windows as w  # noqa: E402

PASS = HERE.parent / "ref_1e5a" / "util/ad-hoc/2026-11-13_phase16_ledger_round34_prelaunch_corrections.py"
spec = importlib.util.spec_from_file_location("pass_r34_pre", PASS)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
built = w.parse_built(HERE / "in" / "r34_pre_spec.txt")
paths = {v: k for k, v in w.FILES.items()}
ok = 0
for k, ((path, old, new), blk) in enumerate(zip(mod.SUBS, built), 1):
    exp_old = "\n".join(blk["old"])
    exp_new = "\n".join(blk["new"]) + (mod.R34_PRE_RECORD if blk["tail"] else "")
    same = paths[path] == blk["head"][1] and old == exp_old and new == exp_new
    ok += same
    if not same:
        print(f"[{k}] DIFFERS: file {paths[path]} vs {blk['head'][1]}; old {old == exp_old}; new {new == exp_new}")
print(f"substitutions equal to the built spec's blocks: {ok} of {len(mod.SUBS)} (spec blocks {len(built)})")
comments = re.findall(r"^    # ==== (.*)$", PASS.read_text(encoding="utf-8"), flags=re.M)
print("comments in the pass:", len(comments), "; equal to the spec's, in order:", comments == [b["comment"] for b in built])
texts = {c: "\n".join(w.OLD[c]) for c in w.FILES}
for path, old, new in mod.SUBS:
    c = paths[path]
    assert texts[c].count(old) == 1
    texts[c] = texts[c].replace(old, new, 1)
print("applied to 4963cb52's files gives 1e5ac104's:", {c: texts[c] == "\n".join(w.NEW[c]) for c in w.FILES})
