#!/usr/bin/env python3
"""
Line L1, part 4: work lists, the claim registry, the re-screening overlay and the working records part 4's processes share.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-10
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L1 part 4: plan Part 6; pre-registration v1.2,
        PR-5.1 and PR-5.6; reports/2026-12-03_lmu-skill-reevaluation/l1/protocol_part4.md, P4-5 to P4-8)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-07_lmu_reeval_l1_part3_tools.py (its helpers are reused; it is not edited);
         util/ad-hoc/2026-12-10_lmu_reeval_l1_part4_common.py; util/ad-hoc/2026-12-03_lmu_reeval_l1_fetch.py;
         util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py; tmp/reeval/l1/part4/CONVENTIONS_P4.txt;
         notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md

Run with ``python -I -B``. Subcommands (every file under tmp/reeval/l1/part4/, never committed):

  prep                         write worklists.json (items 1 to 8 of the L1 note's Part 9, item 3)
  claim KEY [KEY ...] --by TAG [--note TEXT]
                               claim catalog or raw keys before fetching them (append-only, exclusive flock); a key
                               another part-4 process claimed, or that a catalog entry already carries, is refused
  owner KEY [KEY ...]          each key's owner: a part-4 process, "cataloged (<stem>)" or "unclaimed"
  lookup [--doi D] [--openalex W] [--title T]
                               the keys earlier screens or catalog entries gave a record (to keep a repeat under its key)
  rescreen TAG I --by TAG --decision kept|excluded [--key KEY] [--code CODE] --rule RULE [--note TEXT]
                               re-screen one title-level decision (part 4's overlay; the build reads part 3's, then this)
  ft RECORD --by TAG --decision catalogued|excluded|discovery_only|not_assessed [--code C] --reason R --origin O
     [--round N] [--raw-key K]  one full-text decision line (fulltext_decisions.jsonl)
  nr RECORD --by TAG --route ROUTE|URL|RESULT [--route ...] --why W [--origin O] [--round N]
                               one not-retrieved line with the routes tried (not_retrieved.jsonl)
  routekey RAWKEY --by TAG --report RECORD --not-the-report yes|no --note N
                               a raw key that is not the report, or that retrieves it under another name (route_keys.jsonl)
  add KEY --by TAG --stem STEM --origin O [--round N]
                               one additions line for a cataloged entry, its bearing on E5 or PES decided by the ONE
                               function (part4_common.bears_on_e5_or_pes; P4-5 (a))

It makes no network request and changes no catalog entry. The pre-registration's sha256 is checked (PR-0.3, PR-8.1).
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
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


T3 = _load("lmu_reeval_l1_part3_tools", "2026-12-07_lmu_reeval_l1_part3_tools.py")
P4 = _load("lmu_reeval_l1_part4_common", "2026-12-10_lmu_reeval_l1_part4_common.py")
C = T3.C
PART4 = C.L1_TMP / "part4"
REGISTRY = PART4 / "claims_registry.jsonl"
OVERLAY = PART4 / "rescreen.jsonl"
FULLTEXT = PART4 / "fulltext_decisions.jsonl"
NOT_RETRIEVED = PART4 / "not_retrieved.jsonl"
ROUTE_KEYS = PART4 / "route_keys.jsonl"
PROCESS_TAGS = ("P4-A", "P4-W", "P4-F", "P4-K", "P4-S", "P4-X")  # P4-X: a fifth fork started after P4-W finished
FT_CODES = ("-", "FT-TOPIC", "FT-ASSET", "FT-NOOOS", "FT-TYPE", "FT-SUPERSEDED", "FT-DUP", "FT-REVIEW", "FT-HORIZON")
# The out-of-sample studies Welch and Goyal cite, kept at title level in P3-S1's backward set (the result review's
# C3-17), with Lettau and Van Nieuwerburgh (not retrieved in part 3).
WG_CITED = ("oaw2007682563", "oaw3121542091", "oaw3123023837", "oaw3124211260", "oaw2157969799", "lvn2008")
# Item 2 (C3-6): the keyword-filtered forward sets with citers matching their own filter never screened.
FORWARD_SETS = (
    {"tag": "sb1_fk_fwd", "round": 1, "seed": "fk2018", "work": "W2624385633", "filter": "out-of-sample S&P 500 daily returns transaction costs", "matching_then": 283, "screened_then": 15},
    {"tag": "sb1_gkx_fwd", "round": 1, "seed": "gkx2020", "work": "W4205539948", "filter": "daily returns large stocks out-of-sample R2", "matching_then": 133, "screened_then": 15},
    {"tag": "sb1_lmu_fwd2", "round": 1, "seed": "lmu2019", "work": "W2970783931", "filter": "time series forecasting", "matching_then": 105, "screened_then": 15},
    {"tag": "sb2_kdh2017_fwd", "round": 2, "seed": "kdh2017", "work": "W2342352817", "filter": "daily stock returns", "matching_then": 341, "screened_then": 30},
    {"tag": "sb2_gns2022_fwd", "round": 2, "seed": "gns2022", "work": "W3017500765", "filter": "stock", "matching_then": 208, "screened_then": 30},
    {"tag": "sb2_hippo2020_fwd", "round": 2, "seed": "hippo2020", "work": "W3064840847", "filter": "Legendre", "matching_then": 143, "screened_then": 60},
    {"tag": "sb2_s4_fwd_legendre", "round": 2, "seed": "s4_2022", "work": "W3209374680", "filter": "Legendre", "matching_then": 184, "screened_then": 40},
    {"tag": "sb2_s4_fwd_stock", "round": 2, "seed": "s4_2022", "work": "W3209374680", "filter": "stock", "matching_then": 224, "screened_then": 40},
    {"tag": "p3s2_llt2026_fwd_f1", "round": 3, "seed": "llt2026", "work": "W4364320763", "filter": "stock return prediction", "matching_then": 449, "screened_then": 200},
)
# Item 5: round 3's seeds part 3 did not run (tmp/reeval/l1/part3/P3-S2/SUMMARY.txt), its four forward sets not run,
# and P3-S1's unrun last step (forward from twelve roots of round 2, then part 1's E-PRIORITY records).
ROUND3_UNRUN = ("abdl2003", "buczynski2021", "elsayed2021", "fjellstrom2022", "mm2022rf", "s5_2023", "yu2024robust", "film2022", "dss2022", "hippo_train2022", "lru2023", "lssl2021", "s4d2022",
                "kilic2026", "pollok2025", "zhang2023", "cfc2022", "chan1994", "ngrc2021", "qrc2026", "ahm2019", "chenzimm2020", "gl2023", "finmamba2026", "huang2026pretrained", "wan2026collapse")
ROUND3_FORWARD_NOT_RUN = ("rrz2016", "nrtz2014", "fsc2011", "kp2013")
ROUND2_ROOTS_FORWARD_NOT_RUN = ("kmz2024", "nagel2025", "mp2016", "hlz2016", "hl2005", "corsi2009", "patton2011", "lehmann1990", "m6_2023", "zeng2023", "chronos2024", "timesfm2024")
# Records step 1 kept from the backward sets' missing references (P4-7), never sought yet.
STEP1_KEPT = {"tay2006dir": 3, "jaeger2001stm": 3, "rossi2011window": 3, "debrouwer2019gruode": 2, "dey2016xgb": 2}


def catalog_keys() -> dict[str, str]:
    """Every key a catalog or draft entry carries (key -> file stem), and every raw key it uses."""
    out: dict[str, str] = {}
    for folder in ("cat", "draft"):
        for path in sorted((C.L1_TMP / folder).glob("*.json")):
            with open(path, encoding="utf-8") as handle:
                entry = json.load(handle)
            out.setdefault(entry.get("key", ""), path.stem)
            out.setdefault(entry.get("raw_key", ""), path.stem)
    out.pop("", None)
    return out


def owners() -> dict[str, str]:
    """Each claimed key's part-4 owner (the first claim wins)."""
    out: dict[str, str] = {}
    for record in T3._jsonl(REGISTRY):
        out.setdefault(record["key"], record["by"])
    return out


