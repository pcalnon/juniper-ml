#!/usr/bin/env python3
"""
Compare a fresh harness sweep with a committed results file of the LMU x equities study, task by task.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-02
Status: ad-hoc -- investigation (LMU equities skill study, round-1 corrections)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md (Part B.5, Part J)

Two records are equal when their whole ``result`` is equal except ``seconds`` (wall-clock); an error record compares as
its error. Records are paired by ``task_id`` (a hash of the dataset checksum and the configuration), or, for a holdout
record (it has none), by its dataset and configuration. Every copy of a task that ran more than once must agree.
Exits 1 when anything differs, when a committed task is missing from the fresh file or the fresh file holds a task the
committed one does not, or when nothing was compared. Standard library only. Usage:

    python3 util/ad-hoc/2026-12-02_lmu_equities_compare_results.py FRESH.jsonl COMMITTED.jsonl[.gz]
"""

from __future__ import annotations

import gzip
import json
import sys


def key(rec: dict) -> str:
    """A sweep record's task_id; a holdout record (it has none) is keyed by its dataset and configuration (round 2)."""
    return rec.get("task_id") or json.dumps({"dataset": rec["dataset"], "cfg": rec["cfg"]}, sort_keys=True)


def load(p: str) -> dict:
    """key -> EVERY record of it: a task run twice must agree with itself too (round-2 lane b: a dict keyed by
    task_id kept only the last copy, so a wrong first copy passed)."""
    opener = gzip.open if p.endswith(".gz") else open
    out: dict[str, list] = {}
    with opener(p, "rt") as fh:
        for line in fh:
            if line.strip():
                rec = json.loads(line)
                out.setdefault(key(rec), []).append(rec)
    return out


def strip(res: dict) -> dict:
    out = dict(res)
    out.pop("seconds", None)
    return out


def main() -> int:
    new, old = load(sys.argv[1]), load(sys.argv[2])
    common = sorted(set(new) & set(old))
    missing = sorted(set(old) - set(new))
    extra = sorted(set(new) - set(old))

    def outcome(rec: dict) -> str:  # an error record compares as its error, not as a KeyError
        ok = rec.get("ok", "result" in rec)  # holdout records carry a result and no "ok" key
        return json.dumps(strip(rec["result"]) if ok else {"error": rec.get("error")}, sort_keys=True)

    differ = [t for t in common if len({outcome(r) for r in new[t] + old[t]}) > 1]
    versions_new = sorted({(r.get("fingerprint") or {}).get("harness_sha256", "none")[:12] for rs in new.values() for r in rs})
    versions_old = sorted({(r.get("fingerprint") or {}).get("harness_sha256", "none")[:12] for rs in old.values() for r in rs})
    print(f"{sys.argv[2]}: committed {len(old)} task(s) in {sum(map(len, old.values()))} record(s), fresh {len(new)} in {sum(map(len, new.values()))}, compared {len(common)}, differ {len(differ)}, missing {len(missing)}, extra {len(extra)}; harness fresh {versions_new}, committed {versions_old}")
    for t in differ[:10]:
        print("  DIFF", t[:60], new[t][0]["dataset"], json.dumps(new[t][0]["cfg"], sort_keys=True))
    for t in extra[:10]:
        print("  EXTRA", t[:60], new[t][0]["dataset"], json.dumps(new[t][0]["cfg"], sort_keys=True))
    return 1 if differ or missing or extra or not common else 0


if __name__ == "__main__":
    raise SystemExit(main())
