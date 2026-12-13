#!/usr/bin/env python3
"""
Verify every citation of line L1's catalogue: identifiers resolved exactly, raw bytes and extractions, every excerpt.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L1: plan Part 6 "Claim discipline"; PR-5.6)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py; util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py;
         reports/2026-12-03_lmu-skill-reevaluation/l1/catalogue.json (input), verify_report.txt and
         verify_results.json (outputs); notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md

Run with ``python -I -B`` (the extractions are untrusted data). Checks, each PASS or FAIL (and, since part 2's result review, SKIP where there is nothing to check):

  R  the raw bytes under tmp/reeval/l1/raw/<raw_key>/ came from a fetch (not a local copy), their sha256 equals the
     catalogue's and the fetch record's, and pdftotext re-run on them reproduces the stored extraction byte for byte;
  I  every arXiv id through the arXiv API and every DOI through Crossref: the title (tags, case, accents and
     punctuation ignored), the first author's family name and the year (arXiv: first version; Crossref: the
     identifier's declared basis, ``issued`` unless stated) equal the catalogue's exactly; an identifier that does not
     resolve fails. Since part 2's result review (2026-12-04, lane F2's finding F2-8): a URL identifier has no registry
     to resolve and is reported as ``I SKIP`` (counted in the header), not PASS; a source with no DOI or arXiv id
     passes I only through its recorded ``first_page_check`` (its title, first author and, where recorded, date must
     occur on page 1 of the extraction); and the citation string's year is compared with the identifiers' years
     (Crossref's issued, print and online years; arXiv's first version; a first-page-checked date's year): PASS when it
     is one of them, SKIP when it lies one to three years after the latest (a venue's or a volume's year, which no
     registry here records) or there is none to compare, FAIL otherwise;
  E  every excerpt (claims, effects, screen grades, the per-claim screen grades, table cells) has at most 50 words and
     occurs, whitespace-normalised (NFKC, unified dashes and quotes; a line-break hyphen tolerated and reported), in the
     extraction on its stated PDF page (or running onto the next page).

``locate KEY TEXT`` prints the page(s) of TEXT in a raw key's extraction (used while writing the catalogue).
A failing claim is UNVERIFIED: verify_results.json lists it, and the build script keeps it out of every synthesis table.

Extended by part 3 (2026-12-07; reports/2026-12-03_lmu-skill-reevaluation/l1/protocol_part3.md): the E checks and
``fillpages`` also cover the excerpts of a source's v1.1 screen (``screen_v11``: S3 and S4, and each unit's S1, S2 and
S5) and of part 2's per-source grades, moved to ``screen_part2_per_source``; ``check --dir part3`` writes its report
under tmp/reeval/l1/part3/. Nothing else changed.

Extended by part 4 (2026-12-10; reports/2026-12-03_lmu-skill-reevaluation/l1/protocol_part4.md): ``check --dir part4`` writes
its report under tmp/reeval/l1/part4/. Nothing else changed.
Extended by part 5 (2026-12-11; reports/2026-12-03_lmu-skill-reevaluation/l1/protocol_part5.md): ``check --dir part5`` writes
its report under tmp/reeval/l1/part5/. Nothing else changed.

Revised by part 5's result review (2026-12-11; the tool defect P5-R reported, and lane F5's F5-13): an arXiv id the API
answers with a rate limit (HTTP 429 or 503, or a body that is not XML) is asked again after each wait in
ARXIV_RETRY_WAITS before its check is reported (``resolve_arxiv_retrying``; a check that still could not run stays a
FAIL, with the reason "rate limited", never a PASS); and a DOI whose Crossref record carries no author says so in its
PASS line, naming the printed first author the catalog records (``first_author_printed``) instead of reporting a match.
``resolve_arxiv`` is kept unchanged.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import sys
import time
import urllib.parse
import xml.etree.ElementTree as ET  # nosec B405 -- arXiv API Atom responses fetched over HTTPS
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
CACHE = C.L1_TMP / "verify_cache"
SCRATCH = C.L1_TMP / "verify_scratch"


def pages_of(key: str) -> list[str]:
    """The stored extraction of a raw key, split into PDF pages (pdftotext ends each page with a form feed)."""
    return (C.RAW / key / "text.txt").read_text(encoding="utf-8", errors="replace").split("\f")


def find_pages(pages: list[str], excerpt: str) -> tuple[list[int], str]:
    """1-based pages whose text (alone, or joined with the next page) contains the excerpt; and the mode that matched."""
    for mode in ("plain", "dehyphenated"):
        dehy = mode == "dehyphenated"
        target = C.normalise(excerpt, dehyphenate=dehy)
        hits = []
        for i, page in enumerate(pages):
            joined = page + " " + (pages[i + 1] if i + 1 < len(pages) else "")
            if target in C.normalise(page, dehyphenate=dehy):
                hits.append(i + 1)
            elif target in C.normalise(joined, dehyphenate=dehy) and target not in C.normalise(pages[i + 1] if i + 1 < len(pages) else "", dehyphenate=dehy):
                hits.append(i + 1)
        if hits:
            return hits, mode
    return [], "absent"


def _cached_get(name: str, url: str, live: bool) -> dict[str, Any]:
    path = CACHE / name
    if path.exists() and not live:
        return {"status": 200, "body": path.read_bytes(), "cached": True}
    result = C.http_get(url)
    cacheable = result["status"] == 200
    if cacheable and name.startswith("arxiv_"):
        try:
            ET.fromstring(result["body"])  # nosec B314 -- only checks that the arXiv answer is XML before caching it
        except ET.ParseError:
            cacheable = False
    if cacheable:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(result["body"])
    return {"status": result["status"], "body": result["body"], "cached": False}


def resolve_arxiv(ident: str, live: bool) -> dict[str, Any]:
    """Title, first author and first-version year of an arXiv id, from the arXiv API."""
    base = ident.split("v")[0] if "v" in ident and ident.replace(".", "").split("v")[0].isdigit() else ident
    got = _cached_get(f"arxiv_{base.replace('/', '_')}.xml", "https://export.arxiv.org/api/query?" + urllib.parse.urlencode({"id_list": base}), live)
    # Part 2 (2026-12-04): the status is checked before parsing, and a body that is not XML (the API's "Rate
    # exceeded." answer) is a failed resolution to re-run, not a crash.
    if got["status"] != 200:
        return {"ok": False, "why": f"arXiv API answered HTTP {got['status']} for {ident} (a rate limit is re-run later)"}
    try:
        root = ET.fromstring(got["body"])  # nosec B314 -- arXiv API Atom response
    except ET.ParseError:
        return {"ok": False, "why": f"arXiv API answered a body that is not XML for {ident} ({got['body'][:40]!r})"}
    entries = root.findall(f"{ATOM}entry")
    if got["status"] != 200 or not entries or entries[0].findtext(f"{ATOM}title") in (None, "Error"):
        return {"ok": False, "why": f"arXiv id {ident} did not resolve"}
    e = entries[0]
    authors = [a.findtext(f"{ATOM}name") or "" for a in e.findall(f"{ATOM}author")]
    return {"ok": True, "title": " ".join((e.findtext(f"{ATOM}title") or "").split()), "first_author": authors[0] if authors else "", "year": int((e.findtext(f"{ATOM}published") or "0")[:4]), "cached": got["cached"]}


# Result review of part 5: the waits (seconds) before asking the arXiv API again after a rate-limited answer.
ARXIV_RETRY_WAITS = (30.0, 60.0, 120.0)


def resolve_arxiv_retrying(ident: str, live: bool) -> dict[str, Any]:
    """``resolve_arxiv``, asked again after each wait in ARXIV_RETRY_WAITS while the API answers a rate limit (HTTP 429
    or 503, or a body that is not XML); the last answer is returned, its reason marked when the limit never lifted."""
    got = resolve_arxiv(ident, live)
    for wait in ARXIV_RETRY_WAITS:
        why = str(got.get("why", ""))
        if got["ok"] or not ("HTTP 429" in why or "HTTP 503" in why or "not XML" in why):
            return got
        print(f"verify: arXiv API rate limit for {ident} ({why}); asking again in {wait:.0f} s", file=sys.stderr)
        time.sleep(wait)
        got = resolve_arxiv(ident, live)
    if not got["ok"]:
        got = dict(got, why=str(got.get("why", "")) + f" (rate limited after {len(ARXIV_RETRY_WAITS) + 1} attempts: re-run the check)")
    return got


def resolve_doi(doi: str, basis: str, live: bool) -> dict[str, Any]:
    """Title (with subtitle), first author's family name and the year on the declared basis, from Crossref."""
    got = _cached_get("crossref_" + doi.replace("/", "_").replace(":", "_") + ".json", "https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/:()"), live)
    if got["status"] != 200:
        return {"ok": False, "why": f"DOI {doi} did not resolve (HTTP {got['status']})"}
    m = json.loads(got["body"])["message"]
    title = " ".join((m.get("title") or [""])[0].split())
    subtitle = " ".join((m.get("subtitle") or [""])[0].split()) if m.get("subtitle") else ""
    first = (m.get("author") or [{}])[0]
    parts = (m.get(basis) or {}).get("date-parts") or [[None]]
    # Part 2's result review (F2-8): every year Crossref records for the work, so a citation's print or online year can be
    # compared with it.
    years = {((m.get(b) or {}).get("date-parts") or [[None]])[0][0] for b in ("issued", "published-print", "published-online", "published")} - {None}
    return {"ok": True, "title": title, "subtitle": subtitle, "first_author": first.get("family") or first.get("name") or "", "year": parts[0][0], "years": years, "cached": got["cached"]}


