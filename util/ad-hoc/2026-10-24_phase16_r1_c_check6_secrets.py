#!/usr/bin/env python3
# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-C (records, consistency, conventions and hygiene) (lane 'c').
# Its own probe, copied from the lane's tmpfs scratch path 'check6_secrets.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed, 0 unused import(s), 0 unread global(s) renamed.
"""Lane 16P-C item 6: scan the extracted changed files for email addresses and secret/token shapes.
Prints FILE NAMES AND COUNTS ONLY -- never a match. For emails, also prints the count of distinct
addresses per file and whether the domain is a known placeholder (example.com etc.), without the address.

Usage: check6_secrets.py <dir>
"""
import os
import re
import sys
from collections import Counter


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


root = sys.argv[1]
PATTERNS = {
    "email": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}"),
    "github_token": re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}\b|\bgithub_pat_[A-Za-z0-9_]{40,}\b"),
    "aws_key": re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
    "slack": re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b"),
    "openai_anthropic": re.compile(r"\bsk-(?:ant-)?[A-Za-z0-9_-]{20,}\b"),
    "hf_token": re.compile(r"\bhf_[A-Za-z0-9]{30,}\b"),
    "pypi_token": re.compile(r"\bpypi-[A-Za-z0-9_-]{50,}\b"),
    "private_key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY"),
    "age_secret": re.compile(r"AGE-SECRET-KEY-1[A-Z0-9]{50,}"),
    "jwt": re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),
    "bearer": re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._~+/-]{20,}=*"),
    "assign_secret": re.compile(r"(?i)\b(?:password|passwd|secret|api[_-]?key|token|passphrase)\b\s*[:=]\s*['\"][^'\"\s]{8,}['\"]"),
    "url_with_creds": re.compile(r"\b[a-z][a-z0-9+.-]*://[^/\s:@]+:[^/\s@]+@"),
}
PLACEHOLDER = re.compile(r"@(?:example\.(?:com|org|net)|users\.noreply\.github\.com|noreply\.[a-z.]+|localhost)$", re.I)
totals = Counter()
emails_by_file = {}
for dp, _, fs in os.walk(root):
    for f in sorted(fs):
        p = os.path.join(dp, f)
        rel = os.path.relpath(p, root)
        try:
            s = _p16_read(p, encoding="utf-8", errors="replace")
        except OSError:
            continue
        for name, pat in PATTERNS.items():
            ms = pat.findall(s)
            if not ms:
                continue
            if name == "email":
                # drop obvious non-emails like versions "x@1.2.3" are not matched by the TLD rule; drop python decorators? (no @ prefix word)
                distinct = set(ms)
                ph = sum(1 for m in distinct if PLACEHOLDER.search(m))
                emails_by_file[rel] = (len(ms), len(distinct), ph)
            else:
                print(f"{name}: {rel}: {len(ms)}")
            totals[name] += len(ms)
print("--- email addresses (file: occurrences, distinct, distinct-placeholder-domains) ---")
for rel, (n, d, ph) in sorted(emails_by_file.items()):
    print(f"  {rel}: {n}, {d}, {ph}")
print("totals:", dict(totals))
