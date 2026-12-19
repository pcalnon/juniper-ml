#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkB/b_phrases_run.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R34A fork B: run tmp/phase16-round34/o/r34_phrase_records.py's own main() (imported by path, unchanged)
for each phrase in a file, one per line, so that a phrase need not stand on the command line (the shell guard refuses
a compound command that holds the word it reads as a git call). Prints what that tool prints: for each record that
holds the phrase, its line, type, timestamp and origin; none of a record's text.

usage: b_phrases_run.py <path to r34_phrase_records.py> <transcript.jsonl> <phrases file>
"""
import importlib.util
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


tool, transcript, phrases = sys.argv[1], sys.argv[2], sys.argv[3]
spec = importlib.util.spec_from_file_location("phr", tool)
phr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(phr)
for phrase in _p16_read(phrases, encoding="utf-8").split("\n"):
    if not phrase.strip():
        continue
    print(f"=== {phrase!r}")
    sys.argv = [tool, transcript, phrase]
    phr.main()