def check_identifier(ident: dict[str, Any], live: bool) -> tuple[str, str]:
    """PASS, FAIL or SKIP (a URL: no registry to resolve, so nothing is checked) with the reason."""
    kind, value = ident["type"], ident["value"]
    if kind == "arxiv":
        got = resolve_arxiv_retrying(value, live)
    elif kind == "doi":
        got = resolve_doi(value, ident.get("year_basis", "issued"), live)
    else:
        return "SKIP", f"{kind} {value}: not an arXiv id or DOI (URL and sha256 recorded; no registry to resolve, nothing checked)"
    if not got["ok"]:
        return "FAIL", got["why"]
    want_title = C.norm_title(ident["title"])
    titles = {C.norm_title(got["title"])}
    if got.get("subtitle"):
        titles.add(C.norm_title(got["title"] + " " + got["subtitle"]))
    problems = []
    if want_title not in titles:
        problems.append(f"title {got['title']!r} != {ident['title']!r}")
    have_author = C.norm_name(got["first_author"])
    want_author = C.norm_name(ident["first_author"])
    if not (have_author == want_author or (kind == "arxiv" and (have_author.endswith(" " + want_author) or have_author == want_author))):
        problems.append(f"first author {got['first_author']!r} != {ident['first_author']!r}")
    if got["year"] != ident["year"]:
        problems.append(f"year {got['year']} != {ident['year']}")
    where = " (cached response)" if got.get("cached") else ""
    if problems:
        return "FAIL", f"{kind} {value}: " + "; ".join(problems) + where
    # Result review of part 5 (F5-13): an empty registry author makes the first-author comparison check nothing.
    if not got["first_author"]:
        printed = f"; the printed first author the catalog records is {ident['first_author_printed']!r} ({ident.get('first_author_printed_check', 'not checked')[:60]}...)" if ident.get("first_author_printed") else ""
        return "PASS", f"{kind} {value}: title and year match; the registry records no first author, so the first-author comparison checks none{printed}{where}"
    return "PASS", f"{kind} {value}: title, first author and year match{where}"


