#!/usr/bin/env python3
"""
Line L1, part 3: work lists, the claim registry and the re-screening overlay shared by part 3's processes.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-07
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L1 part 3: plan Part 6; pre-registration v1.1,
        PR-5.1 and PR-5.6; reports/2026-12-03_lmu-skill-reevaluation/l1/protocol_part3.md, P3-7 and P3-8)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py; util/ad-hoc/2026-12-03_lmu_reeval_l1_fetch.py;
         util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py; tmp/reeval/l1/part3/CONVENTIONS_P3.txt;
         notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md

Run with ``python -I -B``. Subcommands (every file under tmp/reeval/l1/part3/, never committed):

  prep                       write worklists.json: the records kept at screening and never sought, the reports not
                             retrieved, the records coded E-PRIORITY, the title-level E-TYPE codes on review-like
                             titles, the failed arXiv queries and round 3's seeds; and start the claim registry
  claim KEY [KEY ...] --by TAG [--note TEXT]
                             claim catalog or raw keys before fetching them (append-only, under an exclusive flock);
                             a key another process claimed is refused and its owner printed
  owner KEY [KEY ...]        print each key's owner (or "unclaimed")
  rescreen TAG I --by TAG --decision kept|excluded [--key KEY] [--code CODE] --rule RULE [--note TEXT]
                             re-screen one title-level decision of a logged query (the original stays in its screen
                             file; the build applies the overlay's last line per decision): E-PRIORITY records under
                             their proper codes (P3-8), review titles as D-REVIEW (P3-7)

It makes no network request and changes no catalog entry. The pre-registration's sha256 is checked (PR-0.3, PR-8.1).
"""

from __future__ import annotations

import argparse
import fcntl
import importlib.util
import json
import re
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
PART3 = C.L1_TMP / "part3"
REGISTRY = PART3 / "claims_registry.jsonl"
OVERLAY = PART3 / "rescreen.jsonl"
# Part 2 began at this UTC time (tmp/reeval/l1/LOG.md): a query logged from it on is part 2's (the build's PART2_START).
PART2_START_UTC = "2026-12-04T00:15:00Z"
# Review or survey titles (protocol_part3.md, P3-7's title-level test).
REVIEW_TITLE = re.compile(r"\b(review|survey|overview|literature|state of the art|state-of-the-art|tutorial|primer|meta-analysis|advances in|systematic)\b", re.IGNORECASE)
CODES = ("E-TOPIC", "E-ASSET", "E-NOOOS", "E-HORIZON", "E-DUP", "E-TYPE", "E-SUPERSEDED", "E-NOFETCH", "E-BUDGET", "E-LOWQ", "D-REVIEW")
PROCESS_TAGS = ("P3-A", "P3-K", "P3-U", "P3-S1", "P3-S2")


def _jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def _locked_append(path: Path, records: list[dict[str, Any]], check) -> list[str]:
    """Append records to a JSON-lines file under an exclusive flock, after ``check(existing, record)`` accepts each."""
    path.parent.mkdir(parents=True, exist_ok=True)
    refused: list[str] = []
    with open(path.with_suffix(".lock"), "a", encoding="utf-8") as lock:
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        try:
            existing = _jsonl(path)
            accepted = []
            for record in records:
                why = check(existing + accepted, record)
                if why:
                    refused.append(why)
                else:
                    accepted.append(record)
            if accepted:
                with open(path, "a", encoding="utf-8") as handle:
                    for record in accepted:
                        handle.write(json.dumps(record, sort_keys=True, ensure_ascii=False) + "\n")
        finally:
            fcntl.flock(lock.fileno(), fcntl.LOCK_UN)
    return refused


def owners() -> dict[str, str]:
    """Each claimed key's owner (the first claim wins)."""
    out: dict[str, str] = {}
    for record in _jsonl(REGISTRY):
        out.setdefault(record["key"], record["by"])
    return out


def _screen_files() -> dict[str, dict[str, Any]]:
    out = {}
    for path in sorted(C.SEARCH.glob("screen_*.json")):
        with open(path, encoding="utf-8") as handle:
            record = json.load(handle)
        out[record["tag"]] = record
    return out


def _queries() -> list[dict[str, Any]]:
    return _jsonl(C.SEARCH / "queries.jsonl")


