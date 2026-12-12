#!/usr/bin/env python3
"""
Shared helpers for line L1 (the literature review) of the LMU skill-study reevaluation arc.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L1: plan Part 6; pre-registration Parts 2 and 5)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md (Part 6);
         reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md (PR-2.2, PR-2.3, PR-5.1 to PR-5.6, PR-8.1);
         notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md

Loaded by the other ``2026-12-03_lmu_reeval_l1_*.py`` scripts through ``importlib`` (``load_common()`` in each).
Every path derives from this file's location. The pre-registration's sha256 is a constant here: ``check_prereg()``
refuses to continue when the file's bytes differ (PR-0.3, PR-8.1), and every output records it with the version.

HTTP etiquette (plan Part 6; the brief): one generic User-Agent, no name, e-mail address or project detail in any
request, a minimum interval per host kept across processes, no login, no cookies.
"""

from __future__ import annotations

import datetime as _dt
import fcntl
import hashlib
import html
import json
import re
import subprocess  # nosec B404 -- runs pdftotext only, with an argument list
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
PREREG_PATH = REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "preregistration_phase1.md"
PREREG_SHA256 = "03cfac6505d317ad080b85c3726694509e43f56f7d5bafd4e8f21ff0239414ed"
PREREG_VERSION = "v1.4"
L1_TMP = REPO / "tmp" / "reeval" / "l1"
RAW = L1_TMP / "raw"
SEARCH = L1_TMP / "search"
OUT = REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "l1"
# The line's own requests (2026-12-03, before the result review) sent "juniper-lit-review/1.0", which names the
# project; the raw/*/meta.json records keep what was sent. Changed by the result review (finding L1F-6).
USER_AGENT = "lit-review/1.0"
RATE_FILE = L1_TMP / "rate_state.json"
# Minimum seconds between two requests to one host (arXiv asks for 3 s; part 2 raised its API to 6 s after "Rate
# exceeded" answers while four processes shared it; the others are conservative).
MIN_INTERVAL = {"export.arxiv.org": 6.0, "arxiv.org": 4.0, "api.semanticscholar.org": 3.5, "api.crossref.org": 1.0, "api.openalex.org": 1.0}
DEFAULT_INTERVAL = 2.0


class L1Error(RuntimeError):
    """A refusal: the pre-registration changed, a fetch failed, or a check did not pass."""


def utc_now() -> str:
    """The current UTC time, ISO 8601 to the second."""
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_bytes(data: bytes) -> str:
    """sha256 of a byte string."""
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    """sha256 of a file's bytes."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def rel(path: Path) -> str:
    """A path relative to the repository root, for records."""
    try:
        return str(Path(path).resolve().relative_to(REPO))
    except ValueError:
        return str(path)


def check_prereg() -> dict[str, str]:
    """Refuse to run unless the pre-registration's bytes are the version this script checks (``PREREG_SHA256``)."""
    digest = sha256_file(PREREG_PATH)
    if digest != PREREG_SHA256:
        raise L1Error(f"pre-registration {rel(PREREG_PATH)} has sha256 {digest}, not {PREREG_SHA256} ({PREREG_VERSION}): refusing")
    return {"path": rel(PREREG_PATH), "sha256": digest, "version": PREREG_VERSION}


