#!/usr/bin/env python3
"""
Line L1, part 5: work lists, the claim registry, the re-screening overlay and the working records part 5's processes share.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-11
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L1 part 5: plan Part 6; pre-registration v1.3,
        PR-5.1 and PR-5.6; reports/2026-12-03_lmu-skill-reevaluation/l1/protocol_part5.md, P5-2 to P5-8)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-10_lmu_reeval_l1_part4_tools.py (its commands are reused, pointed at part 5's files; it is
         not edited); util/ad-hoc/2026-12-10_lmu_reeval_l1_part4_common.py (the ONE bearing function);
         util/ad-hoc/2026-12-03_lmu_reeval_l1_fetch.py; util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py;
         tmp/reeval/l1/part5/CONVENTIONS_P5.txt;
         notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md

Run with ``python -I -B``. Subcommands (every file under tmp/reeval/l1/part5/, never committed):

  prep                         write worklists.json and the triage inputs (triage_input_<TAG>.tsv) from the committed
                               prisma.json (part 4 as its result review edited it)
  kept KEY [KEY ...]           where a kept key came from: each kept decision's query tag, title, identifiers, and the
                               abstract the saved OpenAlex record carries (offline; for P5-5's triage)
  s10count WORK --set-tag TAG --filter F --round N --tag NEWTAG
                               P5-A only: one OpenAlex metadata query (works citing WORK, one result per page) logging
                               the count of ALL its citers for a keyword-filtered forward set (v1.3 ruling S10;
                               protocol_part5.md P5-2), its UTC recorded in tmp/reeval/l1/part5/P5-A/s10_counts.jsonl
  claim, owner, lookup, rescreen, ft, nr, routekey, add
                               part 4's commands (util/ad-hoc/2026-12-10_lmu_reeval_l1_part4_tools.py) pointed at part
                               5's files: claims_registry.jsonl, rescreen.jsonl, fulltext_decisions.jsonl,
                               not_retrieved.jsonl, route_keys.jsonl and <TAG>/additions.jsonl under tmp/reeval/l1/part5/,
                               --by one of the part-5 process tags

Only ``s10count`` makes a network request. No command changes a catalog entry. The pre-registration's sha256 is checked
(PR-0.3, PR-8.1).
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
import urllib.parse
from pathlib import Path
from typing import Any

_HERE = Path(__file__).resolve()


def _load(name: str, filename: str) -> Any:
    """Load a sibling ad-hoc module by path (the ad-hoc directory is not a package)."""
    spec = importlib.util.spec_from_file_location(name, _HERE.with_name(filename))
    if spec is None or spec.loader is None:
        raise SystemExit(f"cannot load {filename}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


T4 = _load("lmu_reeval_l1_part4_tools", "2026-12-10_lmu_reeval_l1_part4_tools.py")
T3 = T4.T3
C = T4.C
PART5 = C.L1_TMP / "part5"
PART5_PROCESS_TAGS = ("P5-A", "P5-R", "P5-J", "P5-K", "P5-S")
# Part 5 began at this UTC time (tmp/reeval/l1/LOG.md, T0): a query logged from it on is part 5's.
PART5_START = "2026-12-11T12:14:50Z"
S10_COUNTS = PART5 / "P5-A" / "s10_counts.jsonl"
# Part 4's commands write to these once rebound (protocol_part5.md P5-8: part 5's own registry and working files).
REBIND = {"PART4": PART5, "REGISTRY": PART5 / "claims_registry.jsonl", "OVERLAY": PART5 / "rescreen.jsonl",
          "FULLTEXT": PART5 / "fulltext_decisions.jsonl", "NOT_RETRIEVED": PART5 / "not_retrieved.jsonl",
          "ROUTE_KEYS": PART5 / "route_keys.jsonl", "PROCESS_TAGS": PART5_PROCESS_TAGS}
# P5-4: which fork takes which kept-never-sought round (protocol_part5.md P5-5); "db" = kept only by database searches.
KEPT_SPLIT = {"P5-J": ("1", "2", "db"), "P5-K": ("3", "4")}


def _abstract(work: dict[str, Any]) -> str:
    """The plain abstract of an OpenAlex work from its inverted index ("" when it carries none)."""
    inv = work.get("abstract_inverted_index") or {}
    slots: dict[int, str] = {}
    for word, positions in inv.items():
        for pos in positions:
            slots[pos] = word
    return " ".join(slots[i] for i in sorted(slots))


def _saved_works() -> dict[str, dict[str, Any]]:
    """Every OpenAlex work the saved query files hold (work id -> record), for offline triage."""
    out: dict[str, dict[str, Any]] = {}
    for path in sorted(C.SEARCH.glob("q_*.json")):
        try:
            with open(path, encoding="utf-8") as handle:
                data = json.load(handle)
        except (OSError, ValueError):
            continue
        if not isinstance(data, dict):
            continue
        for w in data.get("results") or []:
            wid = (w.get("id") or "").rsplit("/", 1)[-1]
            if wid and wid not in out:
                out[wid] = w
    return out


def _kept_decisions() -> dict[str, list[dict[str, Any]]]:
    """Each kept key's title-level kept decisions (query tag, utc, title, identifiers), earliest query first."""
    first_utc: dict[str, str] = {}
    for q in T3._queries():
        first_utc.setdefault(q["tag"], q["utc"])
    out: dict[str, list[dict[str, Any]]] = {}
    for tag, record in T3._screen_files().items():
        for d in record["decisions"]:
            if d.get("decision") == "kept" and d.get("key"):
                out.setdefault(d["key"], []).append({"tag": tag, "utc": first_utc.get(tag, ""), "i": d.get("i"), "title": d.get("title"), "ids": d.get("ids", {})})
    for rows in out.values():
        rows.sort(key=lambda r: r["utc"])
    return out