def round_of_tags() -> dict[str, int]:
    """The snowballing round of every logged query that belongs to one (P3-8, P4-5 (b)): part 1's sb1_* (1), part 2's
    sb2_* (2), part 3's and part 4's rounds.json records, and step 1's p4a_*_miss tags (the original set's round)."""
    out: dict[str, int] = {}
    for q in T3._queries():
        if q["tag"].startswith("sb1_"):
            out[q["tag"]] = 1
        elif q["tag"].startswith("sb2_"):
            out[q["tag"]] = 2
    for path in sorted(list((C.L1_TMP / "part3").glob("*/rounds.json")) + list(PART4.glob("*/rounds.json"))):
        with open(path, encoding="utf-8") as handle:
            record = json.load(handle)
        for q in record.get("queries", []):
            if q.get("tag") and isinstance(q.get("round"), int):
                out.setdefault(q["tag"], q["round"])
    for q in T3._queries():
        tag = q["tag"]
        if tag.startswith("p4a_") and tag.endswith("_miss") and tag[4:-5] in out:
            out.setdefault(tag, out[tag[4:-5]])
    return out


def cmd_prep(_: argparse.Namespace) -> int:
    with open(C.OUT / "prisma.json", encoding="utf-8") as handle:
        prisma = json.load(handle)
    never = list(prisma["screening"]["kept_at_screening_never_sought"]["keys"])
    not_retrieved = [k for k in prisma["retrieval"]["reports_not_retrieved"] if k != "tobek2019"]
    rounds = round_of_tags()
    utc_of = {}
    for q in T3._queries():
        utc_of.setdefault(q["tag"], q["utc"])
    screens = T3._screen_files()
    kept_by_key: dict[str, list[dict[str, Any]]] = {}
    for tag, record in screens.items():
        for d in record["decisions"]:
            if d["decision"] == "kept" and d.get("key"):
                kept_by_key.setdefault(d["key"], []).append({"tag": tag, "i": d["i"], "title": d.get("title"), "ids": d.get("ids", {}), "utc": utc_of.get(tag, ""), "round": rounds.get(tag)})
    overlay = T3._jsonl(C.L1_TMP / "part3" / "rescreen.jsonl")
    epriority_kept = sorted({r["new"]["key"] for r in overlay if r["old"].get("reason") == "E-PRIORITY" and r["new"].get("decision") == "kept" and r["new"].get("key")})
    rescreened = {(r["tag"], r["i"]) for r in overlay}
    part1_priority = [{"tag": tag, "i": d["i"], "title": d.get("title"), "ids": d.get("ids", {})} for tag, record in screens.items() for d in record["decisions"]
                      if d.get("reason") == "E-PRIORITY" and (tag, d["i"]) not in rescreened and utc_of.get(tag, "") < T3.PART2_START_UTC]

    def first_round(key: str) -> int | None:
        found = sorted((k["utc"], k["round"]) for k in kept_by_key.get(key, []) if k["round"] is not None)
        return found[0][1] if found else None

    never_set = set(never)
    by_round: dict[str, list[dict[str, Any]]] = {}
    for key in never:
        by_round.setdefault(str(first_round(key)), []).append({"key": key, "decisions": kept_by_key.get(key, [])})
    worklists = {
        "utc": C.utc_now(), "prereg": C.check_prereg(), "protocol": P4.PROTOCOL_PART4,
        "item1_wg_cited": [{"key": k, "decisions": kept_by_key.get(k, []), "never_sought": k in never_set, "not_retrieved": k in not_retrieved} for k in WG_CITED],
        "item2_forward_sets": list(FORWARD_SETS),
        "item3_e_priority_kept_never_sought": [{"key": k, "decisions": kept_by_key.get(k, [])} for k in epriority_kept if k in never_set],
        "item4_kept_never_sought_by_first_round": by_round,
        "item4_step1_kept": [{"key": k, "round": r, "decisions": kept_by_key.get(k, [])} for k, r in STEP1_KEPT.items()],
        "item5_round3_unrun_seeds": list(ROUND3_UNRUN), "item5_round3_forward_not_run": list(ROUND3_FORWARD_NOT_RUN),
        "item5_round2_roots_forward_not_run": list(ROUND2_ROOTS_FORWARD_NOT_RUN), "item5_part1_e_priority": part1_priority,
        "item6_unscreened_entries": ["tsiakas2004", "patton2011"],
        "item7_not_retrieved": [{"key": k, "decisions": kept_by_key.get(k, []), "no_route_records": [r for r in T3._jsonl(C.L1_TMP / "part2" / "not_retrieved.jsonl") + T3._jsonl(C.L1_TMP / "part3" / "not_retrieved.jsonl") if r.get("key") == k or r.get("record") == k]} for k in not_retrieved],
    }
    PART4.mkdir(parents=True, exist_ok=True)
    digest = C.write_json(PART4 / "worklists.json", worklists)
    sizes = {k: len(v) for k, v in by_round.items()}
    print(f"worklists.json sha256 {digest[:16]}: item 1 {len(WG_CITED)}; item 2 {len(FORWARD_SETS)} sets; item 3 {len(worklists['item3_e_priority_kept_never_sought'])} of {len(epriority_kept)} re-screened kept; item 4 never sought by first round {sizes}; step 1 kept {len(STEP1_KEPT)}; item 5 seeds {len(ROUND3_UNRUN)} + {len(ROUND3_FORWARD_NOT_RUN)} forward + {len(ROUND2_ROOTS_FORWARD_NOT_RUN)} roots, part 1 E-PRIORITY {len(part1_priority)}; item 7 {len(not_retrieved)}")
    return 0


