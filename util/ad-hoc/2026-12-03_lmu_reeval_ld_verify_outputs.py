#!/usr/bin/env python3
"""
Line LD: verify that every committed output under reports/2026-12-03_lmu-skill-reevaluation/ld/ is the file the
dataset-audit note records (read-only; it writes nothing). Written for the LD result review (decision E5), after a
review lane's seeded run overwrote 12 of those files at 2026-12-03T18:16:23Z and they were restored byte for byte.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line LD: plan Part 5A, result review)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-EQUITIES-DATASET-AUDIT.md (Part 9, Validation record);
         util/ad-hoc/2026-12-03_lmu_reeval_ld_common.py (the pre-registration constant)

A sidecar (``<file>.sha256``) is regenerated with its file, so it cannot detect a replacement. The checks here use
hashes recorded somewhere else: the note's Part 9 prefixes, ``checks_outputs.json``'s digests, ``metas_manifest.json``'s
per-meta digests, and the full digests each later output's provenance records of the files it read. Every file under
ld/ must be covered by at least one of them. The report (JSON) goes to stdout; the exit status is 0 only when every
check passes and no file is uncovered.

Usage (PYTHONDONTWRITEBYTECODE=1):
    /opt/miniforge3/envs/JuniperCascor1/bin/python -B util/ad-hoc/2026-12-03_lmu_reeval_ld_verify_outputs.py
"""

from __future__ import annotations

import importlib.util
import json
import re
import sys
import time
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve()
_spec = importlib.util.spec_from_file_location("lmu_reeval_ld_common", HERE.parent / "2026-12-03_lmu_reeval_ld_common.py")
assert _spec is not None and _spec.loader is not None
common = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = common
_spec.loader.exec_module(common)

NOTE = common.REPO / "notes" / "JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-EQUITIES-DATASET-AUDIT.md"
LD = common.OUT_DIR
PART9 = "## 9. Evidence"
# Full digests one output's provenance records of a file it read: (reader, provenance key, file read).
CROSS = (
    ("rulings_and_corrections.json", "defects_json_sha256", "defects.json"),
    ("rulings_and_corrections.json", "ld1_json_sha256", "ld1.json"),
    ("recompute.json", "rulings_and_corrections_sha256", "rulings_and_corrections.json"),
    ("recompute_posthoc_f1raw.json", "recompute_json_sha256", "recompute.json"),
    ("checks_summary.json", "metas_manifest_sha256", "metas_manifest.json"),
)


def part9_prefixes() -> dict[str, str]:
    """file name -> sha256 prefix, from the first table of the note's Part 9 (``ld1.json`` to ``ld7.json`` expanded)."""
    text = NOTE.read_text(encoding="utf-8")
    start = text.index(PART9)
    out: dict[str, str] = {}
    for line in text[start:].splitlines()[1:]:
        if line.startswith("## "):
            break
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2 or not cells[0].startswith("`"):
            continue
        names = re.findall(r"`([A-Za-z0-9_.]+\.(?:json|md))`", cells[0])
        prefixes = re.findall(r"`([0-9a-f]{8})`", cells[1])
        span = re.fullmatch(r"`ld(\d)\.json` to `ld(\d)\.json`", cells[0])
        if span:
            names = [f"ld{i}.json" for i in range(int(span.group(1)), int(span.group(2)) + 1)]
        if names and len(names) == len(prefixes):
            out.update(zip(names, prefixes))
        elif names and prefixes:
            out[names[0]] = prefixes[0]
    return out


def main() -> int:
    prereg = common.check_prereg()
    files = sorted(p for p in LD.rglob("*") if p.is_file())
    digest = {p.relative_to(LD).as_posix(): common.sha256_file(p) for p in files}
    covered: set[str] = set()
    checks: list[dict[str, Any]] = []

    def check(kind: str, name: str, want: str, *, prefix: bool = False) -> None:
        got = digest.get(name)
        ok = got is not None and (got.startswith(want) if prefix else got == want)
        checks.append({"kind": kind, "file": name, "want": want, "got": got, "ok": ok})
        if ok:
            covered.add(name)

    for name, pre in sorted(part9_prefixes().items()):
        check("note_part9_prefix", name, pre, prefix=True)
    outputs = json.loads((LD / "checks_outputs.json").read_text(encoding="utf-8"))["outputs_sha256"]
    for name, want in sorted(outputs.items()):
        check("checks_outputs_digest", name, want)
    manifest = json.loads((LD / "metas_manifest.json").read_text(encoding="utf-8"))
    for meta in manifest["metas"]:
        check("metas_manifest_digest", Path(meta["copy"]).relative_to(Path(common.tilde(LD))).as_posix(), meta["sha256_copy"])
    for reader, key, name in CROSS:
        check(f"provenance:{reader}:{key}", name, json.loads((LD / reader).read_text(encoding="utf-8"))["provenance"][key])
    calendar = json.loads((LD / "ld5.json").read_text(encoding="utf-8"))["provenance"]["calendar"]
    check("provenance:ld5.json:calendar", Path(calendar["path"]).name, calendar["sha256"])
    sidecars = []
    for p in files:
        if p.name.endswith(".sha256"):
            want, name = p.read_text(encoding="utf-8").split()
            rel = (p.parent / name).relative_to(LD).as_posix()
            ok = digest.get(rel) == want
            sidecars.append({"sidecar": p.relative_to(LD).as_posix(), "ok": ok})
            if ok:
                covered.add(p.relative_to(LD).as_posix())
    uncovered = sorted(set(digest) - covered)
    failed = [c for c in checks if not c["ok"]] + [s for s in sidecars if not s["ok"]]
    report = {
        "what": "LD's committed outputs against the hashes recorded outside each file (decision E5 of the LD result review)",
        "script": common.tilde(HERE), "script_sha256": common.sha256_file(HERE), "prereg": prereg,
        "note": common.tilde(NOTE), "note_sha256": common.sha256_file(NOTE), "checked_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "n_files": len(digest), "n_checks": len(checks), "n_sidecars": len(sidecars), "n_failed": len(failed), "uncovered": uncovered,
        "all_pass": not failed and not uncovered, "failed": failed, "checks": checks, "sidecars": sidecars,
    }
    print(json.dumps(report, indent=1))
    return 0 if report["all_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
