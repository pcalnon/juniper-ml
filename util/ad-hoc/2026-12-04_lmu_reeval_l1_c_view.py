#!/usr/bin/env python3
"""
Compact, read-only view of a logged L1 query's hits for title-level screening (snowballing rounds 2 and later).

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-04
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L1 part 2, item C: snowballing and priority 2)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py; util/ad-hoc/2026-12-03_lmu_reeval_l1_fetch.py (it makes and
         logs the queries, and records the screens); tmp/reeval/briefs/L1_PART2.md (item C)

Run with ``python -I -B``. Reads tmp/reeval/l1/search/queries.jsonl (the hits of the query TAG as logged) and every
earlier screen_*.json, and prints one short line per hit: index, year, first author, title, and a flag naming the
earlier screen that already decided the same record (shared identifier or normalised title), with that decision, so a
repeat can be screened as E-DUP. Writes nothing.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

_COMMON = Path(__file__).resolve().with_name("2026-12-03_lmu_reeval_l1_common.py")


def load_common() -> Any:
    """Load the shared helpers by path (the ad-hoc directory is not a package)."""
    spec = importlib.util.spec_from_file_location("lmu_reeval_l1_common", _COMMON)
    if spec is None or spec.loader is None:
        raise SystemExit(f"cannot load {_COMMON}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


C = load_common()


def earlier_decisions(tag: str) -> dict[str, str]:
    """Label -> 'tag:decision' for every record decided in a screen other than TAG's (identifiers and titles)."""
    seen: dict[str, str] = {}
    for path in sorted(C.SEARCH.glob("screen_*.json")):
        record = json.loads(path.read_text(encoding="utf-8"))
        if record["tag"] == tag:
            continue
        for d in record["decisions"]:
            label = f"{record['tag']}:" + (f"kept={d.get('key')}" if d["decision"] == "kept" else d.get("reason", "?"))
            for value in (d.get("ids") or {}).values():
                seen.setdefault(f"id:{str(value).lower()}", label)
            if d.get("title"):
                seen.setdefault("t:" + C.norm_title(d["title"]), label)
    return seen


def main(argv: list[str] | None = None) -> int:
    C.check_prereg()
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("tag")
    parser.add_argument("--width", type=int, default=95)
    args = parser.parse_args(argv)
    queries = [json.loads(x) for x in (C.SEARCH / "queries.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    entry = [q for q in queries if q["tag"] == args.tag]
    if not entry:
        raise SystemExit(f"no logged query {args.tag}")
    hits = entry[-1]["hits"]
    seen = earlier_decisions(args.tag)
    n_seen = 0
    for i, h in enumerate(hits, 1):
        labels = [f"id:{str(h[k]).lower()}" for k in ("arxiv", "doi", "openalex", "s2") if h.get(k)]
        labels.append("t:" + C.norm_title(h.get("title") or ""))
        flag = next((seen[x] for x in labels if x in seen), "")
        n_seen += bool(flag)
        author = (h.get("first_author") or "?").split()[-1][:12]
        print(f"{i}|{h.get('year') or '?'}|{author}|{(h.get('title') or '')[: args.width]}" + (f" [SEEN {flag}]" if flag else ""))
    print(f"{args.tag}: {len(hits)} hits, {n_seen} already decided in an earlier screen; total reported {entry[-1].get('total_reported')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