def cmd_claim(args: argparse.Namespace) -> int:
    if args.by not in PROCESS_TAGS:
        raise SystemExit(f"--by must be one of {PROCESS_TAGS}")
    utc, cataloged = C.utc_now(), catalog_keys()

    def check(existing: list[dict[str, Any]], record: dict[str, Any]) -> str:
        if record["key"] in cataloged:
            return f"{record['key']}: already cataloged ({cataloged[record['key']]}): keep it under that key, do not fetch"
        for prior in existing:
            if prior["key"] == record["key"]:
                return "" if prior["by"] == record["by"] else f"{record['key']}: owned by {prior['by']} ({prior.get('note', '')})"
        return ""

    records = [{"utc": utc, "key": k, "by": args.by, "note": args.note} for k in args.keys]
    refused = T3._locked_append(REGISTRY, records, check)
    for line in refused:
        print("REFUSED " + line)
    print(f"claimed {len(records) - len(refused)} of {len(records)} for {args.by}")
    return 1 if refused else 0


def cmd_owner(args: argparse.Namespace) -> int:
    own, cataloged = owners(), catalog_keys()
    for k in args.keys:
        print(f"{k}: {own.get(k) or (('cataloged (' + cataloged[k] + ')') if k in cataloged else 'unclaimed')}")
    return 0


