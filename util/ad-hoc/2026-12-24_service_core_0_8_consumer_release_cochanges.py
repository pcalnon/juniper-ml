"""Apply the service-core 0.8 cap and its co-changes to the juniper-canopy 0.11.0, juniper-data 0.18.1 and juniper-recurrence 0.9.2 release branches.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-24
Status: ad-hoc -- one-off (the three consumer releases that admit juniper-service-core 0.8)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-14_cascor_canopy_release_cochanges.py (the pattern); util/open_signed_pr.py;
         util/push_signed_commit.py; juniper-canopy#875, juniper-data#577, juniper-recurrence#279

Why this exists
---------------
juniper-cascor 0.15.0 requires ``juniper-service-core>=0.8.0,<0.9.0`` and these three packages cap it ``<0.8.0``. The
Overtoad ruled on 2026-12-23 that the wider cap rides each ``release/*`` branch, with no lock regeneration. The release
train builds only canopy's proposal (the other two read ``UP_TO_DATE``), and it bumps neither canopy's three fallback
version literals nor any pin.

* ``juniper-canopy``: run on a checkout of the train's ``release/juniper-canopy-v0.11.0`` branch.
* ``juniper-data`` and ``juniper-recurrence``: run on a checkout of ``main``; the edits include the version bump and
  the CHANGELOG move.

Each edit is exact text: its old text must occur once. Nothing is written unless every edit applies.

Usage
-----
    python3 util/ad-hoc/2026-12-24_service_core_0_8_consumer_release_cochanges.py <juniper-canopy|juniper-data|juniper-recurrence> <checkout>

Exit status: 0 written (the edited paths are printed); 2 refused (nothing written).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

_CAP_OLD = '    "juniper-service-core>=0.7.2,<0.8.0",\n'
_CAP_NEW = '    "juniper-service-core>=0.7.2,<0.9.0",\n'

_EDITS: dict[str, list[tuple[str, str, str]]] = {
    "juniper-canopy": [
        (
            "pyproject.toml",
            "    # the reinstall upgrades the wheel.\n" + _CAP_OLD,
            "    # the reinstall upgrades the wheel.\n"
            "    # Ceiling <0.9.0 (0.11.0, 2026-12-24; juniper-canopy#875): juniper-cascor\n"
            "    # 0.15.0 requires >=0.8.0,<0.9.0, so under <0.8.0 no environment could hold\n"
            "    # both. canopy imports only the two boot checks above, which 0.8.0 keeps.\n"
            "    # The floor and the lock stay at 0.7.2.\n" + _CAP_NEW,
        ),
        ("src/__init__.py", '    __version__ = "0.10.0"\n', '    __version__ = "0.11.0"\n'),
        ("juniper_canopy/__init__.py", '    __version__ = "0.10.0"\n', '    __version__ = "0.11.0"\n'),
        ("src/canopy_constants.py", 'def resolve_app_version(fallback: str = "0.10.0")', 'def resolve_app_version(fallback: str = "0.11.0")'),
        (
            "CHANGELOG.md",
            "`notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`, which does not record S24-Q3 yet; the\n  ruling is quoted in juniper-ml's\n",
            "`notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`, which records S24-Q3 as well; the\n  ruling is also quoted in juniper-ml's\n",
        ),
        (
            "CHANGELOG.md",
            "- **The three Sentry init tests check the options the installed juniper-observability passes, so they keep passing\n"
            "  once PyPI serves juniper-observability 0.4.3.** 0.4.3 (juniper-ml#2647; Release `juniper-observability-v0.4.3`,\n"
            "  cut 2026-11-26 02:04Z, at its `pypi` gate) passes",
            "- **The three Sentry init tests check the options the installed juniper-observability passes, so they pass on\n"
            "  juniper-observability 0.4.3 as well as on 0.4.2.** 0.4.3 (juniper-ml#2647; on PyPI since 2026-11-27, after this\n"
            "  change) passes",
        ),
        (
            "CHANGELOG.md",
            "  read those two options from the mocked `sentry_sdk.init` would fail with a `KeyError` on every unit leg once 0.4.3\n  is published:",
            "  read those two options from the mocked `sentry_sdk.init` would have failed with a `KeyError` on every unit leg once\n  0.4.3 was published:",
        ),
        (
            "CHANGELOG.md",
            "    initialises nothing and these tests fail, and canopy's sentry-sdk range is to be capped below 4. It reads the\n",
            "    initialises nothing and these tests fail, and the next entry caps canopy's sentry-sdk range below 4. It reads the\n",
        ),
        (
            "CHANGELOG.md",
            "    passed under observability 0.4.2 with sentry-sdk 3.0.1, today's CI, and under 0.4.3 with 2.77.0, and failed these\n"
            "    three under 0.4.3 with 3.0.1. Today's CI is green there only because these tests mock `sentry_sdk.init`: the real\n"
            "    init raises `TypeError` on 0.4.2 with any 3.x, and the lock pins that pair (the floor change below fixes it). CI's\n",
            "    passed under observability 0.4.2 with sentry-sdk 3.0.1, CI's pair that day, and under 0.4.3 with 2.77.0, and failed\n"
            "    these three under 0.4.3 with 3.0.1. CI was green there only because these tests mock `sentry_sdk.init`: the real\n"
            "    init raises `TypeError` on 0.4.2 with any 3.x, and the lock pinned that pair (the next entry fixes it). CI's\n",
        ),
        (
            "CHANGELOG.md",
            "  - The floors themselves follow in their own pull request once 0.4.3 is on PyPI: `juniper-observability>=0.4.3`, and\n",
            "  - The floors followed in their own pull request (#848, the next entry): `juniper-observability>=0.4.3`, and\n",
        ),
        (
            "CHANGELOG.md",
            "    with 3.0.1, with 2.77.0 and with 2.62.0.\n\n## [0.10.0] - 2026-11-15\n",
            "    with 3.0.1, with 2.77.0 and with 2.62.0.\n"
            "\n"
            "### Changed\n"
            "\n"
            "- **canopy installs beside juniper-cascor 0.15.0: the `juniper-service-core` range is `>=0.7.2,<0.9.0`** (was\n"
            "  `>=0.7.2,<0.8.0`; juniper-canopy#875). juniper-cascor 0.15.0 requires `juniper-service-core>=0.8.0,<0.9.0`, so pip\n"
            "  refused canopy 0.10.0 and cascor 0.15.0 in one environment, and an unpinned install of both chose cascor 0.14.0.\n"
            "  - canopy imports only service-core's two boot checks, `enforce_dependency_floors` and `enforce_auth_posture`.\n"
            "@@CANOPY_TESTS@@"
            "  - The floor and `requirements.lock` stay at 0.7.2, so the image does not change service-core.\n"
            "- **The dependency lock moved** (`requirements.lock`, which the image installs): 23 of its 61 pins, through the\n"
            "  regenerations of #825, #833, #843, #848, #853, #858 and #859. The notable runtime pins: `sentry-sdk` 2.74.0 -> 3.1.0\n"
            "  and `juniper-observability` 0.4.2 -> 0.4.4 (the Sentry entry under Fixed has what 3.x broke and the repair),\n"
            "  `fastapi` 0.162.5 -> 0.168.1, `uvicorn` 0.54.0 -> 0.57.0, `httpx` 0.28.1 -> 0.29.0, `dash` 4.5.0 -> 4.5.2, `plotly`\n"
            "  7.1.0 -> 7.2.0, `pydantic` 2.14.3 -> 2.14.4, `numpy` 2.5.4 -> 2.5.5 and `certifi` 2026.10.23 -> 2026.11.20, plus\n"
            "  thirteen smaller moves. Apart from the service-core ceiling (above) and the juniper-observability and sentry-sdk\n"
            "  ranges (Fixed), the wheel's declared requirements are unchanged.\n"
            "\n"
            "## [0.10.0] - 2026-11-15\n",
        ),
    ],
    "juniper-data": [
        ("pyproject.toml", 'version = "0.18.0"\n', 'version = "0.18.1"\n'),
        (
            "pyproject.toml",
            "    # consistency with the lock and the sibling services.\n" + _CAP_OLD,
            "    # consistency with the lock and the sibling services.\n"
            "    # Ceiling <0.9.0 (0.18.1, 2026-12-24; juniper-data#577): juniper-cascor\n"
            "    # 0.15.0 requires >=0.8.0,<0.9.0, so under <0.8.0 no environment could\n"
            "    # hold both. The floor and the lock stay at 0.7.2.\n" + _CAP_NEW,
        ),
        ("juniper_data/__init__.py", '    __version__ = "0.18.0"\n', '    __version__ = "0.18.1"\n'),
        ("AGENTS.md", "**Version**: 0.18.0\n**Last Updated**: 2026-12-05\n", "**Version**: 0.18.1\n**Last Updated**: 2026-12-24\n"),
        (
            "CHANGELOG.md",
            "## [Unreleased]\n\n### Fixed\n",
            "## [Unreleased]\n"
            "\n"
            "## [0.18.1] - 2026-12-24\n"
            "\n"
            "### Changed\n"
            "\n"
            "- **`juniper-data[api]` installs beside juniper-cascor 0.15.0: the `juniper-service-core` range is `>=0.7.2,<0.9.0`**\n"
            "  (was `>=0.7.2,<0.8.0`; juniper-data#577). juniper-cascor 0.15.0 requires `juniper-service-core>=0.8.0,<0.9.0`, so\n"
            "  pip refused `juniper-data[api]` 0.18.0 and cascor 0.15.0 in one environment.\n"
            "  - juniper-data imports only `enforce_auth_posture` from service-core, and no juniper-data code changed after 0.18.0.\n"
            "@@DATA_TESTS@@"
            "  - The floor and `requirements.lock` stay at 0.7.2, so the image does not change service-core.\n"
            "- **The image's dependency lock moved**: 23 of the 61 pins of `requirements.lock`, through #566, #571 and #574. The\n"
            "  major version is `pyarrow` 26.0.1 -> 27.0.0. The service stack: `fastapi` 0.165.0 -> 0.168.3, `starlette` 1.10.0 ->\n"
            "  1.11.2, `uvicorn` 0.55.0 -> 0.58.0, `uvloop` 0.23.0 -> 0.24.0, `pydantic-settings` 2.16.3 -> 2.16.4, `sentry-sdk`\n"
            "  3.0.2 -> 3.1.0 and `prometheus-client` 0.26.0 -> 0.27.0. The data stack: `huggingface-hub` 2.5.0 -> 2.8.0, `yfinance`\n"
            "  1.8.0 -> 1.9.0 and `curl-cffi` 0.17.0 -> 0.17.1. The other twelve pins move by a minor or patch version.\n"
            "\n"
            "### Fixed\n",
        ),
    ],
    "juniper-recurrence": [
        ("juniper-recurrence/juniper_recurrence/_version.py", '__version__ = "0.9.1"\n', '__version__ = "0.9.2"\n'),
        (
            "juniper-recurrence/pyproject.toml",
            "    # that app.py adds builds that throttle, which acts only when API keys are configured.\n" + _CAP_OLD,
            "    # that app.py adds builds that throttle, which acts only when API keys are configured.\n"
            "    # Ceiling raised to <0.9.0 (0.9.2, 2026-12-24; juniper-recurrence#279): juniper-cascor 0.15.0\n"
            "    # requires >=0.8.0,<0.9.0, so under <0.8.0 no environment could hold both. The floor and the\n"
            "    # image lock stay at 0.7.2.\n" + _CAP_NEW,
        ),
        ("AGENTS.md", "**Version**: 0.9.1\n**Last Updated**: 2026-12-20\n", "**Version**: 0.9.2\n**Last Updated**: 2026-12-24\n"),
        (
            "AGENTS.md",
            "| Application (FastAPI + CLI service) | `juniper-recurrence/` | `juniper-recurrence` | 0.9.1 |\n",
            "| Application (FastAPI + CLI service) | `juniper-recurrence/` | `juniper-recurrence` | 0.9.2 |\n",
        ),
        ("conf/conda_environment.yaml", "# Last Modified: 2026-12-08\n", "# Last Modified: 2026-12-24\n"),
        ("conf/conda_environment.yaml", "      - juniper-service-core>=0.7.2,<0.8.0\n", "      - juniper-service-core>=0.7.2,<0.9.0\n"),
        (
            "juniper-recurrence/CHANGELOG.md",
            "## [Unreleased]\n\n## [0.9.1]",
            "## [Unreleased]\n"
            "\n"
            "## [0.9.2] - 2026-12-24\n"
            "\n"
            "### Changed\n"
            "\n"
            "- **The app installs beside juniper-cascor 0.15.0: the `juniper-service-core` range is `>=0.7.2,<0.9.0`** (was\n"
            "  `>=0.7.2,<0.8.0`; juniper-recurrence#279). juniper-cascor 0.15.0 requires `juniper-service-core>=0.8.0,<0.9.0`, so\n"
            "  pip refused this app's 0.9.1 and cascor 0.15.0 in one environment. No application code changed.\n"
            "  - **What 0.8 changes here.** Its `create_app`, which builds this app, passes `telemetry=` with every one of FastAPI's\n"
            "    native OpenTelemetry switches off. The app uses no OpenTelemetry. On FastAPI 0.142 or later, a deployment that\n"
            "    had FastAPI instrument the app, through a registered OpenTelemetry provider or its auto-configuration, loses that\n"
            "    with service-core 0.8. Below 0.142 nothing changes.\n"
            "@@REC_TESTS@@"
            "  - The floor and the image lock stay at 0.7.2, so the image does not change service-core. A plain\n"
            "    `pip install -U juniper-recurrence` leaves an installed 0.7.2 in place, which the range still admits.\n"
            "\n"
            "## [0.9.1]",
        ),
    ],
}

_TESTS = {
    "@@CANOPY_TESTS@@": "    With service-core 0.8.0 installed, CI's unit selection gives 8597 passed and 16 skipped, and its integration\n"
    "    selection 569 passed and 41 skipped (Python 3.13).\n",
    "@@DATA_TESTS@@": "    With service-core 0.8.0 installed, CI's unit selection gives 2729 passed and 14 skipped, and its integration\n"
    "    selection 74 passed (Python 3.13).\n",
    "@@REC_TESTS@@": "  - The app's suite passes with service-core 0.8.0 and FastAPI 0.168.4 installed (606 passed, Python 3.13).\n",
}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo", choices=sorted(_EDITS))
    ap.add_argument("checkout", type=Path)
    args = ap.parse_args()
    texts: dict[str, str] = {}
    for rel, old, new in _EDITS[args.repo]:
        text = texts.get(rel) or (args.checkout / rel).read_text(encoding="utf-8")
        if text.count(old) != 1:
            print(f"ERROR: {rel}: old text occurs {text.count(old)} times, expected 1: {old[:90]!r}", file=sys.stderr)
            return 2
        for marker, line in _TESTS.items():
            if marker in new and not line:
                print(f"ERROR: {marker} has no measured result yet", file=sys.stderr)
                return 2
            new = new.replace(marker, line)
        texts[rel] = text.replace(old, new)
    for rel, text in texts.items():
        (args.checkout / rel).write_text(text, encoding="utf-8")
        print(rel)
    return 0


if __name__ == "__main__":
    sys.exit(main())
