#!/usr/bin/env python
# ---------------------------------------------------------------------------
# Project     : Juniper
# Sub-Project : juniper-ml (ad-hoc)
# Application : canopy E2E validation arc
# Author      : Paul Calnon
# License     : MIT License
# Created     : 2026-10-26
# Status      : ad-hoc — Phase 16's orchestrator gate helper; RETAINED as provenance (owner policy 2026-08-25)
# ---------------------------------------------------------------------------
"""Scan every path in a list (one per line) for e-mail and secret shapes, and print each hit's file and a masked form,
never the hit itself.

The e-mail rule skips ``noreply`` addresses and dash's ``output@<hex>`` callback ids, as the probe archiver does; the
secret rule is the report archiver's widened ``SECRET_RE``. Phase 16's rounds run it on every path the PR changes
(``git diff --cached --name-only f694a450``, after ``git add``). Rounds 4 to 6 ran it from the orchestrator's tmpfs
scratchpad; round 7 moved it here (Lane 16P-R7B's MINOR 5). One edit: the age-key prefix is split across two adjacent
raw strings, so this file does not match its own rule; the pattern is unchanged.

    python3 util/ad-hoc/2026-10-26_phase16_orchestrator_email_secret_scan.py <file listing the paths>
"""
import re
import sys
from pathlib import Path

EMAIL = re.compile(r"\b([A-Za-z0-9._%+-]+)@([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,})\b")
HEXISH = re.compile(r"^[0-9a-f]{16,}")
SECRET = re.compile(
    r"(gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----"
    r"|(?<![A-Za-z0-9])sk-[A-Za-z0-9_-]{20,}|(?<![A-Za-z0-9])hf_[A-Za-z0-9]{20,}|(?<![A-Za-z0-9])pypi-[A-Za-z0-9_-]{50,}"
    r"|xox[abposr]-[A-Za-z0-9-]{10,}|AGE-SECRET-"
    r"KEY-|eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,})"
)


def main(listing):
    paths = [p.strip() for p in Path(listing).read_text(encoding="utf-8").splitlines() if p.strip()]
    emails, secrets, unread = [], [], []
    for p in paths:
        try:
            text = Path(p).read_text(encoding="utf-8")
        except (UnicodeDecodeError, FileNotFoundError) as e:
            unread.append((p, type(e).__name__))
            continue
        for m in EMAIL.finditer(text):
            if m.group(1).lower().endswith("noreply") or HEXISH.match(m.group(2)):
                continue
            emails.append((p, text.count("\n", 0, m.start()) + 1))
        for m in SECRET.finditer(text):
            s = m.group(0)
            secrets.append((p, text.count("\n", 0, m.start()) + 1, s[:6] + "…" + f"({len(s)} chars)"))
    print(f"paths {len(paths)}; email shapes {len(emails)}; secret shapes {len(secrets)}; unreadable {len(unread)}")
    for e in emails:
        print("  email shape at", e)
    for s in secrets:
        print("  secret shape at", s)
    for u in unread:
        print("  unreadable", u)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