def cmd_lookup(args: argparse.Namespace) -> int:
    doi = (args.doi or "").lower().replace("https://doi.org/", "")
    work = (args.openalex or "").rsplit("/", 1)[-1]
    title = C.norm_title(args.title) if args.title else ""
    hits: dict[str, set[str]] = {}
    for tag, record in T3._screen_files().items():
        for d in record["decisions"]:
            ids = d.get("ids", {})
            same = (doi and str(ids.get("doi", "")).lower() == doi) or (work and ids.get("openalex") == work) or (title and C.norm_title(d.get("title") or "") == title)
            if same:
                hits.setdefault(d.get("key") or f"(excluded: {d.get('reason')})", set()).add(tag)
    for path in sorted((C.L1_TMP / "cat").glob("*.json")):
        with open(path, encoding="utf-8") as handle:
            entry = json.load(handle)
        # The catalog's identifiers are a list of {"type", "value", "title", ...} records.
        idents = entry.get("identifiers") or []
        dois = {str(i.get("value", "")).lower() for i in idents if isinstance(i, dict) and i.get("type") == "doi"}
        titles = {C.norm_title(i.get("title") or "") for i in idents if isinstance(i, dict)}
        same = (doi and doi in dois) or (title and (title in titles or C.norm_title(entry.get("citation", "")).find(title) >= 0))
        if same:
            hits.setdefault(entry["key"], set()).add(f"cat/{path.stem}")
    own = owners()
    for key, tags in sorted(hits.items()):
        print(f"{key}: {own.get(key, '-')} | {', '.join(sorted(tags))[:300]}")
    if not hits:
        print("no earlier screen decision or catalog entry")
    return 0


