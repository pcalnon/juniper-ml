#!/usr/bin/env python
# ---------------------------------------------------------------------------
# Project     : Juniper
# Sub-Project : juniper-ml (ad-hoc)
# Application : canopy E2E validation arc
# Author      : Paul Calnon
# License     : MIT License
# Created     : 2026-10-10
# Status      : ad-hoc — known-answer check of one instrument repair; RETAINED as provenance (owner policy 2026-08-25)
# ---------------------------------------------------------------------------
"""Known answers for item 24's repair: the release trace and the replay must refuse a lane log they misread.

Item 24 of the canopy E2E ledger asked that ``2026-10-05_f058_census_v2_release_trace.py`` and
``2026-10-05_f058_watchdog_alias_replay.py`` compare a walk of the lane records in push order with their type
selection and exit 2 on any difference, and that the trace's ``--self-test`` refuse a transcript with an
alternation break (round 3 of Phase 11's review, Lane 11-R3B). Both were added in round 1 of Phase 12's review.
This builds two copies of a census transcript and runs each reader on all three:

  retype   the first innermost disable and its enable re-typed as non-thunk records: no alternation break, so
           only the push-order comparison can see it. Both readers must exit 2, and ``--self-test`` must refuse.
  drop     the first innermost disable dropped: an alternation break and a push-order difference. Both readers
           must exit 2, and ``--self-test`` must refuse.
  original both readers exit 0; ``--self-test`` exits 0 on a transcript that can build all seven cases.

The copies are written to a temporary directory and removed. Run from the juniper-ml root:

    python3 -B util/ad-hoc/2026-10-10_push_order_repair_known_answers.py [transcript.json]

Exit 0 only if every reader gives its known answer on every copy.
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

DEFAULT = "reports/e2e-canopy-2026-09-02/f058-census-v2/2026-10-05_census_live.json"
TRACE = "util/ad-hoc/2026-10-05_f058_census_v2_release_trace.py"
REPLAY = "util/ad-hoc/2026-10-05_f058_watchdog_alias_replay.py"
QUICK = ["--periods", "5000", "--step", "100", "--seeds", "2"]


def mutate(d, mode):
    lane = d["raw"]["lane"]
    inner = [i for _t, i in sorted((r[0], i) for i, r in enumerate(lane) if r[3] in ("", "SET_LAYOUT"))]
    dis = next(i for i in inner if lane[i][1] is False and lane[i][2] is True and lane[i][3] == "")
    en = next(i for i in inner if lane[i][0] >= lane[dis][0] and lane[i][1] is True and lane[i][2] is False and lane[i][3] == "")
    if mode == "retype":
        lane[dis][3] = lane[en][3] = "Callbacks.Mutated"
    else:
        del lane[dis]
    return dis, en


def rc(*args):
    return subprocess.run([sys.executable, "-B", *map(str, args)], capture_output=True, text=True).returncode


def main() -> int:
    src = Path(sys.argv[1] if len(sys.argv) > 1 else DEFAULT)
    ok = True
    with tempfile.TemporaryDirectory() as tmp:
        cases = [("original", src, 0)]
        for mode in ("retype", "drop"):
            d = json.loads(src.read_text(encoding="utf-8"))
            dis, en = mutate(d, mode)
            p = Path(tmp) / f"{mode}.json"
            p.write_text(json.dumps(d), encoding="utf-8")
            print(f"{mode}: records {dis} (disable) and {en} (its enable)")
            cases.append((mode, p, 2))
        for name, path, want in cases:
            got = (rc(TRACE, path), rc(REPLAY, path, *QUICK), rc(TRACE, path, "--self-test"))
            good = got == (want, want, want)
            ok &= good
            print(f"{name}: release trace exit {got[0]}, replay exit {got[1]}, --self-test exit {got[2]}; expected {want} each -> {good}")
    print("KNOWN ANSWERS PASS" if ok else "KNOWN ANSWERS FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