def check_first_page(source: dict[str, Any], pages: list[str]) -> tuple[str, str] | None:
    """F2-8: a source with no DOI or arXiv id needs a recorded first_page_check whose title, first author and date occur
    on page 1 of its extraction (None: the source has a DOI or arXiv id, so the registry check applies)."""
    if any(i["type"] in ("doi", "arxiv") for i in source["identifiers"]):
        return None
    fpc = source.get("first_page_check")
    if not fpc:
        return "FAIL", "no DOI or arXiv id, and no first_page_check recorded"
    page1 = C.normalise(pages[0] if pages else "").casefold()
    fields = ("title", "first_author") + (("date",) if fpc.get("date") else ())
    missing = [f for f in fields if not fpc.get(f) or C.normalise(fpc[f]).casefold() not in page1]
    # A URL identifier's own title, first author and year (lane F2's mutation test planted errors there) must agree
    # with the same page: its title and first author on page 1, its year the recorded date's.
    date_year = re.search(r"\d{4}", fpc.get("date") or "")
    for ident in source["identifiers"]:
        for field in ("title", "first_author"):
            if ident.get(field) and C.normalise(ident[field]).casefold() not in page1:
                missing.append(f"the URL identifier's {field}")
        if isinstance(ident.get("year"), int) and date_year and ident["year"] != int(date_year.group(0)):
            missing.append(f"the URL identifier's year {ident['year']} (the page's date: {fpc['date']})")
    if missing:
        return "FAIL", f"first page check: {', '.join(missing)} not on page 1"
    return "PASS", "first page check: " + ", ".join(f"{f} {fpc[f]!r}" for f in fields[1:]) + " and the title on page 1, and every URL identifier's recorded title, first author and year agree with it"


