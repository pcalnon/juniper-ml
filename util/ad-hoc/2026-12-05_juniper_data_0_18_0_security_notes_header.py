#!/usr/bin/env python3
"""Fill the security template's advisory header in the juniper-data 0.18.0 release notes.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-05
Status: ad-hoc -- one-off (the juniper-data 0.18.0 cut)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
Related: util/ad-hoc/2026-10-10_fill_security_notes_placeholders.py (the filler this drives);
         util/ad-hoc/2026-11-15_cascor_0_14_0_canopy_0_10_0_security_notes_header.py (the pattern);
         notes/releases/RELEASE_NOTES_juniper-observability_v0.4.2.md (the source of the rating and the class)

Why this exists
---------------
juniper-data 0.18.0's CHANGELOG section has a ``### Security`` category, so the release train renders its notes from
the security template and leaves ``[PRIORITY_LEVEL]``, ``[SEVERITY]``, ``[VULNERABILITY_CLASS] ([CWE_ID])`` and
``[DEPENDABOT_ALERT_URL]`` in both the Release body and the archived notes, labeled "Security Patch" although 0.18.0
is a minor release. The ceremony has no input for them. This holds the texts in one place, so the Release body and
``notes/releases/RELEASE_NOTES_juniper-data_v0.18.0.md`` get the same header.

What the texts say was checked on 2026-12-05 against the release's own CHANGELOG section (the ``### Security`` entry
for juniper-data#525, and #554 under ``### Fixed``), the image lock at juniper-data ``main`` (``a8c36db3``:
juniper-observability 0.4.4, juniper-service-core 0.7.2; 0.17.1's lock held 0.4.1 and 0.7.1), and the ``[api]``
floors of the 0.18.0 proposal (``juniper-observability>=0.4.3``, ``juniper-service-core>=0.7.2``). What still ships
is ``notes/releases/RELEASE_NOTES_juniper-observability_v0.4.4.md`` § Known Issues, and the default change is the
release's W5.7 entry (juniper-data#486). An independent release-day review of the rendered body (findings D18-1 to
D18-21) checked the rest; D18-7 and D18-15 added the last two sentences of ``INTRO``.

Usage
-----
    python3 util/ad-hoc/2026-12-05_juniper_data_0_18_0_security_notes_header.py --in body.md --out filled.md

The filler refuses to write while any placeholder survives.
"""

from __future__ import annotations

import argparse
import subprocess  # nosec B404 -- argv form, no shell
import sys
from pathlib import Path

_FILLER = Path(__file__).resolve().parent / "2026-10-10_fill_security_notes_placeholders.py"

PRIORITY = "High: upgrade every juniper-data deployment that reports to Sentry (`JUNIPER_DATA_SENTRY_DSN` set)"
SEVERITY = "Medium"
VULN_CLASS = (
    "Fixed by juniper-observability 0.4.2, which this release's image supersedes (it installs 0.4.4) and its `[api]` extra floors past "
    "(`>=0.4.3`): sensitive information sent to an external service ([CWE-201](https://cwe.mitre.org/data/definitions/201.html))"
)
ADVISORY = (
    "None. Internal findings, fixed in juniper-observability 0.4.2, which its own notes rate Medium: round-42 finding F2 (2026-09-24) and the "
    "validation of consolidated-plan item P3-07 (2026-11-08); there is no CVE or Dependabot alert"
)
INTRO = (
    "This is a security-bearing minor release of `juniper-data` v0.18.0. Its image moves from `juniper-observability` 0.4.1 to 0.4.4, and its "
    "`[api]` extra now floors `juniper-observability>=0.4.3` and `juniper-service-core>=0.7.2`. Since 0.4.2, `configure_sentry`, which the "
    "service calls at startup, scrubs Sentry transactions as well as error events, redacts the request's parsed cookies and filters four more "
    "credential headers. Under 0.4.1, which the 0.17.1 image installs, once `JUNIPER_DATA_SENTRY_DSN` was set, a request's "
    "`Sec-WebSocket-Protocol`, `X-CSRF-Token` and `X-XSRF-Token` headers reached Sentry in every error event and transaction, whatever "
    "`send_pii` said. With `JUNIPER_DATA_SENTRY_SEND_PII` on (opt-in, off by default), every sampled transaction also carried the raw "
    "`X-API-Key`, and a cookie under any name the SDK's denylist lacks reached events and transactions alike. A deployment with no Sentry DSN "
    "sent nothing to Sentry. Not fixed here, and left by juniper-observability 0.4.4's notes for 0.4.5 (R-OBS-SC-3) to decide: with a DSN set, a "
    "client address in a `Forwarded`, `X-Client-IP`, `CF-Connecting-IP`, `True-Client-IP` or `X-Cluster-Client-IP` header reaches error "
    "events and sampled transactions (spans, on sentry-sdk 3.x) raw, whatever `send_pii` says, and a Sentry Log carries a log record's "
    "`extra` fields raw. Where sentry-sdk 2.x is installed (the image installs 3.0.2), a request-body field whose name the SDK's denylist "
    "lacks is sent raw too. The release's other `Security` entries harden CI's Gitleaks scans and change nothing that ships. It also changes "
    "a default: an `equities` or `equities_seq` request that loses some of the symbols it names now gets 422, where 0.17.1 minted a "
    "dataset without them (`### Changed`)."
)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--in", dest="src", required=True, help="the rendered notes (the Release body, or the archive file)")
    ap.add_argument("--out", required=True, help="where the filled notes are written")
    args = ap.parse_args()
    command = [
        sys.executable, str(_FILLER), "--in", args.src, "--out", args.out,
        "--priority", PRIORITY, "--severity", SEVERITY, "--vuln-class", VULN_CLASS, "--advisory", ADVISORY, "--intro", INTRO, "--minor",
    ]
    return subprocess.run(command, check=False).returncode  # nosec B603


if __name__ == "__main__":
    sys.exit(main())
