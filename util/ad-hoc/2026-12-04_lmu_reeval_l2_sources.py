#!/usr/bin/env python3
"""
Line L2 part A (the D4 rulings): fetch the sources raw, extract their text, resolve every identifier exactly against
Crossref, and find every excerpt in its own source's extraction.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-04
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L2 part A: plan Part 7, L1's claim discipline
        in plan Part 6 and pre-registration PR-5.6)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-04_lmu_reeval_l2_common.py; util/ad-hoc/2026-12-04_lmu_reeval_l2_claims.py (the claims);
         reports/2026-12-03_lmu-skill-reevaluation/l2/sources_catalog.json (written by ``verify``);
         notes/JUNIPER_2026-12-04_JUNIPER-RECURRENCE_LMU-EQUITIES-BEST-PRACTICES-GAP-ANALYSIS.md (Part D4)

Subcommands
-----------
``fetch [KEY ...]``  GET each source's bytes (curl-equivalent, never a summarizing tool), keep them with their sha256
                     and a pdftotext extraction under tmp/reeval/l2/raw/<key>/ (never committed).
``verify``           Resolve every DOI through the Crossref API and fail on any mismatch of title, first author or year;
                     fail when an excerpt is longer than 50 words or does not occur, whitespace-normalized, in its own
                     source's extraction; cross-check L1 entries cited by key against L1's catalog (read only); write
                     the catalog and the report under reports/2026-12-03_lmu-skill-reevaluation/l2/.

The source list is this file's ``SOURCES``; the claims live in ``2026-12-04_lmu_reeval_l2_claims.py`` (``CLAIMS``),
written after reading each extraction. Nothing here writes into line L1's directories.

Edits after the line ran: on 2026-12-05 (session 3) ``_l1_catalogue`` reads L1's per-source field ``source_id``,
renamed from ``key`` when line L1 part 2 landed (juniper-ml#2909); the result review of the same day added Clark and
McCracken's (2001) open copy (its decision E8) and corrected three versions and evidence grades (the note's Part D4.10).
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
import urllib.parse
from pathlib import Path
from types import ModuleType
from typing import Any

HERE = Path(__file__).resolve().parent


def _load(name: str, filename: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {filename}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


C = _load("lmu_reeval_l2_common", "2026-12-04_lmu_reeval_l2_common.py")

# Each source: the URL fetched raw, the version it serves, and every identifier resolved exactly (title, first author
# and year as Crossref records them). ``published`` identifiers are resolved as metadata only where the fetched bytes
# are a working-paper version; the catalog says so per source.
SOURCES: dict[str, dict[str, Any]] = {
    "dm1995": {
        "url": "https://www.nber.org/system/files/working_papers/t0169/t0169.pdf",
        "citation": "Diebold, F. X. and Mariano, R. S. (1995). Comparing Predictive Accuracy. Journal of Business and Economic Statistics 13(3):253-263.",
        "fetched_version": "NBER Technical Working Paper 169 (1994); the published article may differ",
        "evidence_grade": "peer-reviewed and replicated (the standard test of equal predictive accuracy; textbook consensus)",
        "identifiers": [
            {"type": "doi", "value": "10.3386/t0169", "role": "fetched version", "title": "Comparing Predictive Accuracy", "first_author": "Diebold", "year": 1994},
            {"type": "doi", "value": "10.1080/07350015.1995.10524599", "role": "published version (metadata only)", "title": "Comparing Predictive Accuracy", "first_author": "Diebold", "year": 1995},
        ],
    },
    "diebold2015": {
        "url": "https://www.nber.org/system/files/working_papers/w18391/w18391.pdf",
        "citation": "Diebold, F. X. (2015). Comparing Predictive Accuracy, Twenty Years Later: A Personal Perspective on the Use and Abuse of Diebold-Mariano Tests. Journal of Business and Economic Statistics 33(1):1-9.",
        "fetched_version": "NBER Working Paper 18391 (2012); the published article may differ",
        "evidence_grade": "peer-reviewed (JBES invited article); one author's perspective on his own test",
        "identifiers": [
            {"type": "doi", "value": "10.3386/w18391", "role": "fetched version", "title": "Comparing Predictive Accuracy, Twenty Years Later: A Personal Perspective on the Use and Abuse of Diebold-Mariano Tests", "first_author": "Diebold", "year": 2012},
            {"type": "doi", "value": "10.1080/07350015.2014.983236", "role": "published version (metadata only)", "title": "Comparing Predictive Accuracy, Twenty Years Later: A Personal Perspective on the Use and Abuse of Diebold-Mariano Tests", "first_author": "Diebold", "year": 2015},
        ],
    },
    "hlw2017": {
        "url": "https://www.nottingham.ac.uk/research/groups/grangercentre/documents/17-03.pdf",
        "citation": "Harvey, D. I., Leybourne, S. J. and Whitehouse, E. J. (2017). Forecast evaluation tests and negative long-run variance estimates in small samples. International Journal of Forecasting 33(4):833-847.",
        "fetched_version": "Granger Centre Discussion Paper 17/03 (University of Nottingham); the published article may differ",
        "evidence_grade": "peer-reviewed (IJF); one author group (with Harvey, Leybourne and Newbold 1997, which shares two authors)",
        "identifiers": [
            {"type": "doi", "value": "10.1016/j.ijforecast.2017.05.001", "role": "published version (metadata only)", "title": "Forecast evaluation tests and negative long-run variance estimates in small samples", "first_author": "Harvey", "year": 2017},
        ],
    },
    "hln1997": {
        "url": None,
        "citation": "Harvey, D., Leybourne, S. and Newbold, P. (1997). Testing the equality of prediction mean squared errors. International Journal of Forecasting 13(2):281-291.",
        "fetched_version": "not fetched: no open copy was found (nor by the result review: OpenAlex closed, IDEAS links only the publisher); its correction is stated by hlw2017 (hlw-c5, hlw-c6) and named by ci2020 (ci-c7)",
        "evidence_grade": "peer-reviewed and replicated (the standard small-sample correction of the DM test)",
        "identifiers": [
            {"type": "doi", "value": "10.1016/S0169-2070(96)00719-4", "role": "published version (metadata only; content through hlw2017 and ci2020)", "title": "Testing the equality of prediction mean squared errors", "first_author": "Harvey", "year": 1997},
        ],
    },
    "ci2020": {
        "url": "https://eprints.whiterose.ac.uk/155897/15/jae.2756.pdf",
        "citation": "Coroneo, L. and Iacone, F. (2020). Comparing predictive accuracy in small samples using fixed-smoothing asymptotics. Journal of Applied Econometrics 35(4):391-409.",
        "fetched_version": "the published article (open access), from the White Rose repository",
        "evidence_grade": "peer-reviewed (JAE)",
        "identifiers": [
            {"type": "doi", "value": "10.1002/jae.2756", "role": "fetched version", "title": "Comparing predictive accuracy in small samples using fixed-smoothing asymptotics", "first_author": "Coroneo", "year": 2020},
        ],
    },
    "llsw2018": {
        "url": "https://discovery.ucl.ac.uk/10160486/1/har_JBES_v8.pdf",
        "citation": "Lazarus, E., Lewis, D. J., Stock, J. H. and Watson, M. W. (2018). HAR Inference: Recommendations for Practice. Journal of Business and Economic Statistics 36(4):541-559.",
        "fetched_version": "the accepted manuscript (har_JBES_v8) from UCL Discovery (the author-hosted published PDF answered HTTP 403); the published article may differ",
        "evidence_grade": "peer-reviewed (JBES, with discussion)",
        "identifiers": [
            {"type": "doi", "value": "10.1080/07350015.2018.1506926", "role": "published version (metadata only)", "title": "HAR Inference: Recommendations for Practice", "first_author": "Lazarus", "year": 2018},
        ],
    },
    "gw2006": {
        "url": "https://econwpa.ub.uni-muenchen.de/econ-wp/em/papers/0308/0308001.pdf",
        "citation": "Giacomini, R. and White, H. (2006). Tests of Conditional Predictive Ability. Econometrica 74(6):1545-1578.",
        "fetched_version": "EconWPA working paper 0308001 (its title page: 'This version: April 2003'; archived by EconWPA in August 2003; the eScholarship copy answered HTTP 403); the published article may differ",
        "evidence_grade": "peer-reviewed (Econometrica); one author group's framework, restated by an independent group (ci2020: ci-c6)",
        "identifiers": [
            {"type": "doi", "value": "10.1111/j.1468-0262.2006.00718.x", "role": "published version (metadata only)", "title": "Tests of Conditional Predictive Ability", "first_author": "Giacomini", "year": 2006},
        ],
    },
    "hln2011": {
        "url": "https://reinhardhansen.github.io/papers/2011HansenLundeNason-MCS-Econometrica.pdf",
        "citation": "Hansen, P. R., Lunde, A. and Nason, J. M. (2011). The Model Confidence Set. Econometrica 79(2):453-497.",
        "fetched_version": "the published article, author-hosted",
        "evidence_grade": "peer-reviewed (Econometrica)",
        "identifiers": [
            {"type": "doi", "value": "10.3982/ECTA5771", "role": "fetched version", "title": "The Model Confidence Set", "first_author": "Hansen", "year": 2011},
        ],
    },
    "kv2005": {
        "url": "https://cae.economics.cornell.edu/05-08.pdf",
        "citation": "Kiefer, N. M. and Vogelsang, T. J. (2005). A New Asymptotic Theory for Heteroskedasticity-Autocorrelation Robust Tests. Econometric Theory 21(6):1130-1164.",
        "fetched_version": "Cornell CAE Working Paper 05-08 (January 2005); the published article may differ",
        "evidence_grade": "peer-reviewed and replicated (Econometric Theory; fixed-b theory is the basis of later practice: llsw2018, ci2020)",
        "identifiers": [
            {"type": "doi", "value": "10.1017/S0266466605050565", "role": "published version (metadata only)", "title": "A New Asymptotic Theory for Heteroskedasticity-Autocorrelation Robust Tests", "first_author": "Kiefer", "year": 2005},
        ],
    },
    "west1996": {
        "url": None,
        "citation": "West, K. D. (1996). Asymptotic Inference about Predictive Ability. Econometrica 64(5):1067-1084.",
        "fetched_version": "not fetched: the EconWPA copy listed for it (9410002) served a different paper (West and Wilcox, on instrumental-variables estimators), set aside under raw/_discarded/; no other open copy was found; its content enters only as later sources state it",
        "evidence_grade": "peer-reviewed and replicated (Econometrica)",
        "identifiers": [
            {"type": "doi", "value": "10.2307/2171956", "role": "published version (metadata only)", "title": "Asymptotic Inference about Predictive Ability", "first_author": "West", "year": 1996},
        ],
    },
    "nw1987": {
        "url": "https://www.nber.org/system/files/working_papers/t0055/t0055.pdf",
        "citation": "Newey, W. K. and West, K. D. (1987). A Simple, Positive Semi-Definite, Heteroskedasticity and Autocorrelation Consistent Covariance Matrix. Econometrica 55(3):703-708.",
        "fetched_version": "NBER Technical Working Paper 55 (1986); the published article may differ",
        "evidence_grade": "peer-reviewed and replicated (textbook consensus)",
        "identifiers": [
            {"type": "doi", "value": "10.3386/t0055", "role": "fetched version", "title": "A Simple, Positive Semi-Definite, Heteroskedasticity and Autocorrelation Consistent Covariance Matrix", "first_author": "Newey", "year": 1986},
            {"type": "doi", "value": "10.2307/1913610", "role": "published version (metadata only)", "title": "A Simple, Positive Semi-Definite, Heteroskedasticity and Autocorrelation Consistent Covariance Matrix", "first_author": "Newey", "year": 1987},
        ],
    },
    "nw1994": {
        "url": "https://www.nber.org/system/files/working_papers/t0144/t0144.pdf",
        "citation": "Newey, W. K. and West, K. D. (1994). Automatic Lag Selection in Covariance Matrix Estimation. Review of Economic Studies 61(4):631-653.",
        "fetched_version": "NBER Technical Working Paper 144; the published article may differ",
        "evidence_grade": "peer-reviewed and replicated (textbook consensus)",
        "identifiers": [
            {"type": "doi", "value": "10.3386/t0144", "role": "fetched version (its title page lists Kenneth D. West first and is dated September 1993; Crossref's record for NBER's DOI gives 1995, the year basis checked here)", "title": "Automatic Lag Selection in Covariance Matrix Estimation", "first_author": "West", "year": 1995},
            {"type": "doi", "value": "10.2307/2297912", "role": "published version (metadata only)", "title": "Automatic Lag Selection in Covariance Matrix Estimation", "first_author": "Newey", "year": 1994},
        ],
    },
    "andrews1991": {
        "url": None,
        "citation": "Andrews, D. W. K. (1991). Heteroskedasticity and Autocorrelation Consistent Covariance Matrix Estimation. Econometrica 59(3):817-858.",
        "fetched_version": "not fetched: the Cowles Foundation's copy of Discussion Paper 877R now redirects to a site search, and Yale EliScholar's PDF answered HTTP 403 (2026-12-04); cited for no claim",
        "evidence_grade": "peer-reviewed and replicated (textbook consensus)",
        "identifiers": [
            {"type": "doi", "value": "10.2307/2938229", "role": "published version (metadata only)", "title": "Heteroskedasticity and Autocorrelation Consistent Covariance Matrix Estimation", "first_author": "Andrews", "year": 1991},
        ],
    },
    "cm2001": {
        "url": "http://fmwww.bc.edu/RePEc/es2000/0319.pdf",
        "http_sha256": "d5e737530ea2f4cd4b2fecae4b2d0a73642eeb6d1ed0c72a4a60f85e346ae58b",
        "citation": "Clark, T. E. and McCracken, M. W. (2001). Tests of equal forecast accuracy and encompassing for nested models. Journal of Econometrics 105(1):85-110.",
        "fetched_version": "Federal Reserve Bank of Kansas City Research Working Paper 99-11 (October 1999), the copy in Boston College's RePEc archive, which the result review found (the Kansas City Fed's own copy timed out three times on 2026-12-04); fetched over plain HTTP, the host offering no TLS, its bytes pinned to the sha256 of the review's own fetch; the published article may differ",
        "evidence_grade": "peer-reviewed (J. Econometrics); one author group with cw2007 (they share Todd Clark: PR-5.3)",
        "identifiers": [
            {"type": "doi", "value": "10.1016/S0304-4076(01)00071-9", "role": "published version (metadata only)", "title": "Tests of equal forecast accuracy and encompassing for nested models", "first_author": "Clark", "year": 2001},
        ],
    },
    "cw2007": {
        "url": "https://www.nber.org/system/files/working_papers/t0326/t0326.pdf",
        "citation": "Clark, T. E. and West, K. D. (2007). Approximately normal tests for equal predictive accuracy in nested models. Journal of Econometrics 138(1):291-311.",
        "fetched_version": "NBER Technical Working Paper 326 (August 2006); the published article may differ",
        "evidence_grade": "peer-reviewed (J. Econometrics); one author group with cm2001 (they share Todd Clark: PR-5.3)",
        "identifiers": [
            {"type": "doi", "value": "10.3386/t0326", "role": "fetched version (its title page lists Todd E. Clark first; Crossref's and NBER's records list Kenneth D. West first, the basis checked here)", "title": "Approximately Normal Tests for Equal Predictive Accuracy in Nested Models", "first_author": "West", "year": 2006},
            {"type": "doi", "value": "10.1016/j.jeconom.2006.05.023", "role": "published version (metadata only)", "title": "Approximately normal tests for equal predictive accuracy in nested models", "first_author": "Clark", "year": 2007},
        ],
    },
    "patton2011_l2": {
        "url": "https://www.uts.edu.au/sites/default/files/qfr-archive-02/QFR-rp175.pdf",
        "citation": "Patton, A. J. (2011). Volatility forecast comparison using imperfect volatility proxies. Journal of Econometrics 160(1):246-256.",
        "fetched_version": "working paper of 13 April 2006 (QFRC Research Paper 175), the version L1's patton2011 fetched; the published article may differ",
        "evidence_grade": "peer-reviewed (J. Econometrics)",
        "l1_key": "patton2011",
        "identifiers": [
            {"type": "doi", "value": "10.1016/j.jeconom.2010.03.034", "role": "published version (metadata only)", "title": "Volatility forecast comparison using imperfect volatility proxies", "first_author": "Patton", "year": 2011},
        ],
    },
}


def fetch(keys: list[str]) -> int:
    """Fetch each source's raw bytes and extract its text; a source already on disk is re-hashed, not re-fetched."""
    C.check_prereg()
    failures = 0
    for key in keys or list(SOURCES):
        spec = SOURCES[key]
        url = spec.get("url")
        if not url:
            C.log_line(f"sources fetch {key}: no URL (metadata only)")
            continue
        folder = C.RAW / key
        folder.mkdir(parents=True, exist_ok=True)
        meta_path = folder / "meta.json"
        raw_path = folder / "source.bin"
        if raw_path.exists() and meta_path.exists():
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            if C.sha256_file(raw_path) == meta.get("sha256"):
                print(f"{key}: present, sha256 {meta['sha256'][:16]}")
                continue
        http_pin = spec.get("http_sha256")
        if url.startswith("http://") and not http_pin:
            failures += 1
            print(f"{key}: FAILED plain HTTP without a pinned sha256")
            continue
        try:
            response = C.http_get(url, allow_http=bool(http_pin))
        except C.L2Error as exc:
            failures += 1
            print(f"{key}: FAILED {exc}")
            C.log_line(f"sources fetch {key}: FAILED ({exc})")
            continue
        body = response["body"]
        if http_pin and C.sha256_bytes(body) != http_pin:
            failures += 1
            print(f"{key}: FAILED the bytes' sha256 {C.sha256_bytes(body)} is not the pinned {http_pin}; nothing written")
            C.log_line(f"sources fetch {key}: FAILED (sha256 differs from the pin; nothing written)")
            continue
        meta = {"key": key, "url": url, "final_url": response["final_url"], "status": response["status"], "content_type": response["content_type"], "fetched_utc": response["utc"], "bytes": len(body), "sha256": C.sha256_bytes(body), "user_agent": C.USER_AGENT}
        if http_pin:
            meta["transport"] = "plain HTTP (the host offers no TLS); the bytes equal the sha256 pinned from an independent fetch"
        ok = response["status"] == 200 and body[:5] == b"%PDF-"
        meta["is_pdf"] = ok
        raw_path.write_bytes(body)
        if ok:
            text_path = folder / "text.txt"
            C.pdf_to_text(raw_path, text_path)
            meta["text_sha256"] = C.sha256_file(text_path)
            meta["text_chars"] = len(text_path.read_text(encoding="utf-8", errors="replace"))
        else:
            failures += 1
        C.write_json(meta_path, meta)
        print(f"{key}: HTTP {response['status']} {response['content_type']} {len(body)} bytes pdf={ok}")
        C.log_line(f"sources fetch {key}: HTTP {response['status']}, {len(body)} bytes, pdf={ok}, sha256 {meta['sha256'][:16]}")
    return 1 if failures else 0


