#!/usr/bin/env python3
"""Make juniper-deploy's edits for its juniper-data 0.17.1 -> 0.18.0 pin, into copies, for a signed PR.

Project: juniper-ml
Sub-Project: ad-hoc tooling (LMU follow-ups R1-R5: the juniper-data 0.18.0 release's deploy pin)
Author: Paul Calnon
Created: 2026-12-11
Status: ad-hoc -- one-off (the file edits of the juniper-deploy data pin PR)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-10_deploy_pin_recurrence_0_9_0.py (juniper-deploy#290, the same arc's recurrence pin);
         juniper-deploy#258 (the 0.17.1 pin, whose sites this moves); util/open_signed_pr.py (which lands the copies as
         one GitHub-signed commit);
         prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-05_lmu-followups-model-0-8-0-data-0-18-0-at-pypi-gates-r3b-app-0-9-0-next.md
         ("juniper-deploy's data image pin can move to 0.18.0 after PyPI (the Overtoad's call)")

Why
---
juniper-data 0.18.0 is on GHCR since 2026-12-05 and on PyPI since 2026-12-07, while juniper-deploy pins
``juniper-data:0.17.1``, so ``scripts/verify_published_images.py --fail-on-stale`` exits 1 (after juniper-deploy#290 it
names nothing else). The Overtoad ruled on 2026-12-11 to move the pin ("Move it now"). A juniper-ml session cannot commit
in a juniper-deploy checkout, so this edits copies of the files taken from juniper-deploy's ``main``, and
``util/open_signed_pr.py`` uploads them. Each edit replaces exact text with an exact count, so a ``main`` that moved under
the copies refuses instead of producing a partial pin:

- ``docker-compose.yml``: the ``image:`` lines of the ``juniper-data`` and ``demo-seed`` services (one ref, kept equal);
- ``k8s/helm/juniper/values.yaml``: the ``data`` block's ``tag`` (DEPLOY-15's lockstep pin);
- ``CHANGELOG.md``: the entry text (a file this script does not write) goes first under ``[Unreleased]`` / ``### Changed``.

No prose names the pinned data version (checked with ``git grep`` on ``main`` ``5a7e7a84``), and ``Chart.yaml`` is not
bumped, as in juniper-deploy#258 and #278.

Usage
-----
    python3 util/ad-hoc/2026-12-11_deploy_pin_data_0_18_0.py --src DIR --out DIR --entry FILE

``--src`` holds juniper-deploy's files at the commit the PR is based on; ``--out`` receives the edited copies, at
their repository paths (it may equal ``--src``). Exit 0 when every edit applied exactly; 2 (writing nothing) when any
count is off.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

EDITS: dict[str, tuple[tuple[str, str, int], ...]] = {
    "docker-compose.yml": (("    image: ghcr.io/pcalnon/juniper-data:0.17.1\n", "    image: ghcr.io/pcalnon/juniper-data:0.18.0\n", 2),),
    "k8s/helm/juniper/values.yaml": (('    # this in lockstep with the juniper-data app version when releasing.\n    tag: "0.17.1"\n', '    # this in lockstep with the juniper-data app version when releasing.\n    tag: "0.18.0"\n', 1),),
}
CHANGED_ANCHOR = "\n### Changed\n\n"


def apply(text: str, edits: tuple, name: str, errors: list[str]) -> str:
    for old, new, count in edits:
        seen = text.count(old)
        if seen != count:
            errors.append(f"{name}: {old.strip()!r} found {seen} times, expected {count}")
            continue
        text = text.replace(old, new)
    return text


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--src", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--entry", required=True, type=Path, help="the CHANGELOG entry: markdown list item(s), ending in a newline")
    args = ap.parse_args()
    errors: list[str] = []
    out: dict[str, str] = {}
    for rel, edits in EDITS.items():
        out[rel] = apply((args.src / rel).read_text(encoding="utf-8"), edits, rel, errors)
    changelog = (args.src / "CHANGELOG.md").read_text(encoding="utf-8")
    unreleased = changelog.find("\n## [Unreleased]\n")
    next_release = changelog.find("\n## [", unreleased + 1)
    at = changelog.find(CHANGED_ANCHOR, unreleased, next_release)
    entry = args.entry.read_text(encoding="utf-8")
    if unreleased < 0 or at < 0:
        errors.append("CHANGELOG.md: no '### Changed' under '## [Unreleased]'")
    elif not entry.startswith("- ") or not entry.endswith("\n"):
        errors.append("the entry must start with '- ' and end with a newline")
    else:
        cut = at + len(CHANGED_ANCHOR)
        out["CHANGELOG.md"] = changelog[:cut] + entry + changelog[cut:]
    if errors:
        print("\n".join(f"refusing: {e}" for e in errors))
        return 2
    for rel, text in out.items():
        dest = args.out / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(text, encoding="utf-8")
        print(f"wrote {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
