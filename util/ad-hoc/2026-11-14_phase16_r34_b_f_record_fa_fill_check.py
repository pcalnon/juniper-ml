#!/usr/bin/env python3
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_record/fa_fill_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Item 6(a): check that each *_filled source is its source with only the @@NAME@@ fills applied (final values plus
the gate script's two figures), and that the record's filled source is part1 + part2 joined; list where each fill
name occurs. Reads tmp/phase16-round34/orch/ only.
"""
import json
import os
import re
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


ORCH = str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round34/orch"


def rd(name):
    return _p16_read(os.path.join(ORCH, name), encoding="utf-8")


def main():
    vals = json.loads(rd("r34_pre_values_final.json"))
    vals.update({"PRPATHS": "2,197", "LINKFILES": "1,781"})
    for src, filled in [
        ("r34_pre_src_h1025.txt", "r34_pre_src_h1025_filled.txt"),
        ("r34_pre_src_ledger.txt", "r34_pre_src_ledger_filled.txt"),
        ("r34_pre_src_rest.txt", "r34_pre_src_rest_filled.txt"),
        ("r34_pre_doc_src.txt", "r34_pre_doc_src_filled.txt"),
    ]:
        s, f = rd(src), rd(filled)
        names = sorted(set(re.findall(r"@@([A-Z0-9_]+)@@", s)))
        out = s
        for n in names:
            out = out.replace("@@" + n + "@@", vals.get(n, "<<NO VALUE " + n + ">>"))
        print(f"{src}: fill names {names}; filled copy equals source+fills: {out == f}; leftover markers in filled: {re.findall(r'@@[A-Z0-9_]+@@', f)}")
    tmpl = rd("r34_pre_record_src_tmpl.txt")
    p1, p2 = rd("r34_pre_record_part1.txt"), rd("r34_pre_record_part2.txt")
    names = sorted(set(re.findall(r"@@([A-Z0-9_]+)@@", tmpl)))
    print(f"record template: {len(tmpl)} chars; part1 {len(p1)}, part2 {len(p2)}; template == part1 + part2: {tmpl == p1 + p2}; fill names {names}")
    out = tmpl
    for n in names:
        out = out.replace("@@" + n + "@@", vals.get(n, "<<NO VALUE " + n + ">>"))
    f = rd("r34_pre_record_src_filled.txt")
    print(f"record filled equals template+fills: {out == f}; leftover: {re.findall(r'@@[A-Z0-9_]+@@', f)}")
    used = set()
    for name in ("r34_pre_src_h1025.txt", "r34_pre_src_ledger.txt", "r34_pre_src_rest.txt", "r34_pre_doc_src.txt", "r34_pre_record_src_tmpl.txt"):
        used |= set(re.findall(r"@@([A-Z0-9_]+)@@", rd(name)))
    print(f"fill names used in the five sources: {len(used)}: {sorted(used)}")
    print(f"values-file keys not used: {sorted(set(vals) - used)}; used without a value: {sorted(used - set(vals))}")


if __name__ == "__main__":
    main()
