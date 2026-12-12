#!/usr/bin/env python3
"""
Shared helpers for line L2 part A (the D4 rulings) of the LMU skill-study reevaluation arc.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-04
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L2 part A: plan Part 7; pre-registration
        PR-0.7 (7), (8), (13), (14), (17), PR-1.2e, PR-1.3, Part 3, Part 7 and Part 9)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md (Parts 4.4, 7 and 10);
         reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md (v1.4; written against v1.0);
         notes/JUNIPER_2026-12-04_JUNIPER-RECURRENCE_LMU-EQUITIES-BEST-PRACTICES-GAP-ANALYSIS.md

Loaded by the other ``2026-12-04_lmu_reeval_l2_*.py`` scripts through ``importlib`` (``load_common()`` in each).
Every path derives from this file's location. The pre-registration's sha256 is a constant here: ``check_prereg()``
refuses to continue when the file's bytes differ (its PR-0.3 and PR-8.1, which the line's brief extends to L2), and
every output records it with the version.

HTTP etiquette (the line's brief): one generic User-Agent (``lit-review/1.0``), no name, e-mail address, project or
host detail in any request, at least 3 s between two requests to one host and 6 s for arXiv, kept across processes by
an ``flock``-guarded state file under the line's scratch directory, no login and no cookies.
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
PREREG_LOG_PATH = REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "preregistration_phase1_log.md"
L2_TMP = REPO / "tmp" / "reeval" / "l2"
RAW = L2_TMP / "raw"
OUT = REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "l2"
NOTE = REPO / "notes" / "JUNIPER_2026-12-04_JUNIPER-RECURRENCE_LMU-EQUITIES-BEST-PRACTICES-GAP-ANALYSIS.md"
PINNED_ENV = REPO / "util" / "ad-hoc" / "2026-12-03_lmu_reeval_pinned_env.py"
USER_AGENT = "lit-review/1.0"
RATE_FILE = L2_TMP / "rate_state.json"
# The brief's floor: at least 3 s between two requests to one host, 6 s for arXiv.
ARXIV_HOSTS = ("export.arxiv.org", "arxiv.org")
MIN_INTERVAL_DEFAULT = 3.5
MIN_INTERVAL_ARXIV = 6.5


class L2Error(RuntimeError):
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
        while True:
            block = handle.read(1 << 20)
            if not block:
                break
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
        raise L2Error(f"pre-registration {rel(PREREG_PATH)} has sha256 {digest}, not {PREREG_SHA256} ({PREREG_VERSION}): refusing")
    return {"path": rel(PREREG_PATH), "sha256": digest, "version": PREREG_VERSION}


def _min_interval(host: str) -> float:
    return MIN_INTERVAL_ARXIV if host in ARXIV_HOSTS else MIN_INTERVAL_DEFAULT


def _rate_wait(host: str) -> None:
    """Sleep until this host's minimum interval has passed since the last request from any L2 process (the
    read-sleep-write cycle holds an exclusive ``flock``; a ``mkdir`` lock is not exclusive on this host)."""
    interval = _min_interval(host)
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


def http_get(url: str, accept: str | None = None, timeout: float = 120.0, retries: int = 2, allow_http: bool = False) -> dict[str, Any]:
    """GET a URL with the generic User-Agent; returns status, final URL, content type and the raw bytes.

    Redirects are followed by urllib, each hop to a new host waiting that host's interval is not possible inside
    urllib, so a redirect's final host is recorded and the next request to it waits its full interval. Plain HTTP is
    refused unless ``allow_http`` is set, which the sources script does only for a source whose bytes are pinned to a
    sha256 an independent fetch recorded (the caller refuses the bytes when they differ)."""
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" and not (allow_http and parsed.scheme == "http"):
        raise L2Error(f"refusing a non-HTTPS URL: {url}")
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
                final = response.geturl()
                final_host = urllib.parse.urlparse(final).netloc
                if final_host and final_host != parsed.netloc:
                    _rate_wait(final_host)
                return {"status": response.status, "final_url": final, "content_type": response.headers.get("Content-Type", ""), "body": body, "utc": utc_now()}
        except urllib.error.HTTPError as exc:
            last_error = f"HTTP {exc.code}"
            if exc.code in (429, 500, 502, 503, 504) and attempt < retries:
                time.sleep(15.0 * (attempt + 1))
                continue
            return {"status": exc.code, "final_url": url, "content_type": exc.headers.get("Content-Type", "") if exc.headers else "", "body": exc.read() if hasattr(exc, "read") else b"", "utc": utc_now()}
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_error = f"{type(exc).__name__}: {exc}"
            if attempt < retries:
                time.sleep(10.0 * (attempt + 1))
                continue
    raise L2Error(f"GET {url} failed: {last_error}")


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
    """Whitespace-normalized text for excerpt matching: NFKC (ligatures), dashes and quotes unified, soft hyphens
    dropped, runs of whitespace collapsed; with ``dehyphenate`` a hyphen before whitespace inside a word is removed
    (a line-break hyphen in the extraction). The same function is applied to the excerpt and to the source text."""
    text = unicodedata.normalize("NFKC", text).translate(_DASHES).translate(_QUOTES)
    text = text.replace("­", "")
    if dehyphenate:
        text = re.sub(r"(\w)-\s+(\w)", r"\1\2", text)
    return re.sub(r"\s+", " ", text).strip()


def norm_title(text: str) -> str:
    """A title compared across APIs: HTML entities decoded until stable, tags stripped, case folded, accents and
    punctuation dropped."""
    text = text or ""
    for _ in range(4):
        decoded = html.unescape(text)
        if decoded == text:
            break
        text = decoded
    text = re.sub(r"<[^>]+>", " ", text)
    # Dashes become separators BEFORE the ASCII fold: dropped by the fold, an en dash would glue its two words
    # ("Diebold–Mariano" -> "dieboldmariano"), so Crossref's typographic dashes would fail an exact comparison.
    text = text.translate(_DASHES)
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


def write_json(path: Path, obj: Any) -> str:
    """Write JSON (sorted keys, two-space indent, trailing newline) and return its sha256."""
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")
    path.write_bytes(data)
    return sha256_bytes(data)


def write_text(path: Path, text: str) -> str:
    """Write UTF-8 text with exactly one trailing newline and return its sha256."""
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (text.rstrip("\n") + "\n").encode("utf-8")
    path.write_bytes(data)
    return sha256_bytes(data)


def log_line(message: str) -> None:
    """Append one UTC-stamped line to the line's LOG.md (the brief: one line per step)."""
    L2_TMP.mkdir(parents=True, exist_ok=True)
    with open(L2_TMP / "LOG.md", "a", encoding="utf-8") as handle:
        handle.write(f"- {utc_now()} {message}\n")