def cmd_rescreen(args: argparse.Namespace) -> int:
    if args.by not in PROCESS_TAGS:
        raise SystemExit(f"--by must be one of {PROCESS_TAGS}")
    screens = T3._screen_files()
    if args.tag not in screens:
        raise SystemExit(f"no screen file for {args.tag}")
    match = [d for d in screens[args.tag]["decisions"] if d["i"] == args.i]
    if not match:
        raise SystemExit(f"{args.tag} has no decision {args.i}")
    old = match[0]
    if args.decision == "kept" and not args.key:
        raise SystemExit("a kept decision needs --key")
    if args.decision == "excluded" and args.code not in T3.CODES:
        raise SystemExit(f"an excluded decision needs --code, one of {T3.CODES}")
    if args.code in ("E-PRIORITY", "E-BUDGET"):
        raise SystemExit("part 4 assigns no budget code (protocol_part4.md P4-5 (e))")
    new = {"decision": args.decision, "key": args.key} if args.decision == "kept" else {"decision": "excluded", "reason": args.code}
    record = {"utc": C.utc_now(), "by": args.by, "tag": args.tag, "i": args.i, "title": old.get("title"), "ids": old.get("ids", {}),
              "old": {k: old.get(k) for k in ("decision", "reason", "key") if old.get(k) is not None}, "new": new, "rule": args.rule, "note": args.note}

    def check(existing: list[dict[str, Any]], rec: dict[str, Any]) -> str:
        for prior in existing:
            if prior["tag"] == rec["tag"] and prior["i"] == rec["i"] and prior["by"] != rec["by"]:
                return f"{rec['tag']} #{rec['i']}: re-screened by {prior['by']}"
        return ""

    refused = T3._locked_append(OVERLAY, [record], check)
    for line in refused:
        print("REFUSED " + line)
    if not refused:
        print(f"{args.tag} #{args.i}: {record['old']} -> {new} ({args.rule})")
    return 1 if refused else 0


def _append(path: Path, record: dict[str, Any]) -> None:
    refused = T3._locked_append(path, [record], lambda existing, rec: "")
    if refused:
        raise SystemExit("; ".join(refused))
    print(f"{path.name}: {json.dumps(record, ensure_ascii=False)[:240]}")


def cmd_ft(args: argparse.Namespace) -> int:
    if args.by not in PROCESS_TAGS or args.code not in FT_CODES:
        raise SystemExit(f"--by one of {PROCESS_TAGS}; --code one of {FT_CODES}")
    _append(FULLTEXT, {"utc": C.utc_now(), "by": args.by, "record": args.record, "key": args.record, "raw_key": args.raw_key, "decision": args.decision, "code": args.code, "reason": args.reason, "origin": args.origin, "round": args.round})
    return 0


def cmd_nr(args: argparse.Namespace) -> int:
    if args.by not in PROCESS_TAGS:
        raise SystemExit(f"--by must be one of {PROCESS_TAGS}")
    routes = []
    for item in args.route or []:
        parts = (item.split("|", 2) + ["", ""])[:3]
        routes.append({"route": parts[0], "url": parts[1], "result": parts[2]})
    _append(NOT_RETRIEVED, {"utc": C.utc_now(), "by": args.by, "record": args.record, "key": args.record, "routes_checked": routes, "why": args.why, "origin": args.origin, "round": args.round})
    return 0