def check_citation_year(source: dict[str, Any], live: bool) -> tuple[str, str]:
    """F2-8: the citation string's first parenthesised year against the identifiers' years (Crossref's issued, print and
    online years; arXiv's first-version year) and a first-page-checked date's year. PASS when it is one of them; SKIP when
    there is none to compare, or when it lies one to three years after the latest (a venue's or a print volume's year,
    which no registry here records: an arXiv preprint cited by its conference year, an article by its volume year); FAIL
    otherwise (earlier than every identifier year, or later by more than three)."""
    match = re.search(r"\((\d{4})[a-z]?\)", source.get("citation", ""))
    if not match:
        return "SKIP", "citation year: no '(YYYY)' in the citation string"
    year = int(match.group(1))
    allowed: set[int] = set()
    for ident in source["identifiers"]:
        # Only years a registry or the first page confirms count: a URL identifier's recorded year is not checked.
        if isinstance(ident.get("year"), int) and ident["type"] in ("doi", "arxiv"):
            allowed.add(ident["year"])
        if ident["type"] == "doi":
            got = resolve_doi(ident["value"], ident.get("year_basis", "issued"), live)
            allowed |= got.get("years", set()) if got.get("ok") else set()
    found = re.search(r"\d{4}", (source.get("first_page_check") or {}).get("date") or "")
    if found:
        allowed.add(int(found.group(0)))
    what = f"citation year {year} against the identifiers' years {sorted(allowed) or 'none'}"
    if year in allowed:
        return "PASS", what
    if not allowed or 1 <= year - max(allowed) <= 3:
        return "SKIP", what + ": a later venue or volume year, or no year to compare, which no registry here records"
    return "FAIL", what


def iter_excerpts(source: dict[str, Any]):
    """Every (label, excerpt, page) a source carries: claims, effects (excerpt and table cells), screen grades and the
    per-claim reading's grades (part 2's result review, decision E3)."""
    for claim in source.get("claims", []):
        yield f"claim {claim['id']}", claim["excerpt"], claim["page"]
    for effect in source.get("effects", []):
        yield f"effect {effect['id']}", effect["excerpt"], effect["page"]
        if effect.get("table_cells"):
            yield f"effect {effect['id']} table cells", effect["table_cells"], effect.get("table_page", effect["page"])
    for grade, item in sorted((source.get("screen") or {}).items()):
        if isinstance(item, dict) and item.get("excerpt"):
            yield f"screen {grade}", item["excerpt"], item["page"]
    for grade, item in sorted(((source.get("screen_per_claim") or {}).get("grades") or {}).items()):
        if isinstance(item, dict) and item.get("excerpt"):
            yield f"screen per claim {grade}", item["excerpt"], item["page"]
    # Part 3 (2026-12-07): part 2's per-source grades, moved to a superseded field, and v1.1's grades (PR-5.2 per unit:
    # S1, S2 and S5 per unit, S3 and S4 once per source; protocol_part3.md, P3-1).
    for grade, item in sorted((source.get("screen_part2_per_source") or {}).items()):
        if isinstance(item, dict) and item.get("excerpt"):
            yield f"screen part 2 per source {grade}", item["excerpt"], item["page"]
    for label, item in screen_v11_items(source):
        if item.get("excerpt"):
            yield label, item["excerpt"], item["page"]


