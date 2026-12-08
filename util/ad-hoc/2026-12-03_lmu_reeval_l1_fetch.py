#!/usr/bin/env python3
"""
Raw fetch, metadata lookup, search and screening log for line L1 (the literature review) of the LMU reevaluation arc.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L1: plan Part 6; pre-registration PR-5.6)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py (paths, the pre-registration check, HTTP etiquette);
         util/ad-hoc/2026-12-03_lmu_reeval_l1_verify_citations.py; util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py;
         notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md

Subcommands (run with ``python -I -B``: fetched bytes are untrusted data, kept under tmp/reeval/l1/, never committed):

  fetch KEY URL [--expect pdf|html|any]   raw bytes -> tmp/reeval/l1/raw/KEY/ (source.*, meta.json, text.txt);
                                           every attempt, failed or not, is appended to raw/attempts.jsonl
  local KEY PATH                           a seed-corpus PDF already in the repository: sha256 and text only
  arxiv ID [ID ...]                        arXiv API metadata (raw XML kept under tmp/reeval/l1/search/)
  crossref DOI                             Crossref metadata (raw JSON kept)
  search ENGINE QUERY --tag TAG            arxiv | openalex | crossref | s2 ; the hit list is kept and logged
  refs WORK --tag TAG / cites WORK --tag   OpenAlex backward / forward snowballing from a work id (W...)
  screen TAG --keep I[=KEY],... [--reason I=CODE ...] [--default CODE]   the screening decision for a logged query

A WebFetch tool or a search engine's answer is never a citation (plan Part 6): only ``fetch`` makes a source citable.

Extended by part 3 (2026-12-07; tmp/reeval/briefs/L1_PART3.md, reports/2026-12-03_lmu-skill-reevaluation/l1/protocol_part3.md):
``cites --page N`` pages through a forward set (OpenAlex, sorted by citations); the screening code ``D-REVIEW`` records a
review or survey as discovery only (the Overtoad's ruling (m), pre-registration v1.1's PR-5.1), which the build counts
apart from the exclusions. Nothing else changed.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
import urllib.parse
import xml.etree.ElementTree as ET  # nosec B405 -- parses arXiv API responses fetched over HTTPS, no entity expansion used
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
ATOM = "{http://www.w3.org/2005/Atom}"
ARXIV_NS = "{http://arxiv.org/schemas/atom}"

REASONS = {
    "E-TOPIC": "off topic for every RQ",
    "E-ASSET": "other asset class (catalogued for RQ3, RQ5 to RQ8 only, never E5 or PES: PR-5.1); not needed for those RQs",
    "E-NOOOS": "no out-of-sample evaluation (cannot bear on E5 or PES: PR-5.1)",
    "E-HORIZON": "horizon outside every grid horizon's factor-4 tolerance (PR-2.2)",
    "E-DUP": "duplicate of a record already screened",
    "E-TYPE": "publication type not admitted (PR-5.1: blog, vendor or news material; or a thesis/abstract only)",
    "E-SUPERSEDED": "superseded by a later version or a stronger source already kept for the same claim",
    "E-NOFETCH": "full text not retrievable raw without a login (PR-5.6)",
    "E-BUDGET": "not assessed: the line's budget ran out (counted as not reached, not as excluded on merit)",
    "E-LOWQ": "screened out on methodology at the title/abstract stage (RQ9's screen would fail S1 or S2)",
    "E-PRIORITY": "not assessed in full text under the budget: by its title the setting is at best class 2 or 3 (non-US or single-sector stocks, an index, an industry) or the statistic is unlikely to map (a price level); counted as not reached, not as excluded on merit",
    # Part 3 (2026-12-07; reports/2026-12-03_lmu-skill-reevaluation/l1/protocol_part3.md, P3-7): the Overtoad's
    # ruling (m) of 2026-12-05T10:01:10Z (pre-registration v1.1, PR-5.1). Not an exclusion: the build counts it apart.
    "D-REVIEW": "a review or survey: admitted under its type and coded discovery only (PR-5.1 as ruled (m)); neither kept for full text as a source nor excluded on merit",
}


def _key_dir(key: str) -> Path:
    if not key or any(ch in key for ch in "/\\.") or key.startswith("-"):
        raise SystemExit(f"bad key {key!r}: letters, digits, '_' and '-' only")
    return C.RAW / key


def cmd_fetch(args: argparse.Namespace) -> int:
    folder = _key_dir(args.key)
    if (folder / "meta.json").exists() and not args.force:
        print(f"{args.key}: already fetched ({json.loads((folder / 'meta.json').read_text())['sha256']}); --force to refetch")
        return 0
    accept = {"pdf": "application/pdf,*/*;q=0.5", "html": "text/html,application/xhtml+xml,*/*;q=0.5"}.get(args.expect)
    try:
        result = C.http_get(args.url, accept=accept)
    except C.L1Error as exc:
        C.RAW.mkdir(parents=True, exist_ok=True)
        with open(C.RAW / "attempts.jsonl", "a", encoding="utf-8") as handle:
            handle.write(json.dumps({"key": args.key, "url": args.url, "ok": False, "status": "error", "error": str(exc)[:300], "utc": C.utc_now()}, sort_keys=True) + "\n")
        print(f"{args.key}: FAILED {exc}")
        return 2
    body: bytes = result["body"]
    kind = "pdf" if body[:5] == b"%PDF-" else ("html" if b"<html" in body[:4096].lower() or b"<!doctype html" in body[:4096].lower() else "other")
    attempt = {"key": args.key, "url": args.url, "final_url": result["final_url"], "status": result["status"], "content_type": result["content_type"], "bytes": len(body), "kind": kind, "sha256": C.sha256_bytes(body), "utc": result["utc"]}
    ok = result["status"] == 200 and (args.expect == "any" or kind == args.expect)
    attempt["ok"] = ok
    C.RAW.mkdir(parents=True, exist_ok=True)
    with open(C.RAW / "attempts.jsonl", "a", encoding="utf-8") as handle:
        handle.write(json.dumps(attempt, sort_keys=True) + "\n")
    if not ok:
        print(f"{args.key}: FAILED status={result['status']} kind={kind} bytes={len(body)} type={result['content_type'][:60]} final={result['final_url'][:120]}")
        return 2
    folder.mkdir(parents=True, exist_ok=True)
    ext = {"pdf": ".pdf", "html": ".html"}.get(kind, ".bin")
    source = folder / f"source{ext}"
    source.write_bytes(body)
    text = folder / "text.txt"
    if kind == "pdf":
        C.pdf_to_text(source, text)
    else:
        text.write_text(C.html_to_text(body), encoding="utf-8")
    pages = text.read_text(encoding="utf-8", errors="replace").count("\f") + (1 if kind == "pdf" else 0)
    meta = dict(attempt, source=C.rel(source), text=C.rel(text), text_sha256=C.sha256_file(text), pages=pages, origin="fetch", prereg=C.check_prereg(), user_agent=C.USER_AGENT, note=args.note or "")
    C.write_json(folder / "meta.json", meta)
    first = " ".join(text.read_text(encoding="utf-8", errors="replace")[:600].split())[:160]
    print(f"{args.key}: OK {kind} {len(body)} bytes sha256={attempt['sha256'][:16]} pages={pages} | {first}")
    return 0


def cmd_local(args: argparse.Namespace) -> int:
    folder = _key_dir(args.key)
    path = Path(args.path).resolve()
    folder.mkdir(parents=True, exist_ok=True)
    text = folder / "text.txt"
    C.pdf_to_text(path, text)
    meta = {"key": args.key, "origin": "local", "path": C.rel(path), "sha256": C.sha256_file(path), "bytes": path.stat().st_size, "text": C.rel(text), "text_sha256": C.sha256_file(text), "pages": text.read_text(encoding="utf-8", errors="replace").count("\f"), "utc": C.utc_now(), "prereg": C.check_prereg()}
    C.write_json(folder / "meta.json", meta)
    first = " ".join(text.read_text(encoding="utf-8", errors="replace")[:600].split())[:160]
    print(f"{args.key}: local sha256={meta['sha256'][:16]} pages={meta['pages']} | {first}")
    return 0


def _save_search(name: str, body: bytes) -> tuple[Path, str]:
    C.SEARCH.mkdir(parents=True, exist_ok=True)
    path = C.SEARCH / name
    path.write_bytes(body)
    return path, C.sha256_bytes(body)


def _arxiv_entries(body: bytes) -> list[dict[str, Any]]:
    root = ET.fromstring(body)  # nosec B314 -- arXiv API Atom response
    out = []
    for entry in root.findall(f"{ATOM}entry"):
        ident = (entry.findtext(f"{ATOM}id") or "").rsplit("/abs/", 1)[-1]
        authors = [a.findtext(f"{ATOM}name") or "" for a in entry.findall(f"{ATOM}author")]
        out.append({"id": ident, "title": " ".join((entry.findtext(f"{ATOM}title") or "").split()), "authors": authors, "published": entry.findtext(f"{ATOM}published") or "", "journal_ref": entry.findtext(f"{ARXIV_NS}journal_ref") or "", "doi": entry.findtext(f"{ARXIV_NS}doi") or "", "summary": " ".join((entry.findtext(f"{ATOM}summary") or "").split())})
    return out


def cmd_arxiv(args: argparse.Namespace) -> int:
    ids = ",".join(args.ids)
    result = C.http_get("https://export.arxiv.org/api/query?" + urllib.parse.urlencode({"id_list": ids, "max_results": len(args.ids)}))
    path, digest = _save_search(f"arxiv_meta_{args.ids[0].replace('/', '_')}{'_etc' if len(args.ids) > 1 else ''}.xml", result["body"])
    for e in _arxiv_entries(result["body"]):
        print(f"{e['id']} | {e['published'][:10]} | {e['authors'][0] if e['authors'] else '?'} (+{len(e['authors']) - 1}) | {e['title']} | jref={e['journal_ref'][:60]} doi={e['doi']}")
    print(f"raw: {C.rel(path)} sha256={digest[:16]}")
    return 0


def _crossref_line(m: dict[str, Any]) -> str:
    title = " ".join((m.get("title") or ["?"])[0].split())
    sub = " ".join((m.get("subtitle") or [""])[0].split()) if m.get("subtitle") else ""
    first = (m.get("author") or [{}])[0]
    issued = (m.get("issued", {}).get("date-parts") or [[None]])[0][0]
    pprint = (m.get("published-print", {}).get("date-parts") or [[None]])[0][0] if m.get("published-print") else None
    ponline = (m.get("published-online", {}).get("date-parts") or [[None]])[0][0] if m.get("published-online") else None
    cont = (m.get("container-title") or [""])[0] if m.get("container-title") else ""
    return f"{m.get('DOI')} | {m.get('type')} | issued={issued} print={pprint} online={ponline} | {first.get('family', first.get('name', '?'))}, {first.get('given', '')} | {title}{(': ' + sub) if sub else ''} | {cont} {m.get('volume', '')}({m.get('issue', '')}):{m.get('page', '')}"


def cmd_crossref(args: argparse.Namespace) -> int:
    for doi in args.dois:
        result = C.http_get("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/:"))
        path, digest = _save_search("crossref_" + doi.replace("/", "_").replace(":", "_") + ".json", result["body"])
        if result["status"] != 200:
            print(f"{doi}: HTTP {result['status']}")
            continue
        print(_crossref_line(json.loads(result["body"])["message"]) + f" | raw {C.rel(path)} sha256={digest[:12]}")
    return 0


def _log_query(entry: dict[str, Any]) -> None:
    C.SEARCH.mkdir(parents=True, exist_ok=True)
    with open(C.SEARCH / "queries.jsonl", "a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, sort_keys=True) + "\n")


def _hits_openalex(body: bytes) -> tuple[list[dict[str, Any]], int]:
    data = json.loads(body)
    hits = []
    for w in data.get("results", []):
        ids = w.get("ids", {})
        hits.append({"openalex": (w.get("id") or "").rsplit("/", 1)[-1], "doi": (w.get("doi") or "").replace("https://doi.org/", ""), "title": " ".join((w.get("title") or w.get("display_name") or "").split()), "year": w.get("publication_year"), "venue": ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or "", "first_author": (((w.get("authorships") or [{}])[0].get("author") or {}).get("display_name") or ""), "cited_by": w.get("cited_by_count"), "pmid": ids.get("pmid", ""), "oa_url": ((w.get("best_oa_location") or {}) or {}).get("pdf_url") or ""})
    return hits, (data.get("meta") or {}).get("count", len(hits))


def _hits_s2(body: bytes) -> tuple[list[dict[str, Any]], int]:
    data = json.loads(body)
    hits = []
    for p in data.get("data", []) or []:
        ext = p.get("externalIds") or {}
        hits.append({"s2": p.get("paperId"), "doi": ext.get("DOI", ""), "arxiv": ext.get("ArXiv", ""), "title": " ".join((p.get("title") or "").split()), "year": p.get("year"), "venue": p.get("venue") or "", "first_author": ((p.get("authors") or [{}])[0] or {}).get("name", ""), "cited_by": p.get("citationCount")})
    return hits, data.get("total", len(hits))


def _hits_crossref(body: bytes) -> tuple[list[dict[str, Any]], int]:
    data = json.loads(body)["message"]
    hits = []
    for m in data.get("items", []):
        first = (m.get("author") or [{}])[0]
        hits.append({"doi": m.get("DOI"), "title": " ".join((m.get("title") or [""])[0].split()), "year": (m.get("issued", {}).get("date-parts") or [[None]])[0][0], "venue": (m.get("container-title") or [""])[0] if m.get("container-title") else "", "first_author": first.get("family", ""), "type": m.get("type")})
    return hits, data.get("total-results", len(hits))


def _print_hits(hits: list[dict[str, Any]]) -> None:
    for i, h in enumerate(hits, 1):
        ident = h.get("arxiv") or h.get("id") or h.get("doi") or h.get("openalex") or h.get("s2") or ""
        print(f"{i:>2} | {h.get('year') or (h.get('published') or '')[:4]} | {ident[:40]} | {(h.get('first_author') or (h.get('authors') or ['?'])[0])[:22]} | {(h.get('venue') or h.get('journal_ref') or '')[:28]} | {h.get('title', '')[:115]}")


def cmd_search(args: argparse.Namespace) -> int:
    engine, query, limit = args.engine, args.query, args.limit
    if engine == "arxiv":
        url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode({"search_query": query, "max_results": limit, "sortBy": "relevance"})
    elif engine == "openalex":
        params = {"search": query, "per-page": limit}
        if args.filter:
            params["filter"] = args.filter
        url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
    elif engine == "crossref":
        url = "https://api.crossref.org/works?" + urllib.parse.urlencode({"query.bibliographic": query, "rows": limit})
    elif engine == "s2":
        url = "https://api.semanticscholar.org/graph/v1/paper/search?" + urllib.parse.urlencode({"query": query, "limit": limit, "fields": "title,year,externalIds,venue,authors,citationCount"})
    else:
        raise SystemExit(f"unknown engine {engine}")
    result = C.http_get(url)
    ext = ".xml" if engine == "arxiv" else ".json"
    path, digest = _save_search(f"q_{args.tag}{ext}", result["body"])
    if result["status"] != 200:
        print(f"{args.tag}: HTTP {result['status']}")
        _log_query({"tag": args.tag, "engine": engine, "query": query, "filter": args.filter or "", "url": url, "utc": result["utc"], "status": result["status"], "n_returned": 0, "total_reported": None, "raw_file": C.rel(path), "raw_sha256": digest, "hits": []})
        return 2
    if engine == "arxiv":
        hits = _arxiv_entries(result["body"])
        for h in hits:
            h["year"] = h["published"][:4]
            h["first_author"] = h["authors"][0] if h["authors"] else ""
            h["arxiv"] = h["id"]
            h.pop("summary", None)
        total = None
    else:
        hits, total = {"openalex": _hits_openalex, "s2": _hits_s2, "crossref": _hits_crossref}[engine](result["body"])
    slim = [{k: h.get(k) for k in ("arxiv", "doi", "openalex", "s2", "title", "year", "first_author", "venue", "cited_by", "oa_url") if h.get(k) not in (None, "")} for h in hits]
    _log_query({"tag": args.tag, "engine": engine, "query": query, "filter": args.filter or "", "url": url, "utc": result["utc"], "status": result["status"], "n_returned": len(hits), "total_reported": total, "raw_file": C.rel(path), "raw_sha256": digest, "hits": slim})
    print(f"{args.tag}: {engine} returned {len(hits)} (total {total})")
    _print_hits(slim)
    return 0


def _openalex_works(ids: list[str]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for start in range(0, len(ids), 50):
        chunk = ids[start:start + 50]
        url = "https://api.openalex.org/works?" + urllib.parse.urlencode({"filter": "openalex_id:" + "|".join(chunk), "per-page": 50})
        hits, _ = _hits_openalex(C.http_get(url)["body"])
        out.extend(hits)
    return out


def cmd_refs(args: argparse.Namespace) -> int:
    work = json.loads(C.http_get(f"https://api.openalex.org/works/{args.work}")["body"])
    refs = [r.rsplit("/", 1)[-1] for r in work.get("referenced_works", [])]
    hits = _openalex_works(refs)
    hits.sort(key=lambda h: (h.get("year") or 0, h.get("title") or ""))
    body = json.dumps({"work": args.work, "title": work.get("title"), "referenced_works": refs, "hits": hits}).encode("utf-8")
    path, digest = _save_search(f"q_{args.tag}.json", body)
    slim = [{k: h.get(k) for k in ("doi", "openalex", "title", "year", "first_author", "venue", "cited_by") if h.get(k) not in (None, "")} for h in hits]
    _log_query({"tag": args.tag, "engine": "openalex-references", "query": f"references of {args.work} ({work.get('title')})", "filter": "", "url": f"https://api.openalex.org/works/{args.work}", "utc": C.utc_now(), "status": 200, "n_returned": len(hits), "total_reported": len(refs), "raw_file": C.rel(path), "raw_sha256": digest, "hits": slim})
    print(f"{args.tag}: {len(hits)} references of {args.work} ({work.get('title')})")
    _print_hits(slim)
    return 0


def cmd_cites(args: argparse.Namespace) -> int:
    params = {"filter": f"cites:{args.work}", "per-page": args.limit, "sort": "cited_by_count:desc"}
    if args.search:
        params["search"] = args.search
    # Part 3 (2026-12-07): later pages of a forward set (OpenAlex pages up to 10,000 results; per-page at most 200).
    if args.page > 1:
        params["page"] = args.page
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
    result = C.http_get(url)
    hits, total = _hits_openalex(result["body"])
    path, digest = _save_search(f"q_{args.tag}.json", result["body"])
    slim = [{k: h.get(k) for k in ("doi", "openalex", "title", "year", "first_author", "venue", "cited_by", "oa_url") if h.get(k) not in (None, "")} for h in hits]
    _log_query({"tag": args.tag, "engine": "openalex-citations", "query": f"works citing {args.work}" + (f" matching '{args.search}'" if args.search else ""), "filter": params["filter"], "url": url, "utc": result["utc"], "status": result["status"], "n_returned": len(hits), "total_reported": total, "raw_file": C.rel(path), "raw_sha256": digest, "hits": slim})
    print(f"{args.tag}: {len(hits)} of {total} citing {args.work}")
    _print_hits(slim)
    return 0


def cmd_oa(args: argparse.Namespace) -> int:
    """OpenAlex's record of a DOI: its work id and every location it lists with a PDF or landing URL (discovery only)."""
    for doi in args.dois:
        result = C.http_get("https://api.openalex.org/works/doi:" + urllib.parse.quote(doi, safe="/:"))
        path, digest = _save_search("oa_" + doi.replace("/", "_").replace(":", "_") + ".json", result["body"])
        if result["status"] != 200:
            print(f"{doi}: HTTP {result['status']}")
            continue
        w = json.loads(result["body"])
        print(f"{doi} | {(w.get('id') or '').rsplit('/', 1)[-1]} | {w.get('publication_year')} | cited_by={w.get('cited_by_count')} | oa={w.get('open_access', {}).get('oa_status')} | {(w.get('title') or '')[:80]}")
        for loc in w.get("locations", [])[: args.max]:
            src = (loc.get("source") or {}).get("display_name") or ""
            print(f"    {loc.get('version') or '-'} | {src[:30]} | pdf={loc.get('pdf_url') or '-'} | page={loc.get('landing_page_url') or '-'}")
        print(f"    raw {C.rel(path)} sha256={digest[:12]}")
    return 0