def cmd_routekey(args: argparse.Namespace) -> int:
    if args.by not in PROCESS_TAGS:
        raise SystemExit(f"--by must be one of {PROCESS_TAGS}")
    _append(ROUTE_KEYS, {"utc": C.utc_now(), "by": args.by, "raw_key": args.raw_key, "report": args.report, "not_the_report": args.not_the_report == "yes", "note": args.note})
    return 0


def cmd_add(args: argparse.Namespace) -> int:
    if args.by not in PROCESS_TAGS:
        raise SystemExit(f"--by must be one of {PROCESS_TAGS}")
    path = C.L1_TMP / "cat" / f"{args.stem}.json"
    with open(path, encoding="utf-8") as handle:
        entry = json.load(handle)
    if entry["key"] != args.key:
        raise SystemExit(f"{path.name} carries {entry['key']}, not {args.key}")
    bears, basis = P4.bears_on_e5_or_pes(entry)
    # A return effect in class 0 or 1 at some grid horizon (protocol.md section 1's class rule; a count, never a value
    # or a verdict).
    classes_0_1 = False
    for effect in P4.equity_return_effects(entry):
        start, end = (effect.get("period") or [0, 0])[:2]
        for h in P4.GRID:
            near = P4.r4_ratio(effect, h) <= 2
            if near and effect.get("universe_type") == "us_large_cap_stocks" and end >= 2005 and start <= 2026:
                classes_0_1 = True
            if near and effect.get("universe_type") in ("us_all_stocks", "dev_large_cap_stocks"):
                classes_0_1 = True
    record = {"utc": C.utc_now(), "by": args.by, "key": args.key, "stem": args.stem, "round": args.round, "origin": args.origin, "rqs": entry.get("rqs", []),
              "bears_on_e5_or_pes": bears, "bears_basis": basis, "discovery_only": bool(entry.get("discovery_only")), "classes_0_1_return_effect": classes_0_1}
    _append(PART4 / args.by / "additions.jsonl", record)
    return 0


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
    p = sub.add_parser("lookup")
    p.add_argument("--doi", default="")
    p.add_argument("--openalex", default="")
    p.add_argument("--title", default="")
    p.set_defaults(func=cmd_lookup)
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
    p = sub.add_parser("ft")
    p.add_argument("record")
    p.add_argument("--by", required=True)
    p.add_argument("--decision", choices=("catalogued", "excluded", "discovery_only", "not_assessed"), required=True)
    p.add_argument("--code", default="-")
    p.add_argument("--reason", required=True)
    p.add_argument("--origin", required=True)
    p.add_argument("--round", type=int, default=None)
    p.add_argument("--raw-key", dest="raw_key", default="")
    p.set_defaults(func=cmd_ft)
    p = sub.add_parser("nr")
    p.add_argument("record")
    p.add_argument("--by", required=True)
    p.add_argument("--route", action="append")
    p.add_argument("--why", required=True)
    p.add_argument("--origin", default="")
    p.add_argument("--round", type=int, default=None)
    p.set_defaults(func=cmd_nr)
    p = sub.add_parser("routekey")
    p.add_argument("raw_key")
    p.add_argument("--by", required=True)
    p.add_argument("--report", required=True)
    p.add_argument("--not-the-report", dest="not_the_report", choices=("yes", "no"), required=True)
    p.add_argument("--note", default="")
    p.set_defaults(func=cmd_routekey)
    p = sub.add_parser("add")
    p.add_argument("key")
    p.add_argument("--by", required=True)
    p.add_argument("--stem", required=True)
    p.add_argument("--origin", required=True)
    p.add_argument("--round", type=int, default=None)
    p.set_defaults(func=cmd_add)
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