def cmd_prep(_: argparse.Namespace) -> int:
    prisma_path = C.OUT / "prisma.json"
    with open(prisma_path, encoding="utf-8") as handle:
        prisma = json.load(handle)
    never = prisma["screening"]["kept_at_screening_never_sought"]["keys"]
    not_retrieved = [k for k in prisma["retrieval"]["reports_not_retrieved"] if k != "tobek2019"]
    first_utc = {}
    for q in _queries():
        first_utc.setdefault(q["tag"], q["utc"])
    screens = _screen_files()
    kept_by_key: dict[str, list[dict[str, Any]]] = {}
    priority, reviews = [], []
    for tag, record in screens.items():
        for d in record["decisions"]:
            item = {"tag": tag, "i": d["i"], "title": d.get("title"), "ids": d.get("ids", {}), "query_utc": first_utc.get(tag, "")}
            if d["decision"] == "kept" and d.get("key"):
                kept_by_key.setdefault(d["key"], []).append(item)
            elif d.get("reason") == "E-PRIORITY":
                priority.append(dict(item, first_decided_in="part 2" if first_utc.get(tag, "") >= PART2_START_UTC else "part 1"))
            elif d.get("reason") == "E-TYPE" and REVIEW_TITLE.search(d.get("title") or ""):
                reviews.append(item)
    no_route = _jsonl(C.L1_TMP / "part2" / "not_retrieved.jsonl")
    attempts = _jsonl(C.RAW / "attempts.jsonl")
    worklists = {
        "utc": C.utc_now(), "prereg": C.check_prereg(),
        "K_kept_never_sought": [{"key": k, "decisions": kept_by_key.get(k, [])} for k in never],
        "U_not_retrieved": [{"key": k, "decisions": kept_by_key.get(k, []), "no_route_records": [r for r in no_route if r.get("key") == k],
                             "attempts": [{x: a.get(x) for x in ("key", "url", "status", "kind", "ok", "utc", "error")} for a in attempts if a.get("key") == k or str(a.get("key", "")).startswith(k + "_")]} for k in not_retrieved],
        "S1_e_priority": priority,
        "A_review_titles_coded_e_type": reviews,
        "failed_arxiv_queries": [q for q in _queries() if q["tag"] in ("p2c_rq1_ax_lmu", "p2c_rq1_ax_lmu2", "p2c_rq2_ax_hippo", "p2c_rq3_ax_ssm")],
    }
    PART3.mkdir(parents=True, exist_ok=True)
    digest = C.write_json(PART3 / "worklists.json", worklists)
    print(f"worklists.json sha256 {digest[:16]}: K {len(never)}, U {len(not_retrieved)}, E-PRIORITY decisions {len(priority)} (part 2 first: {sum(1 for p in priority if p['first_decided_in'] == 'part 2')}), review titles coded E-TYPE {len(reviews)}")
    return 0


def cmd_claim(args: argparse.Namespace) -> int:
    if args.by not in PROCESS_TAGS:
        raise SystemExit(f"--by must be one of {PROCESS_TAGS}")
    utc = C.utc_now()

    def check(existing: list[dict[str, Any]], record: dict[str, Any]) -> str:
        for prior in existing:
            if prior["key"] == record["key"]:
                return "" if prior["by"] == record["by"] else f"{record['key']}: owned by {prior['by']} ({prior.get('note', '')})"
        return ""

    records = [{"utc": utc, "key": k, "by": args.by, "note": args.note} for k in args.keys]
    refused = _locked_append(REGISTRY, records, check)
    for line in refused:
        print("REFUSED " + line)
    print(f"claimed {len(records) - len(refused)} of {len(records)} for {args.by}")
    return 1 if refused else 0


def cmd_owner(args: argparse.Namespace) -> int:
    own = owners()
    for k in args.keys:
        print(f"{k}: {own.get(k, 'unclaimed')}")
    return 0


def cmd_rescreen(args: argparse.Namespace) -> int:
    if args.by not in PROCESS_TAGS:
        raise SystemExit(f"--by must be one of {PROCESS_TAGS}")
    screens = _screen_files()
    if args.tag not in screens:
        raise SystemExit(f"no screen file for {args.tag}")
    match = [d for d in screens[args.tag]["decisions"] if d["i"] == args.i]
    if not match:
        raise SystemExit(f"{args.tag} has no decision {args.i}")
    old = match[0]
    if args.decision == "kept" and not args.key:
        raise SystemExit("a kept decision needs --key")
    if args.decision == "excluded" and args.code not in CODES:
        raise SystemExit(f"an excluded decision needs --code, one of {CODES}")
    new = {"decision": args.decision, "key": args.key} if args.decision == "kept" else {"decision": "excluded", "reason": args.code}
    record = {"utc": C.utc_now(), "by": args.by, "tag": args.tag, "i": args.i, "title": old.get("title"), "ids": old.get("ids", {}),
              "old": {k: old.get(k) for k in ("decision", "reason", "key") if old.get(k) is not None}, "new": new, "rule": args.rule, "note": args.note}

    def check(existing: list[dict[str, Any]], rec: dict[str, Any]) -> str:
        for prior in existing:
            if prior["tag"] == rec["tag"] and prior["i"] == rec["i"] and prior["by"] != rec["by"]:
                return f"{rec['tag']} #{rec['i']}: re-screened by {prior['by']}"
        return ""

    refused = _locked_append(OVERLAY, [record], check)
    for line in refused:
        print("REFUSED " + line)
    if not refused:
        print(f"{args.tag} #{args.i}: {record['old']} -> {new} ({args.rule})")
    return 1 if refused else 0


def main(argv: list[str] | None = None) -> int:
    C.check_prereg()
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prep")
    p.set_defaults(func=cmd_prep)
    p = sub.add_parser("claim")
    p.add_argument("keys", nargs="+")
    p.add_argument("--by", required=True)
    p.add_argument("--note", default="")
    p.set_defaults(func=cmd_claim)
    p = sub.add_parser("owner")
    p.add_argument("keys", nargs="+")
    p.set_defaults(func=cmd_owner)
    p = sub.add_parser("rescreen")
    p.add_argument("tag")
    p.add_argument("i", type=int)
    p.add_argument("--by", required=True)
    p.add_argument("--decision", choices=("kept", "excluded"), required=True)
    p.add_argument("--key", default="")
    p.add_argument("--code", default="")
    p.add_argument("--rule", required=True)
    p.add_argument("--note", default="")
    p.set_defaults(func=cmd_rescreen)
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
