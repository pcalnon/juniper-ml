#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/probe_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Count archived phase-12 and phase-16 probe files in util/ad-hoc/ for each tree listing given."""
import re
import sys

for listing in sys.argv[1:]:
    with open(listing, encoding="utf-8") as fh:
        paths = [ln.rstrip("\n") for ln in fh if ln.strip()]
    ad = [p[len("util/ad-hoc/"):] for p in paths if p.startswith("util/ad-hoc/") and "/" not in p[len("util/ad-hoc/"):]]
    p12 = [n for n in ad if "phase12" in n and n.endswith(".py")]
    p12_passes = [n for n in p12 if "ledger_round" in n]
    p16_rnn_py = [n for n in ad if re.search(r"_phase16_r\d+_", n) and n.endswith(".py")]
    p16_rnn_bash = [n for n in ad if re.search(r"_phase16_r\d+_", n) and n.endswith(".bash")]
    p16_other_py = [n for n in ad if "_phase16_" in n and n.endswith(".py") and not re.search(r"_phase16_r\d+_", n)]
    r30 = [n for n in p16_rnn_py if "_phase16_r30_" in n]
    r30a = [n for n in r30 if "_r30_a_" in n]
    r30b = [n for n in r30 if "_r30_b_" in n]
    r30o = [n for n in r30 if "_r30_o_" in n]
    print(f"{listing.rsplit('/', 1)[-1]}: phase12 .py={len(p12)} (passes {len(p12_passes)}, others {len(p12) - len(p12_passes)}); "
          f"phase16_rNN .py={len(p16_rnn_py)}; phase16_rNN .bash={len(p16_rnn_bash)}; phase16 other .py={len(p16_other_py)}; "
          f"r30 .py={len(r30)} (a {len(r30a)}, b {len(r30b)}, o {len(r30o)})")
    print("   sum 182-style:", len(p12) - len(p12_passes) + len(p16_rnn_py))
    print("   r30 a_f6/a_f7:", sum(1 for n in r30a if "_r30_a_f6_" in n), sum(1 for n in r30a if "_r30_a_f7_" in n))
