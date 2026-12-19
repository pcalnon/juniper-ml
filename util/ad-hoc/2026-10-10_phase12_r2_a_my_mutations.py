# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 2 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R2A.LFK2b7/bin/my_mutations.py
# Written by Lane 12-R2A (measurement re-creation, on round 1's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round2.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""My own mutations of census v2 transcripts, to test whether the push-order comparison catches changes carried only
by non-thunk records (and does not fire on a harmless edit). Runs the release trace (report and --self-test) and the
replay (quick) from a tree on each mutated copy.

usage: python3 -B my_mutations.py <tree root> <scratch dir> <transcript> [<transcript> ...]
"""
import copy
import json
import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1]).resolve()
scratch = Path(sys.argv[2]).resolve()
scratch.mkdir(parents=True, exist_ok=True)
TRACE = root / "util/ad-hoc/2026-10-05_f058_census_v2_release_trace.py"
REPLAY = root / "util/ad-hoc/2026-10-05_f058_watchdog_alias_replay.py"
QUICK = ["--periods", "5000", "--step", "100", "--seeds", "2"]


def inner_idx(lane):
    return [i for _t, i in sorted((r[0], i) for i, r in enumerate(lane) if r[3] in ("", "SET_LAYOUT"))]


def m_insert_pair(d):
    """M1: insert a disable+enable pair, both non-thunk (ON_PROP_CHANGE), just before the 10th innermost disable."""
    lane = d["raw"]["lane"]
    inner = inner_idx(lane)
    dis = [i for i in inner if lane[i][1] is False and lane[i][2] is True and lane[i][3] == ""]
    k = dis[min(9, len(dis) - 1)]
    t = lane[k][0] - 50
    lane[k:k] = [[t, False, True, "ON_PROP_CHANGE"], [t + 20, True, False, "ON_PROP_CHANGE"]]
    return f"inserted non-thunk disable/enable at array index {k}, {k + 1} (t {t}, {t + 20})"


def m_retype_mid(d):
    """M2: re-type a MIDDLE innermost disable and its enable (not the first, which self-test (f) uses)."""
    lane = d["raw"]["lane"]
    inner = inner_idx(lane)
    dis = [i for i in inner if lane[i][1] is False and lane[i][2] is True and lane[i][3] == ""]
    a = dis[len(dis) // 2]
    en = next(i for i in inner if lane[i][0] >= lane[a][0] and lane[i][1] is True and lane[i][2] is False and lane[i][3] == "")
    lane[a][3] = lane[en][3] = "Callbacks.UpdateProps"
    return f"re-typed records {a} and {en}"


def m_backdate(d):
    """M3: the innermost record of a change made non-thunk and an ENCLOSING re-log of it made a thunk: the type
    selection then reads the change at the enclosing record's earlier entry time, with no alternation break."""
    lane = d["raw"]["lane"]
    inner = inner_idx(lane)
    dis = [i for i in inner if lane[i][1] is False and lane[i][2] is True and lane[i][3] == ""]
    for a in dis[len(dis) // 3:]:
        # the next record in push order that re-logs the same change (same before/after), enclosing it
        if a + 1 < len(lane) and lane[a + 1][1] is False and lane[a + 1][2] is True and lane[a + 1][3] not in ("", "SET_LAYOUT") and lane[a + 1][0] < lane[a][0]:
            old = lane[a + 1][3]
            lane[a][3], lane[a + 1][3] = "Callbacks.UpdateProps", ""
            return f"innermost {a} re-typed non-thunk, enclosing {a + 1} ({old}) re-typed as a thunk, {lane[a][0] - lane[a + 1][0]} ms earlier"
    return None


def m_harmless(d):
    """M0 (control): rename the types of an enclosing (non-thunk) record to another non-thunk string. No change moves."""
    lane = d["raw"]["lane"]
    for i, r in enumerate(lane):
        if r[3] not in ("", "SET_LAYOUT"):
            r[3] = r[3] + "+Callbacks.Harmless"
            return f"renamed record {i}'s non-thunk types"
    return None


def rc(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=str(root))
    tail = [l for l in (r.stdout + r.stderr).splitlines() if "push-order" in l or "!!" in l or "REFUSED" in l]
    return r.returncode, tail


for tp in sys.argv[3:]:
    src = json.loads(Path(tp).read_text())
    print("==", Path(tp).name)
    for name, fn in (("M0 harmless", m_harmless), ("M1 insert pair", m_insert_pair), ("M2 retype middle pair", m_retype_mid), ("M3 backdate", m_backdate)):
        d = copy.deepcopy(src)
        what = fn(d)
        if what is None:
            print(f"  {name}: cannot build")
            continue
        p = scratch / f"{Path(tp).stem}.{name.split()[0]}.json"
        p.write_text(json.dumps(d))
        t = rc([sys.executable, "-B", str(TRACE), str(p)])
        s = rc([sys.executable, "-B", str(TRACE), str(p), "--self-test"])
        r = rc([sys.executable, "-B", str(REPLAY), str(p), *QUICK])
        print(f"  {name}: {what}\n     trace exit {t[0]}, self-test exit {s[0]}, replay exit {r[0]}")
        for l in t[1][:3] + s[1][:1] + r[1][:1]:
            print("       ", l[:200])
