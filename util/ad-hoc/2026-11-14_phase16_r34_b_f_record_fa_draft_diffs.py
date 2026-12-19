#!/usr/bin/env python3
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_record/fa_draft_diffs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Item 6(a): diff each fork draft with the orchestrator's working copy, word by word.

Reads only files under tmp/phase16-round34/orch/ (read-only); prints the differing word runs.
"""
import difflib
import hashlib
import os
import sys
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


ORCH = str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round34/orch"
PAIRS = [
    ("fork_pre/pre_src_h1025.txt", "r34_pre_src_h1025.txt"),
    ("fork_pre/pre_src_ledger.txt", "r34_pre_src_ledger.txt"),
    ("fork_pre/pre_src_rest.txt", "r34_pre_src_rest.txt"),
    ("fork_pre/pre_record_part1.txt", "r34_pre_record_part1.txt"),
    ("fork_pre/pre_record_part2.txt", "r34_pre_record_part2.txt"),
    ("fork_pre/pre_doc_src.txt", "r34_pre_doc_src.txt"),
    ("fork_pre/pre_banner_src.txt", "r34_pre_banner_src.txt"),
]


def sha(p):
    with open(p, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:12]


def main():
    for a, b in PAIRS:
        pa, pb = os.path.join(ORCH, a), os.path.join(ORCH, b)
        ta = _p16_read(pa, encoding="utf-8")
        tb = _p16_read(pb, encoding="utf-8")
        sta, stb = os.stat(pa), os.stat(pb)
        print("=" * 100)
        print(f"{a} ({len(ta)} chars, sha {sha(pa)}, mtime {int(sta.st_mtime)})")
        print(f"{b} ({len(tb)} chars, sha {sha(pb)}, mtime {int(stb.st_mtime)})")
        if ta == tb:
            print("IDENTICAL")
            continue
        wa, wb = ta.split(" "), tb.split(" ")
        sm = difflib.SequenceMatcher(None, wa, wb, autojunk=False)
        n = 0
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal":
                continue
            n += 1
            ctx_before = " ".join(wa[max(0, i1 - 12):i1])
            ctx_after = " ".join(wa[i2:i2 + 12])
            print(f"--- edit {n}: {tag}")
            print(f"    before: ...{ctx_before}")
            print(f"    DRAFT : [{' '.join(wa[i1:i2])}]")
            print(f"    FINAL : [{' '.join(wb[j1:j2])}]")
            print(f"    after : {ctx_after}...")
        print(f"edits: {n}")


if __name__ == "__main__":
    sys.exit(main())