def cmd_prep(_: argparse.Namespace) -> int:
    with open(C.OUT / "prisma.json", encoding="utf-8") as handle:
        prisma = json.load(handle)
    rule = prisma["stopping_rule"]
    rounds = {str(r["round"]): r for r in rule["rounds"]}
    never = {n: list(r["kept_never_sought_keys"]) for n, r in rounds.items()}
    never["db"] = list(rule["never_sought_reconciliation"]["database_searches_only_keys"])
    kept = _kept_decisions()
    works = _saved_works()
    lists: dict[str, Any] = {"utc": C.utc_now(), "prereg": C.check_prereg(), "source": "reports/2026-12-03_lmu-skill-reevaluation/l1/prisma.json (part 4 as its result review edited it)",
                             "round5_seeds_before_step1": rounds["4"]["eligible_additions"],
                             "seeds_not_run": {n: rounds[n]["seeds_not_run"] for n in ("2", "3", "4")},
                             "kept_never_sought": {}, "split": {k: list(v) for k, v in KEPT_SPLIT.items()}}
    for tag, members in KEPT_SPLIT.items():
        rows = []
        for n in members:
            for key in never[n]:
                dec = (kept.get(key) or [{}])[0]
                wid = (dec.get("ids") or {}).get("openalex", "")
                w = works.get(wid, {})
                rows.append({"key": key, "round": n, "tag": dec.get("tag", ""), "title": dec.get("title") or w.get("title") or "", "openalex": wid, "doi": (dec.get("ids") or {}).get("doi", ""),
                             "year": w.get("publication_year"), "venue": ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or "", "abstract": _abstract(w)})
        lists["kept_never_sought"][tag] = rows
        out = PART5 / tag / f"triage_input_{tag}.tsv"
        out.parent.mkdir(parents=True, exist_ok=True)
        with open(out, "w", encoding="utf-8") as handle:
            handle.write("key\tround\tyear\ttitle\tvenue\tabstract (first 600 characters)\n")
            for r in rows:
                clean = [str(r[f] or "").replace("\t", " ").replace("\n", " ") for f in ("key", "round", "year", "title", "venue")]
                handle.write("\t".join(clean + [r["abstract"].replace("\t", " ").replace("\n", " ")[:600]]) + "\n")
        print(f"{tag}: {len(rows)} kept records never sought ({', '.join(members)}), {sum(1 for r in rows if r['abstract'])} with an abstract -> {C.rel(out)}")
    C.write_json(PART5 / "worklists.json", lists)
    print(f"worklists.json: round 5 seeds before step 1 {lists['round5_seeds_before_step1']}; seeds not run {[len(v) for v in lists['seeds_not_run'].values()]}")
    return 0


def cmd_kept(args: argparse.Namespace) -> int:
    kept = _kept_decisions()
    works = _saved_works() if args.abstract else {}
    for key in args.keys:
        for d in kept.get(key, []):
            wid = (d.get("ids") or {}).get("openalex", "")
            print(f"{key} | {d['tag']} #{d['i']} | {d['utc']} | {json.dumps(d.get('ids', {}))} | {d.get('title')}")
            if args.abstract and works.get(wid):
                print("   abstract: " + _abstract(works[wid])[:1500])
        if key not in kept:
            print(f"{key}: no kept title-level decision")
    return 0


def cmd_s10count(args: argparse.Namespace) -> int:
    params = {"filter": f"cites:{args.work}", "per-page": 1, "select": "id"}
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
    result = C.http_get(url)
    count = None
    if result["status"] == 200:
        count = (json.loads(result["body"]).get("meta") or {}).get("count")
    raw = C.SEARCH / f"s10count_{args.tag}.json"
    raw.write_bytes(result["body"] if isinstance(result["body"], bytes) else str(result["body"]).encode("utf-8"))
    record = {"utc": result["utc"], "by": "P5-A", "tag": args.tag, "work": args.work, "set_tag": args.set_tag, "filter": args.filter, "round": args.round,
              "all_citers": count, "status": result["status"], "url": url, "raw_file": C.rel(raw), "raw_sha256": C.sha256_file(raw),
              "rule": "v1.3 PR-5.6, ruling S10 of 2026-12-10T22:53:54Z; protocol_part5.md P5-2 (a count taken at part 5's time, not at the set's own query)"}
    refused = T3._locked_append(S10_COUNTS, [record], lambda existing, rec: "")
    if refused:
        raise SystemExit("; ".join(refused))
    print(f"{args.tag}: {args.work} all citers {count} (HTTP {result['status']}, {result['utc']})")
    return 0


def main(argv: list[str] | None = None) -> int:
    C.check_prereg()
    argv = list(sys.argv[1:] if argv is None else argv)
    for name, value in REBIND.items():
        setattr(T4, name, value)
    if not argv or argv[0] not in ("prep", "kept", "s10count"):
        return int(T4.main(argv))
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prep")
    p.set_defaults(func=cmd_prep)
    p = sub.add_parser("kept")
    p.add_argument("keys", nargs="+")
    p.add_argument("--abstract", action="store_true")
    p.set_defaults(func=cmd_kept)
    p = sub.add_parser("s10count")
    p.add_argument("work")
    p.add_argument("--set-tag", dest="set_tag", required=True)
    p.add_argument("--filter", required=True)
    p.add_argument("--round", type=int, required=True)
    p.add_argument("--tag", required=True)
    p.set_defaults(func=cmd_s10count)
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