def cmd_screen(args: argparse.Namespace) -> int:
    queries = [json.loads(line) for line in (C.SEARCH / "queries.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    entry = [q for q in queries if q["tag"] == args.tag]
    if not entry:
        raise SystemExit(f"no logged query {args.tag}")
    hits = entry[-1]["hits"]
    keep: dict[int, str] = {}
    for item in filter(None, (args.keep or "").split(",")):
        idx, _, key = item.partition("=")
        keep[int(idx)] = key
    reasons: dict[int, str] = {}
    for item in args.reason or []:
        idx, _, code = item.partition("=")
        if code not in REASONS:
            raise SystemExit(f"unknown reason {code}")
        reasons[int(idx)] = code
    if args.default not in REASONS:
        raise SystemExit(f"unknown default reason {args.default}")
    decisions = []
    for i, h in enumerate(hits, 1):
        if i in keep:
            decisions.append({"i": i, "decision": "kept", "key": keep[i], "title": h.get("title"), "ids": {k: h[k] for k in ("arxiv", "doi", "openalex", "s2") if k in h}})
        else:
            code = reasons.get(i, args.default)
            decisions.append({"i": i, "decision": "excluded", "reason": code, "title": h.get("title"), "ids": {k: h[k] for k in ("arxiv", "doi", "openalex", "s2") if k in h}})
    record = {"tag": args.tag, "utc": C.utc_now(), "n_screened": len(hits), "n_kept": len(keep), "decisions": decisions, "note": args.note or "", "prereg": C.check_prereg()}
    C.write_json(C.SEARCH / f"screen_{args.tag}.json", record)
    print(f"{args.tag}: screened {len(hits)}, kept {len(keep)}")
    return 0


def main(argv: list[str] | None = None) -> int:
    C.check_prereg()
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("fetch")
    p.add_argument("key")
    p.add_argument("url")
    p.add_argument("--expect", choices=("pdf", "html", "any"), default="pdf")
    p.add_argument("--force", action="store_true")
    p.add_argument("--note", default="")
    p.set_defaults(func=cmd_fetch)
    p = sub.add_parser("local")
    p.add_argument("key")
    p.add_argument("path")
    p.set_defaults(func=cmd_local)
    p = sub.add_parser("arxiv")
    p.add_argument("ids", nargs="+")
    p.set_defaults(func=cmd_arxiv)
    p = sub.add_parser("crossref")
    p.add_argument("dois", nargs="+")
    p.set_defaults(func=cmd_crossref)
    p = sub.add_parser("search")
    p.add_argument("engine", choices=("arxiv", "openalex", "crossref", "s2"))
    p.add_argument("query")
    p.add_argument("--tag", required=True)
    p.add_argument("--limit", type=int, default=15)
    p.add_argument("--filter", default="")
    p.set_defaults(func=cmd_search)
    p = sub.add_parser("refs")
    p.add_argument("work")
    p.add_argument("--tag", required=True)
    p.set_defaults(func=cmd_refs)
    p = sub.add_parser("cites")
    p.add_argument("work")
    p.add_argument("--tag", required=True)
    p.add_argument("--limit", type=int, default=25)
    p.add_argument("--search", default="")
    p.add_argument("--page", type=int, default=1, help="part 3: the page of the forward set (sorted by citations, descending)")
    p.set_defaults(func=cmd_cites)
    p = sub.add_parser("oa")
    p.add_argument("dois", nargs="+")
    p.add_argument("--max", type=int, default=8)
    p.set_defaults(func=cmd_oa)
    p = sub.add_parser("screen")
    p.add_argument("tag")
    p.add_argument("--keep", default="")
    p.add_argument("--reason", action="append")
    p.add_argument("--default", default="E-TOPIC")
    p.add_argument("--note", default="")
    p.set_defaults(func=cmd_screen)
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
