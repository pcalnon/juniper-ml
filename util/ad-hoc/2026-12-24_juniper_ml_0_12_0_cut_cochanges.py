#!/usr/bin/env python3
"""The juniper-ml 0.12.0 cut's co-changes: the ruled floors, the compatibility paragraph, and ``[0.12.0]``'s wording.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-24
Status: ad-hoc -- one-off (the juniper-ml 0.12.0 release proposal, juniper-ml#3108)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-24_service_core_0_8_consumer_release_cochanges.py (the three consumer releases);
         util/ad-hoc/2026-12-21_juniper_ml_0_11_7_cut_cochanges.py (the 0.11.7 cut)

Why this exists
---------------
juniper-cascor 0.15.0 and later require ``juniper-service-core>=0.8.0,<0.9.0``. juniper-canopy 0.11.0, juniper-data
0.18.1 and juniper-recurrence 0.9.2 are the first releases that admit it. The Overtoad ruled on 2026-12-23 that
juniper-ml 0.12.0 floors those three, so that ``pip install -U`` moves an existing environment to them.
juniper-cascor's floor stays ``>=0.12.0``, so a plain ``pip install -U`` leaves an installed cascor 0.14.0 in place
(checked with pip on 2026-12-24); the CHANGELOG entry says so.

The floors ride the release branch. A separate PR before the proposal would have to write them into the ``0.11.x``
row of ``docs/REFERENCE.md``'s matrix, and the cut would then have to restore that row.

Each edit is exact text and states how often its old text must occur. Nothing is written unless every edit applies.
Run it on a checkout of the train's ``release/juniper-ml-v0.12.0`` branch.

Usage
-----
    python3 util/ad-hoc/2026-12-24_juniper_ml_0_12_0_cut_cochanges.py <checkout>

Exit status: 0 written (the edited paths are printed); 2 refused (nothing written).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

_CANOPY = "juniper-canopy[juniper-cascor,juniper-data]"
_REC_OLD, _REC_NEW = "juniper-recurrence>=0.9.0,<0.10.0", "juniper-recurrence>=0.9.2,<0.10.0"
_SERVERS_OLD = f"`{_CANOPY}>=0.9.0`, `juniper-cascor[api,juniper-data]>=0.12.0`, `juniper-data[api]>=0.17.1` "
_SERVERS_NEW = f"`{_CANOPY}>=0.11.0`, `juniper-cascor[api,juniper-data]>=0.12.0`, `juniper-data[api]>=0.18.1`"
_REC_ROW_OLD = f"`juniper-recurrence-model>=0.8.0,<0.9.0`, `{_REC_OLD}`, `juniper-recurrence-client>=0.3.0,<0.5.0` "
_REC_ROW_NEW = _REC_ROW_OLD.replace(_REC_OLD, _REC_NEW)
_EXTRAS_TABLE = [(_SERVERS_OLD, _SERVERS_NEW), (_REC_ROW_OLD, _REC_ROW_NEW)]

#: file -> [(old, new)]; every old text must occur exactly once when its edit runs.
_EDITS: dict[str, list[tuple[str, str]]] = {
    "pyproject.toml": [
        (
            "# out: cascor's [ml] and canopy's [demo] are deliberately not requested.\nservers = [\n",
            "# out: cascor's [ml] and canopy's [demo] are deliberately not requested.\n"
            "# canopy 0.11.0 and data 0.18.1 are the first to admit juniper-service-core 0.8, which cascor\n"
            "# 0.15.0 and later require; so is recurrence 0.9.2 below. An older one kept by a plain\n"
            "# `pip install -U` would conflict with cascor 0.15.\nservers = [\n",
        ),
        (f'"{_CANOPY}>=0.9.0"', f'"{_CANOPY}>=0.11.0"'),
        ('"juniper-data[api]>=0.17.1"', '"juniper-data[api]>=0.18.1"'),
        (f'"{_REC_OLD}"', f'"{_REC_NEW}"'),
    ],
    "tests/test_pyproject_extras.py": [
        (f'        "{_CANOPY}>=0.9.0",\n', f'        "{_CANOPY}>=0.11.0",\n'),
        ('        "juniper-data[api]>=0.17.1",\n', '        "juniper-data[api]>=0.18.1",\n'),
        (f'        "{_REC_OLD}",\n', f'        "{_REC_NEW}",\n'),
    ],
    "AGENTS.md": _EXTRAS_TABLE,
    "docs/QUICK_START.md": _EXTRAS_TABLE,
    "README.md": [
        *_EXTRAS_TABLE,
        (f"| `{_CANOPY}` | `>=0.9.0`         |", f"| `{_CANOPY}` | `>=0.11.0`        |"),
        ("| `juniper-data[api]`                           | `>=0.17.1`        |", "| `juniper-data[api]`                           | `>=0.18.1`        |"),
        ("| `juniper-recurrence`                          | `>=0.9.0,<0.10.0` |", "| `juniper-recurrence`                          | `>=0.9.2,<0.10.0` |"),
    ],
    "docs/REFERENCE.md": [
        (f"| `servers`   | `{_CANOPY}`                                            | `>=0.9.0`         |", f"| `servers`   | `{_CANOPY}`                                            | `>=0.11.0`        |"),
        ("|             | `juniper-data[api]`                                                                      | `>=0.17.1`        |", "|             | `juniper-data[api]`                                                                      | `>=0.18.1`        |"),
        ("|             | `juniper-recurrence`                                                                     | `>=0.9.0,<0.10.0` |", "|             | `juniper-recurrence`                                                                     | `>=0.9.2,<0.10.0` |"),
        ("| 0.12.x     | >=0.17.1     | >=0.12.0       | >=0.9.0        |", "| 0.12.x     | >=0.18.1     | >=0.12.0       | >=0.11.0       |"),
        (
            "The `0.11.x` row is 0.11.7's.",
            "The `0.12.x` row is 0.12.0's, which raised `juniper-canopy` from `>=0.9.0` to `>=0.11.0` and `juniper-data` from `>=0.17.1` to `>=0.18.1`, "
            "the first release of each that admits juniper-service-core 0.8, which juniper-cascor 0.15.0 and later require. The `0.11.x` row is 0.11.7's.",
        ),
        ("and 0.11.5 raised it to `>=0.7.2,<0.8.0`.", "and 0.11.5 raised it to `>=0.7.2,<0.8.0`. 0.12.0 widened it to `>=0.7.2,<0.9.0`."),
        (
            f"0.12.0 sets them to `juniper-recurrence-model>=0.8.0,<0.9.0`, `{_REC_OLD}` and `juniper-recurrence-client>=0.3.0,<0.5.0` (see the extras table above).",
            f"0.12.0 sets them to `juniper-recurrence-model>=0.8.0,<0.9.0`, `{_REC_NEW}` and `juniper-recurrence-client>=0.3.0,<0.5.0` (see the extras table above). "
            "0.12.0 raised `juniper-recurrence` from 0.11.7's `>=0.9.0,<0.10.0`; 0.9.2 is the first release that admits juniper-service-core 0.8.",
        ),
        (
            f"through 0.11.5, and floors `{_REC_OLD}` from 0.11.6, so",
            f"through 0.11.5, floored `{_REC_OLD}` in 0.11.6 and 0.11.7, and floors `{_REC_NEW}` from 0.12.0, so",
        ),
    ],
    "CHANGELOG.md": [
        (
            "### Changed\n\n- **`python3 util/run_tests.py` runs the observability lane in its own venv,\n",
            "### Changed\n\n"
            "- **`[servers]` and `[all]` install juniper-cascor 0.15 with juniper-service-core 0.8, and `[recurrence]` admits it.**\n"
            f"  `[servers]` floors `{_CANOPY}>=0.11.0` (was `>=0.9.0`) and\n"
            f"  `juniper-data[api]>=0.18.1` (was `>=0.17.1`), and `[recurrence]` floors `{_REC_NEW}` (was\n"
            "  `>=0.9.0`). juniper-cascor 0.15.0 and later require `juniper-service-core>=0.8.0,<0.9.0`, and these three are the\n"
            "  first releases of their packages that admit it. A fresh `juniper-ml[all]` 0.11.7 resolves juniper-cascor 0.14.0 and\n"
            "  service-core 0.7.2 without an error, because its `[tools]` caps service-core `<0.8.0`; a fresh `[servers]` 0.11.7\n"
            "  has reached 0.15.1 since the three were published on 2026-12-24. With this release's pins, a new `[servers]` or\n"
            "  `[all]` install resolves juniper-cascor 0.15.1 and service-core 0.8.1 on Python 3.12, 3.13 and 3.14 (2026-12-24).\n"
            "  In an existing environment, `pip install -U` moves the three floored packages and keeps an\n"
            "  installed juniper-cascor 0.14.0 and service-core 0.7.2, which the pins still allow; add\n"
            "  `--upgrade-strategy eager` to move them too (juniper-canopy#875, juniper-data#577, juniper-recurrence#279).\n"
            "- **`python3 util/run_tests.py` runs the observability lane in its own venv,\n",
        ),
        (
            "`pip install -U juniper-ml[tools]` moves no environment off 0.7.2 by itself, and `[all]` still resolves 0.7.x\n"
            "  while juniper-cascor and juniper-recurrence cap service-core `<0.8.0`. `README.md`, `docs/QUICK_START.md`,\n",
            "`pip install -U juniper-ml[tools]` moves no environment off 0.7.2 by itself. When the pin widened, `[all]` still\n"
            "  resolved 0.7.x, because juniper-cascor and juniper-recurrence capped service-core `<0.8.0`; a new install of this\n"
            "  release resolves 0.8.1 (the entry above). `README.md`, `docs/QUICK_START.md`,\n",
        ),
        ("(`_receive` in `worker_stream.py`). Unreleased; the\n", "(`_receive` in `worker_stream.py`). Released in 0.8.1; the\n"),
    ],
}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("checkout", type=Path)
    root = ap.parse_args().checkout
    out: dict[Path, str] = {}
    for rel, edits in _EDITS.items():
        text = (root / rel).read_text(encoding="utf-8")
        for old, new in edits:
            if text.count(old) != 1:
                print(f"REFUSED: {rel}: old text occurs {text.count(old)}x, expected 1: {old[:90]!r}", file=sys.stderr)
                return 2
            text = text.replace(old, new)
        out[root / rel] = text
    for path, text in out.items():
        path.write_text(text, encoding="utf-8")
        print(path.relative_to(root))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