def _crossref(doi: str) -> dict[str, Any]:
    """Crossref's record for a DOI: title, first author's family name, and the years Crossref states."""
    response = C.http_get("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe=""), accept="application/json")
    if response["status"] != 200:
        return {"status": response["status"]}
    message = json.loads(response["body"].decode("utf-8")).get("message", {})
    authors = message.get("author") or []
    first = next((a for a in authors if a.get("sequence") == "first"), authors[0] if authors else {})
    years = {}
    for field in ("published-print", "published-online", "published", "issued", "posted", "created"):
        parts = (message.get(field) or {}).get("date-parts") or [[None]]
        if parts and parts[0] and parts[0][0]:
            years[field] = int(parts[0][0])
    return {"status": 200, "title": (message.get("title") or [""])[0], "first_author": first.get("family", ""), "years": years, "type": message.get("type"), "container": (message.get("container-title") or [""])[0]}


def _resolve(identifier: dict[str, Any]) -> dict[str, Any]:
    """Exact resolution: normalized title equal, first author's family name equal, year among Crossref's stated years
    (``published-print`` first, as L1's verifier reads it; any listed year is reported)."""
    record = _crossref(identifier["value"])
    out: dict[str, Any] = {"type": identifier["type"], "value": identifier["value"], "role": identifier["role"], "expected": {k: identifier[k] for k in ("title", "first_author", "year")}, "crossref": record}
    if record.get("status") != 200:
        out["result"] = "FAIL"
        out["reason"] = f"Crossref HTTP {record.get('status')}"
        return out
    title_mode = "exact (normalized)"
    title_ok = C.norm_title(record["title"]) == C.norm_title(identifier["title"])
    if not title_ok and C.norm_title(record["title"]).replace(" ", "") == C.norm_title(identifier["title"]).replace(" ", ""):
        title_ok = True
        title_mode = "whitespace-insensitive (the registry's title differs only by spacing)"
    author_source = "crossref"
    first_author = record["first_author"]
    if not first_author:
        first_author = _openalex_first_author(identifier["value"])
        author_source = "openalex (Crossref's record lists no author)"
        out["openalex_first_author"] = first_author
    author_ok = C.norm_name(first_author) == C.norm_name(identifier["first_author"])
    primary_year = record["years"].get("published-print") or record["years"].get("published") or record["years"].get("issued")
    year_ok = primary_year == identifier["year"]
    out["checks"] = {"title": title_ok, "title_mode": title_mode, "first_author": author_ok, "first_author_source": author_source, "year": year_ok, "year_basis": primary_year}
    out["result"] = "PASS" if (title_ok and author_ok and year_ok) else "FAIL"
    return out


def _openalex_first_author(doi: str) -> str:
    """The first author's family name in OpenAlex's record of a DOI (used only where Crossref's lists no author)."""
    response = C.http_get("https://api.openalex.org/works/https://doi.org/" + urllib.parse.quote(doi, safe="/"), accept="application/json")
    if response["status"] != 200:
        return ""
    work = json.loads(response["body"].decode("utf-8"))
    authorships = work.get("authorships") or []
    first = next((a for a in authorships if a.get("author_position") == "first"), authorships[0] if authorships else {})
    name = (first.get("author") or {}).get("display_name", "")
    return name.split()[-1] if name else ""


def _title_page_check(key: str, title: str) -> dict[str, Any]:
    """The fetched bytes are the cited work: its title occurs (normalized, spacing ignored) in the extraction's first
    6,000 characters. A check the identifier resolution cannot make: a repository can serve the wrong file under a
    right listing (run 1's EconWPA copy for West 1996 was another paper)."""
    text = _text_for(key)
    if text is None:
        return {"result": "NO TEXT"}
    head = C.norm_title(text[:6000]).replace(" ", "")
    found = C.norm_title(title).replace(" ", "") in head
    return {"result": "PASS" if found else "FAIL", "title": title}


def _text_for(key: str) -> str | None:
    path = C.RAW / key / "text.txt"
    return path.read_text(encoding="utf-8", errors="replace") if path.exists() else None


def _find(excerpt: str, text: str, ocr: bool = False) -> str:
    """'exact' when the normalized excerpt occurs in the normalized text, 'dehyphenated' when it occurs only with
    line-break hyphens removed from both; for an OCR text only, 'nospace (OCR)' when it occurs with every whitespace
    character removed from both (the OCR engine drops spaces between English words); else 'absent'."""
    if C.normalise(excerpt) in C.normalise(text):
        return "exact"
    if C.normalise(excerpt, dehyphenate=True) in C.normalise(text, dehyphenate=True):
        return "dehyphenated"
    if ocr:
        squeeze_e = "".join(C.normalise(excerpt, dehyphenate=True).split())
        squeeze_t = "".join(C.normalise(text, dehyphenate=True).split())
        if squeeze_e in squeeze_t:
            return "nospace (OCR)"
    return "absent"


def _l1_catalogue() -> dict[str, Any]:
    path = C.REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "l1" / "catalogue.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    return {"path": C.rel(path), "sha256": C.sha256_file(path), "sources": {s["source_id"]: s for s in data["sources"]}}


def verify() -> int:
    """Resolve, find and write the catalog; exit non-zero when anything fails."""
    prereg = C.check_prereg()
    claims_mod = _load("lmu_reeval_l2_claims", "2026-12-04_lmu_reeval_l2_claims.py")
    claims: dict[str, list[dict[str, Any]]] = claims_mod.CLAIMS
    l1_refs: dict[str, list[str]] = claims_mod.L1_CLAIMS_CITED
    l1 = _l1_catalogue()
    report: list[str] = [f"L2 part A source verification, {C.utc_now()}", f"pre-registration {prereg['path']} {prereg['version']} sha256 {prereg['sha256']}", ""]
    failures = 0
    catalog: dict[str, Any] = {"prereg": prereg, "utc": C.utc_now(), "user_agent": C.USER_AGENT, "l1_catalogue": {"path": l1["path"], "sha256": l1["sha256"]}, "sources": [], "l1_cited": []}
    for key, spec in SOURCES.items():
        meta_path = C.RAW / key / "meta.json"
        meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
        entry: dict[str, Any] = {"key": key, "citation": spec["citation"], "fetched_version": spec["fetched_version"], "evidence_grade": spec["evidence_grade"], "raw_url": spec.get("url"), "raw_sha256": meta.get("sha256"), "raw_fetched_utc": meta.get("fetched_utc"), "text_sha256": meta.get("text_sha256"), "identifiers": [], "claims": []}
        if spec.get("url"):
            raw_ok = bool(meta) and meta.get("is_pdf") and C.sha256_file(C.RAW / key / "source.bin") == meta.get("sha256") and C.sha256_file(C.RAW / key / "text.txt") == meta.get("text_sha256")
            entry["raw_check"] = "PASS" if raw_ok else "FAIL"
            if not raw_ok:
                failures += 1
            report.append(f"[{entry['raw_check']}] {key}: raw {meta.get('sha256')} text {meta.get('text_sha256')}")
            entry["title_page_check"] = _title_page_check(key, spec["identifiers"][0]["title"])
            if entry["title_page_check"]["result"] != "PASS":
                failures += 1
            report.append(f"    [{entry['title_page_check']['result']}] title page shows '{spec['identifiers'][0]['title']}'")
        else:
            entry["raw_check"] = "NOT FETCHED"
            report.append(f"[NOT FETCHED] {key}: {spec['fetched_version']}")
        if spec.get("l1_key"):
            l1_entry = l1["sources"].get(spec["l1_key"], {})
            entry["l1_key"] = spec["l1_key"]
            entry["l1_raw_sha256"] = l1_entry.get("raw_sha256")
            same = l1_entry.get("raw_sha256") == meta.get("sha256")
            entry["l1_raw_match"] = same
            report.append(f"    L1 {spec['l1_key']} raw sha256 {l1_entry.get('raw_sha256')}: {'IDENTICAL bytes' if same else 'DIFFERENT bytes'}")
        for identifier in spec["identifiers"]:
            resolved = _resolve(identifier)
            entry["identifiers"].append(resolved)
            if resolved["result"] != "PASS":
                failures += 1
            cr = resolved["crossref"]
            report.append(f"    [{resolved['result']}] doi {identifier['value']} ({identifier['role']}): '{cr.get('title')}' / {cr.get('first_author')} / {cr.get('years')}")
        text = _text_for(key)
        is_ocr = str(meta.get("text_method", "")).startswith("OCR")
        entry["text_method"] = meta.get("text_method", "pdftotext (the PDF's text layer)") if text is not None else None
        for claim in claims.get(key, []):
            result = dict(claim)
            words = C.word_count(claim["excerpt"])
            result["words"] = words
            if text is None:
                result["found"] = "no extraction"
                result["result"] = "UNVERIFIED"
            else:
                result["found"] = _find(claim["excerpt"], text, ocr=is_ocr)
                result["result"] = "PASS" if (result["found"] != "absent" and words <= 50) else "FAIL"
            if result["result"] != "PASS":
                failures += 1
            entry["claims"].append(result)
            report.append(f"    [{result['result']}] {claim['id']} ({claim['locator']}; {words} words; {result['found']})")
        catalog["sources"].append(entry)
    for l1_key, claim_ids in l1_refs.items():
        l1_entry = l1["sources"].get(l1_key)
        if l1_entry is None:
            failures += 1
            report.append(f"[FAIL] L1 key {l1_key} absent from L1's catalog")
            continue
        present = {c["id"]: c for c in l1_entry.get("claims", [])}
        for claim_id in claim_ids:
            ok = claim_id in present
            if not ok:
                failures += 1
            catalog["l1_cited"].append({"l1_key": l1_key, "claim_id": claim_id, "present_in_l1_catalogue": ok, "excerpt": present.get(claim_id, {}).get("excerpt"), "locator": present.get(claim_id, {}).get("locator"), "l1_raw_sha256": l1_entry.get("raw_sha256")})
            report.append(f"[{'PASS' if ok else 'FAIL'}] L1 {l1_key}:{claim_id} cited by key (L1's own verification governs it)")
    catalog["failures"] = failures
    sha_catalog = C.write_json(C.OUT / "sources_catalog.json", catalog)
    report.append("")
    report.append(f"failures: {failures}")
    report.append(f"sources_catalog.json sha256 {sha_catalog}")
    C.write_text(C.OUT / "sources_verify_report.txt", "\n".join(report))
    C.log_line(f"sources verify: {failures} failures; catalog sha256 {sha_catalog[:16]}")
    print("\n".join(report[-3:]))
    return 1 if failures else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_fetch = sub.add_parser("fetch", help="fetch sources raw and extract their text")
    p_fetch.add_argument("keys", nargs="*")
    sub.add_parser("verify", help="resolve identifiers and find every excerpt")
    args = parser.parse_args(argv)
    if args.cmd == "fetch":
        return fetch(args.keys)
    return verify()


if __name__ == "__main__":
    sys.exit(main())
