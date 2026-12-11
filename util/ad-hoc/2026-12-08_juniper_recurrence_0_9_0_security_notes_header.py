#!/usr/bin/env python3
"""Fill the security template's advisory header in the juniper-recurrence 0.9.0 release notes.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-08
Status: ad-hoc -- one-off (the juniper-recurrence 0.9.0 cut)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-10-10_fill_security_notes_placeholders.py (the filler this drives);
         util/ad-hoc/2026-12-08_juniper_recurrence_0_9_0_cut_cochanges.py (the same cut's floors and CHANGELOG text);
         util/ad-hoc/2026-11-15_cascor_0_14_0_canopy_0_10_0_security_notes_header.py (the pattern: the same two patches);
         notes/releases/RELEASE_NOTES_juniper-observability_v0.4.2.md (the source of the rating and the class)

Why this exists
---------------
juniper-recurrence 0.9.0's CHANGELOG section has a ``### Security`` category, so the release train renders its notes
from the security template and leaves ``[PRIORITY_LEVEL]``, ``[SEVERITY]``, ``[VULNERABILITY_CLASS] ([CWE_ID])`` and
``[DEPENDABOT_ALERT_URL]`` in both the Release body and the archived notes, labeled "Security Patch" although 0.9.0 is
a minor release. The ceremony has no input for them. This holds the texts in one place, so the Release body and
``notes/releases/RELEASE_NOTES_juniper-recurrence_v0.9.0.md`` get the same header.

Unlike cascor 0.14.0, canopy 0.10.0 and data 0.18.0, which floor the same juniper-observability patch, this service
has no Sentry path: ``juniper_recurrence`` never calls ``configure_sentry`` and its image lock installs no
``sentry-sdk``. juniper-observability 0.4.2's notes say every vector it closes needs Sentry configured, so none of them
reaches this service, and the rating says so instead of copying the patch's own.

What the texts say was checked on 2026-12-08 against the release's own section (the ``### Security`` entry for
juniper-recurrence#233 and the floors the proposal's co-change raises), ``juniper_recurrence/app.py`` (the
``SecurityMiddleware`` it adds builds the default ``FailedAuthThrottle``, which counts only 401s, so it acts only where
``JUNIPER_RECURRENCE_API_KEYS`` is set), the image lock at juniper-recurrence ``main`` (``d9f1005f``: juniper-observability
0.4.2, juniper-service-core 0.7.2, no ``sentry-sdk``), ``publish-image.yml``'s run history (no image was published between
0.8.1's and this release's), juniper-ml 0.11.5's ``requires_dist`` on PyPI, and juniper-observability 0.4.2's and
juniper-service-core 0.7.2's archived notes. Two independent release-day reviews of the rendered body corrected the first
draft: findings C-1 and S-8 (no image carried the patches before this one), S-6 (severity), S-7 (API keys only), S-2 and
S-3 (juniper-ml's caps; default fits differ from 0.8.1's) and S-15 (the publish workflows' token scope); a second review of
those corrections fixed R2-2 (this field's grammar), R2-3 (the ``_FILE`` variant of the keys variable) and R2-5.

Usage
-----
    python3 util/ad-hoc/2026-12-08_juniper_recurrence_0_9_0_security_notes_header.py --in body.md --out filled.md

The filler refuses to write while any placeholder survives.
"""

from __future__ import annotations

import argparse
import subprocess  # nosec B404 -- argv form, no shell
import sys
from pathlib import Path

_FILLER = Path(__file__).resolve().parent / "2026-10-10_fill_security_notes_placeholders.py"

PRIORITY = "Low: the service never configures Sentry, so juniper-observability 0.4.2's fixes cannot reach it; upgrade with the release's other changes"
SEVERITY = "None: not reachable in this service"
VULN_CLASS = (
    "Fixed by juniper-observability 0.4.2, which this release floors under `[observability]` and which its image is the first to lock; "
    "not reachable in this service, which never configures Sentry: sensitive information sent to an external service "
    "([CWE-201](https://cwe.mitre.org/data/definitions/201.html))"
)
ADVISORY = (
    "None. Internal findings, fixed in juniper-observability 0.4.2, which its own notes rate Medium: round-42 finding F2 (2026-09-24) and the "
    "validation of consolidated-plan item P3-07 (2026-11-08); there is no CVE or Dependabot alert"
)
INTRO = (
    "This is a security-bearing minor release of `juniper-recurrence` v0.9.0. Its image is the first to carry `juniper-observability` 0.4.2 "
    "and `juniper-service-core` 0.7.2 (0.8.1's image locked 0.4.1 and 0.7.1; juniper-recurrence#233 moved the lock after 0.8.1, and no image "
    "was published in between), and the package now floors `juniper-service-core>=0.7.2,<0.8.0`, and "
    "`juniper-observability[prometheus]>=0.4.2,<0.5.0` under its optional `[observability]` extra. juniper-observability 0.4.2's fixes are "
    "all in its Sentry module (it scrubs Sentry transactions as well as error events, redacts parsed cookies and filters four more "
    "credential headers; its own notes rate them Medium). This service never configures Sentry and installs no `sentry-sdk`, so none of "
    "them reaches it: that floor keeps an environment consistent with the sibling services. juniper-service-core 0.7.2, a plain patch, "
    "changes the service only where API keys are configured (`JUNIPER_RECURRENCE_API_KEYS` or `JUNIPER_RECURRENCE_API_KEYS_FILE`): the default `FailedAuthThrottle` that its "
    "`SecurityMiddleware` builds now rounds a throttled client's `Retry-After` up instead of truncating it, so a client that waits as told "
    "is no longer rejected again. The publish workflows now grant `id-token: write` only to the jobs that upload (`### Fixed`); nothing "
    "that ships changes with that. The release also adds an opt-in input `alignment` to `POST /v1/train`, `POST /v1/crossval` and the "
    "`train` CLI, reported in every `diagnostics` block, which `juniper-recurrence-client` 0.3.1 cannot send yet, and floors "
    "`juniper-recurrence-model` at 0.8.0, which that field needs and which carries the GCV default's abstention, so a default fit can "
    "differ from 0.8.1's (`### Fixed`). juniper-ml 0.11.5's `[recurrence]` and `[all]` extras still cap `juniper-recurrence<0.9.0`: an "
    "install through them gets 0.8.1, and upgrading through them moves 0.9.0 back to 0.8.1 (`### Changed`)."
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