def screen_v11_items(source: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    """Part 3: every grade record of a source's v1.1 screen (``screen_v11``): S3 and S4, then each unit's S1, S2, S5."""
    screen = source.get("screen_v11") or {}
    items = [(f"screen v1.1 {grade}", screen[grade]) for grade in ("S3", "S4") if isinstance(screen.get(grade), dict)]
    for unit in screen.get("units") or []:
        items += [(f"screen v1.1 {unit.get('id', '?')} {grade}", unit[grade]) for grade in ("S1", "S2", "S5") if isinstance(unit.get(grade), dict)]
    return items


def is_fail(line: str) -> bool:
    """Whether a report line ("[key] R|I|E PASS|FAIL ...") records a failure.

    Part 2 (2026-12-04) found that part 1's test, ``" FAIL" in line.split("]", 1)[1][:6]``, looked at " E FAI" and
    so never counted a failure: its FAIL count was 0 whatever happened. Every failing check was still listed as
    UNVERIFIED (verify() records each one there), so part 1's "0 UNVERIFIED" stands; its "0 FAIL" carried no
    information."""
    fields = line.split("] ", 1)[1].split(" ", 2)
    return len(fields) > 1 and fields[1].rstrip(":") == "FAIL"


def is_skip(line: str) -> bool:
    """Whether a report line records a check that had nothing to check (part 2's result review, F2-8)."""
    fields = line.split("] ", 1)[1].split(" ", 2)
    return len(fields) > 1 and fields[1].rstrip(":") == "SKIP"


def verify(catalogue: dict[str, Any], live: bool) -> tuple[list[str], dict[str, Any]]:
    lines: list[str] = []
    results: dict[str, Any] = {"sources": {}, "unverified": []}
    for source in catalogue["sources"]:
        key, raw_key = source["source_id"], source["raw_id"]
        res: dict[str, Any] = {"raw": None, "identifiers": [], "excerpts": {}}
        meta_path = C.RAW / raw_key / "meta.json"
        if not meta_path.exists():
            res["raw"] = "FAIL: no fetch record"
        else:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            src_path = C.REPO / meta["source"] if meta.get("origin") == "fetch" else None
            if src_path is None:
                res["raw"] = "FAIL: not a raw fetch (local copy)"
            else:
                digest = C.sha256_file(src_path)
                ok = digest == meta["sha256"] == source["raw_sha256"]
                # Part 2: one scratch file per process, so concurrent verify runs cannot overwrite each other's.
                regen = SCRATCH / raw_key / f"text.{os.getpid()}.txt"
                regen.parent.mkdir(parents=True, exist_ok=True)
                if src_path.suffix == ".pdf":
                    C.pdf_to_text(src_path, regen)
                else:
                    regen.write_text(C.html_to_text(src_path.read_bytes()), encoding="utf-8")
                same_text = C.sha256_file(regen) == C.sha256_file(C.RAW / raw_key / "text.txt")
                regen.unlink(missing_ok=True)
                res["raw"] = ("PASS" if ok and same_text else "FAIL") + f": sha256 {digest[:16]} (catalogue {source['raw_sha256'][:16]}), extraction reproduced: {same_text}"
        lines.append(f"[{key}] R {res['raw']}")
        pages = pages_of(raw_key) if (C.RAW / raw_key / "text.txt").exists() else []
        checks = [check_identifier(ident, live) for ident in source["identifiers"]]
        first_page = check_first_page(source, pages)
        if first_page is not None:
            checks.append(first_page)
        checks.append(check_citation_year(source, live))
        for status, msg in checks:
            res["identifiers"].append(f"{status}: {msg}")
            lines.append(f"[{key}] I {status} {msg}")
        for label, excerpt, page in iter_excerpts(source):
            words = C.word_count(excerpt)
            hits, mode = find_pages(pages, excerpt)
            ok = words <= 50 and page in hits
            why = f"{words} words; found on page(s) {hits or 'none'} ({mode}); stated page {page}"
            res["excerpts"][label] = ("PASS: " if ok else "FAIL: ") + why
            lines.append(f"[{key}] E {'PASS' if ok else 'FAIL'} {label}: {why}")
            if not ok:
                results["unverified"].append({"source": key, "item": label, "why": why})
        id_fail = any(r.startswith("FAIL") for r in res["identifiers"])
        if id_fail or not str(res["raw"]).startswith("PASS"):
            results["unverified"].append({"source": key, "item": "source", "why": "identifier or raw-bytes check failed"})
        results["sources"][key] = res
    return lines, results


def fill_pages(keys: list[str]) -> int:
    """Draft helper: give every excerpt without a page the first page it occurs on; report the ones not found."""
    missing = 0
    (C.L1_TMP / "cat").mkdir(parents=True, exist_ok=True)
    for draft in sorted((C.L1_TMP / "draft").glob("*.json")):
        if keys and draft.stem not in keys:
            continue
        path = C.L1_TMP / "cat" / draft.name
        source = json.loads(draft.read_text(encoding="utf-8"))
        pages = pages_of(source["raw_key"])
        items = list(source.get("claims", [])) + list(source.get("effects", [])) + [v for v in (source.get("screen") or {}).values() if isinstance(v, dict)]
        # Part 3: v1.1's screen and part 2's superseded per-source grades carry excerpts too.
        items += [item for _, item in screen_v11_items(source)] + [v for v in (source.get("screen_part2_per_source") or {}).values() if isinstance(v, dict)]
        for item in items:
            for field, page_field in (("excerpt", "page"), ("table_cells", "table_page")):
                if not item.get(field) or item.get(page_field):
                    continue
                hits, mode = find_pages(pages, item[field])
                if hits:
                    item[page_field] = hits[0]
                    if len(hits) > 1 or mode != "plain":
                        print(f"{path.stem}: {item.get('id', '?')} {field}: pages {hits} ({mode}); took {hits[0]}")
                else:
                    missing += 1
                    print(f"{path.stem}: NOT FOUND {item.get('id', '?')} {field}: {item[field][:90]}")
                if C.word_count(item[field]) > 50:
                    print(f"{path.stem}: TOO LONG {item.get('id', '?')} {field}: {C.word_count(item[field])} words")
        path.write_text(json.dumps(source, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return 1 if missing else 0


def check_entries(names: list[str], label: str, live: bool, out_dir: str = "part2") -> int:
    """Part 2 (2026-12-04): verify chosen entries of tmp/reeval/l1/cat/ (file stems) before the build, writing nothing
    under reports/: the same R, I and E checks as ``run``, reported to stdout and to tmp/reeval/l1/part2/check_LABEL.txt.
    Lets several part-2 processes check their own entries without racing on the committed outputs."""
    sources = []
    for name in names:
        path = C.L1_TMP / "cat" / f"{name}.json"
        src = json.loads(path.read_text(encoding="utf-8"))
        meta_path = C.RAW / src["raw_key"] / "meta.json"
        src["raw_sha256"] = json.loads(meta_path.read_text(encoding="utf-8"))["sha256"] if meta_path.exists() else ""
        sources.append(C.output_fields(src))
    lines, results = verify({"sources": sources}, live)
    n_fail = sum(1 for line in lines if is_fail(line))
    # Part 5 (2026-12-11; protocol_part5.md P5-8): part 5's forks write their check reports under tmp/reeval/l1/part5/.
    if out_dir not in ("part2", "part3", "part4", "part5"):
        raise SystemExit(f"--dir must be part2, part3, part4 or part5, not {out_dir!r}")
    out = C.L1_TMP / out_dir / f"check_{label}.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join([f"UTC {C.utc_now()}; entries {', '.join(names)}; checks {len(lines)}; FAIL {n_fail}; UNVERIFIED {len(results['unverified'])}"] + lines) + "\n", encoding="utf-8")
    print(f"checks {len(lines)}; FAIL {n_fail}; UNVERIFIED {len(results['unverified'])} -> {C.rel(out)}")
    for line in lines:
        if is_fail(line):
            print(line)
    return 1 if n_fail else 0


def main(argv: list[str] | None = None) -> int:
    prereg = C.check_prereg()
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check", help="verify chosen tmp/reeval/l1/cat/ entries (file stems) into tmp/reeval/l1/part2/check_LABEL.txt; writes nothing under reports/")
    p.add_argument("names", nargs="+")
    p.add_argument("--label", required=True)
    p.add_argument("--live", action="store_true")
    p.add_argument("--dir", default="part2", help="part 3: the scratch subdirectory of tmp/reeval/l1/ the check report goes to (part2, part3 or, since part 4, part4; since part 5, part5)")
    p = sub.add_parser("locate")
    p.add_argument("key")
    p.add_argument("text")
    p = sub.add_parser("fillpages", help="set the page of every excerpt in the draft entries (tmp/reeval/l1/cat/*.json) that has none")
    p.add_argument("keys", nargs="*")
    p = sub.add_parser("run")
    p.add_argument("--catalogue", default=str(C.OUT / "catalogue.json"))
    p.add_argument("--live", action="store_true", help="re-query every identifier instead of using cached API responses")
    args = parser.parse_args(argv)
    if args.cmd == "check":
        return check_entries(args.names, args.label, args.live, args.dir)
    if args.cmd == "locate":
        hits, mode = find_pages(pages_of(args.key), args.text)
        print(f"{args.key}: pages {hits} ({mode}); {C.word_count(args.text)} words")
        return 0 if hits else 1
    if args.cmd == "fillpages":
        return fill_pages(args.keys)
    catalogue = json.loads(Path(args.catalogue).read_text(encoding="utf-8"))
    lines, results = verify(catalogue, args.live)
    n_fail = sum(1 for line in lines if is_fail(line))
    header = [
        "L1 citation verification (util/ad-hoc/2026-12-03_lmu_reeval_l1_verify_citations.py)",
        f"UTC: {C.utc_now()}",
        f"pre-registration: {prereg['path']} {prereg['version']} sha256 {prereg['sha256']}",
        f"catalogue: {C.rel(Path(args.catalogue))} sha256 {C.sha256_file(Path(args.catalogue))}",
        f"identifier responses: {'live' if args.live else 'cached where present (tmp/reeval/l1/verify_cache), live otherwise'}",
        f"checks: {len(lines)}; FAIL: {n_fail}; SKIP: {sum(1 for line in lines if is_skip(line))} (nothing checked: {sum(1 for line in lines if is_skip(line) and ' I SKIP url ' in line)} URL identifiers, which no registry resolves, and {sum(1 for line in lines if is_skip(line) and ' I SKIP citation year' in line)} citation years no registry here records, a later venue or volume year or none); UNVERIFIED items: {len(results['unverified'])}",
        "",
    ]
    report = "\n".join(header + lines) + "\n"
    C.OUT.mkdir(parents=True, exist_ok=True)
    (C.OUT / "verify_report.txt").write_text(report, encoding="utf-8")
    results.update({"prereg": prereg, "utc": C.utc_now(), "n_checks": len(lines), "n_fail": n_fail, "catalogue_sha256": C.sha256_file(Path(args.catalogue))})
    C.write_json(C.OUT / "verify_results.json", results)
    print("\n".join(header[:6]))
    for line in lines:
        if is_fail(line):
            print(line)
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main())