def _rate_wait(host: str) -> None:
    """Sleep until this host's minimum interval has passed since the last request from any L1 process.

    Part 2 (2026-12-04) runs several processes at once, so the read-sleep-write cycle holds an exclusive ``flock`` on
    a lock file beside the state file: two processes can no longer both read the same last-request time and send
    together. (A ``mkdir`` lock is not used: on this host it is not exclusive.)"""
    interval = MIN_INTERVAL.get(host, DEFAULT_INTERVAL)
    RATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(RATE_FILE.with_suffix(".lock"), "a", encoding="utf-8") as lock:
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        try:
            state: dict[str, float] = {}
            if RATE_FILE.exists():
                try:
                    state = json.loads(RATE_FILE.read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    state = {}
            wait = state.get(host, 0.0) + interval - time.time()
            if wait > 0:
                time.sleep(wait)
            state[host] = time.time()
            RATE_FILE.write_text(json.dumps(state), encoding="utf-8")
        finally:
            fcntl.flock(lock.fileno(), fcntl.LOCK_UN)


def http_get(url: str, accept: str | None = None, timeout: float = 90.0, retries: int = 2) -> dict[str, Any]:
    """GET a URL with the generic User-Agent; returns status, final URL, content type and the raw bytes."""
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in ("https", "http"):
        raise L1Error(f"refusing a non-HTTP URL: {url}")
    headers = {"User-Agent": USER_AGENT}
    if accept:
        headers["Accept"] = accept
    last_error = ""
    for attempt in range(retries + 1):
        _rate_wait(parsed.netloc)
        request = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:  # nosec B310 -- scheme checked above
                body = response.read()
                return {"status": response.status, "final_url": response.geturl(), "content_type": response.headers.get("Content-Type", ""), "body": body, "utc": utc_now()}
        except urllib.error.HTTPError as exc:
            last_error = f"HTTP {exc.code}"
            if exc.code in (429, 500, 502, 503, 504) and attempt < retries:
                time.sleep(10.0 * (attempt + 1))
                continue
            return {"status": exc.code, "final_url": url, "content_type": exc.headers.get("Content-Type", "") if exc.headers else "", "body": exc.read() if hasattr(exc, "read") else b"", "utc": utc_now()}
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_error = f"{type(exc).__name__}: {exc}"
            if attempt < retries:
                time.sleep(5.0 * (attempt + 1))
                continue
    raise L1Error(f"GET {url} failed: {last_error}")


def pdf_to_text(pdf: Path, out: Path) -> None:
    """Extract a PDF's text with pdftotext (reading order, pages separated by form feeds)."""
    subprocess.run(["pdftotext", "-enc", "UTF-8", str(pdf), str(out)], check=True, capture_output=True, timeout=300)  # nosec B603 B607


def html_to_text(data: bytes) -> str:
    """Tag-stripped text of an HTML or XML document (scripts and styles dropped), entities decoded."""
    text = data.decode("utf-8", errors="replace")
    text = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", text)
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    return html.unescape(text)


_DASHES = dict.fromkeys(map(ord, "‐‑‒–—―−﹘﹣－"), "-")
_QUOTES = {ord("‘"): "'", ord("’"): "'", ord("‚"): "'", ord("‛"): "'", ord("“"): '"', ord("”"): '"', ord("„"): '"', ord("´"): "'", ord("`"): "'"}


def normalise(text: str, dehyphenate: bool = False) -> str:
    """Whitespace-normalised text for excerpt matching: NFKC (ligatures), dashes and quotes unified, runs of
    whitespace collapsed; with ``dehyphenate`` a hyphen before whitespace inside a word is removed (a line-break
    hyphen in the extraction)."""
    text = unicodedata.normalize("NFKC", text).translate(_DASHES).translate(_QUOTES)
    text = text.replace("­", "")
    if dehyphenate:
        text = re.sub(r"(\w)-\s+(\w)", r"\1\2", text)
    return re.sub(r"\s+", " ", text).strip()


def norm_title(text: str) -> str:
    """A title compared across APIs: HTML entities decoded until stable (Crossref double-escapes some, for example
    '&amp;amp;'), tags stripped, dashes and quotes unified, case folded, accents and punctuation dropped.

    Dashes and quotes are unified BEFORE non-ASCII characters are dropped (session 3, 2026-12-05): dropping first glued
    the words around a non-ASCII dash ("Time–Frequency" became "timefrequency" while "Time-Frequency" became "time
    frequency"), so the build's duplicate detection missed two pairs of records (the L2 note's D4.9 found the pattern
    in its twin)."""
    text = text or ""
    for _ in range(4):
        decoded = html.unescape(text)
        if decoded == text:
            break
        text = decoded
    text = re.sub(r"<[^>]+>", " ", text)
    text = text.translate(_DASHES).translate(_QUOTES)
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii").casefold()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def norm_name(text: str) -> str:
    """A family name compared across APIs: accents dropped, case folded, letters only."""
    text = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode("ascii").casefold()
    return re.sub(r"[^a-z]+", " ", text).strip()


def word_count(text: str) -> int:
    """Words in an excerpt (whitespace-separated tokens)."""
    return len(text.split())


# Output field names (session 3, 2026-12-05). The per-source entries under tmp/reeval/l1/cat/ name a source's citation key
# `key` and its raw fetch's key `raw_key`; the committed outputs (catalogue.json, q6_values_check.json) name them
# `source_id` and `raw_id`, because the repository's secret scanner (gitleaks' generic-api-key rule) reads a citation key
# written after a field named "key" as a credential.
OUTPUT_FIELD_NAMES = {"key": "source_id", "raw_key": "raw_id"}


def output_fields(entry: dict[str, Any]) -> dict[str, Any]:
    """A per-source entry with the output field names (OUTPUT_FIELD_NAMES); every other field unchanged."""
    return {OUTPUT_FIELD_NAMES.get(name, name): value for name, value in entry.items()}


def write_json(path: Path, obj: Any) -> str:
    """Write JSON (sorted keys, two-space indent, trailing newline) and return its sha256."""
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")
    path.write_bytes(data)
    return sha256_bytes(data)
