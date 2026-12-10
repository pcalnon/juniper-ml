#!/usr/bin/env python3
"""
Shared boilerplate for line LD (the dataset audit) of the LMU skill-study reevaluation arc: the pre-registration
constant, the pinned-environment activation, registry and archive access, and the output writer. It holds NO check
logic: the two independent check paths (``..._ld_checks.py`` and ``..._ld_rebuild.py``) each implement their own.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line LD: plan Part 5A; pre-registration Part 4)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md (Part 5A);
         reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md (v1.2, Part 4, PR-8.1; written against v1.0, and neither v1.1 nor v1.2 changes these rules);
         util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py (activate, archive_paths)

Usage: load by path (the file name has hyphens) from the other LD scripts:

    common = load_common()        # see the copy of this helper in each LD script
    record = common.activate_pinned()                  # refuses unless the pre-registration's sha256 matches
    paths = common.archive()                           # the verified archive extraction (members re-hashed)
    out = common.output_dir(args.publish)              # where this run writes (see below)
    common.write_json(out / "x.json", payload, record)  # adds the provenance block and a .sha256 sidecar

Output guard (LD result review, LDR-I-1; added after every committed output was written, and changing no
computation): a run writes into the committed evidence directory ``OUT_DIR`` only when ``output_dir(publish=True)``
selected it, which each script does only for an explicit ``--publish``. Without it a run writes into a new
directory under ``tmp/reeval/ld/runs/``, and ``write_json`` (and ``guard_write``) refuse any path inside ``OUT_DIR``.
Inputs are still read from ``OUT_DIR``.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import sys
import time
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
PREREG_REL = "reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md"
PREREG_SHA256 = "0058f7707d827d9c2897017e100d0f00a71f18707eb19877bc15fc1926800fb7"
PREREG_VERSION = "v1.2"
OUT_DIR = REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "ld"
SCRATCH = REPO / "tmp" / "reeval" / "ld"
RUNS_DIR = SCRATCH / "runs"  # default destination of a run without --publish
PINNED_ENV = REPO / "util" / "ad-hoc" / "2026-12-03_lmu_reeval_pinned_env.py"
JD_WHEEL_REL = "lib/python3.14t/site-packages/juniper_data"
JD_ENV = Path("/opt/miniforge3/envs/JuniperData")
GENERATOR_SHA256_PREFIX = "945913fd"  # juniper-data 0.17.1's equities/generator.py (the plan's Part 5A)

FEATURES = ("open", "high", "low", "close", "volume", "week52_high", "week52_low", "total_shares", "market_cap", "cost_basis", "dividend", "split_ratio", "days_since_week52_high", "days_since_week52_low", "days_since_report")
COL = {name: i for i, name in enumerate(FEATURES)}
SPLITS = ("train", "val", "test")

_PINNED: Any = None
_DEST: dict[str, Path] = {}
PUBLISH_HELP = "write into the committed evidence directory reports/2026-12-03_lmu-skill-reevaluation/ld/ (default: a new directory under tmp/reeval/ld/runs/)"


def output_dir(publish: bool) -> Path:
    """Select and create this run's output directory: ``OUT_DIR`` only when ``publish``, else a new one under ``RUNS_DIR``."""
    dest = OUT_DIR if publish else RUNS_DIR / f"{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}_{os.getpid()}"
    dest.mkdir(parents=True, exist_ok=True)
    _DEST["out"] = dest
    print(f"output directory: {tilde(dest)}{' (--publish)' if publish else ''}", flush=True)
    return dest


def guard_write(path: Path | str) -> Path:
    """Refuse a write inside the committed evidence directory unless ``output_dir(publish=True)`` selected it."""
    target = Path(path).resolve()
    committed = OUT_DIR.resolve()
    if (target == committed or committed in target.parents) and _DEST.get("out") != OUT_DIR:
        raise SystemExit(f"refusing to write {tilde(target)}: the committed evidence directory is written only with --publish (LD result review, LDR-I-1)")
    return target


def sha256_file(path: Path | str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def tilde(path: Path | str) -> str:
    """A path for an output record: relative to the checkout when inside it, else with the home directory as ``~``."""
    p = os.path.abspath(str(path))
    root = str(REPO)
    if p == root or p.startswith(root + os.sep):
        return os.path.relpath(p, root)
    home = os.path.expanduser("~")
    return "~" + p[len(home):] if p == home or p.startswith(home + os.sep) else p


def check_prereg() -> dict[str, str]:
    path = REPO / PREREG_REL
    digest = sha256_file(path)
    if digest != PREREG_SHA256:
        raise SystemExit(f"refusing to run: {PREREG_REL} sha256 {digest} != the constant {PREREG_SHA256} (pre-registration PR-8.1)")
    return {"path": PREREG_REL, "sha256": digest, "version": PREREG_VERSION}


def pinned_module() -> Any:
    global _PINNED
    if _PINNED is None:
        spec = importlib.util.spec_from_file_location("lmu_reeval_pinned_env", PINNED_ENV)
        if spec is None or spec.loader is None:
            raise SystemExit(f"cannot load {PINNED_ENV}")
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        _PINNED = module
    return _PINNED


def activate_pinned() -> dict[str, Any]:
    """activate() with the pre-registration check (it refuses on a mismatch), before numpy is imported anywhere."""
    check_prereg()
    record = pinned_module().activate(prereg_path=PREREG_REL, prereg_sha256=PREREG_SHA256, blas_threads="1")
    return record


def archive() -> dict[str, Any]:
    return pinned_module().archive_paths(verify=True)


def load_registries(paths: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """name -> rehomed registry entry (36 + 8), each tagged with its registry."""
    out: dict[str, dict[str, Any]] = {}
    for key, reg in (("datasets", paths["datasets_registry"]), ("confirmation", paths["confirmation_registry"])):
        with open(reg, encoding="utf-8") as fh:
            entries = json.load(fh)
        for name, entry in entries.items():
            out[name] = {**entry, "registry": key}
    return out


def generator_files() -> dict[str, str]:
    """sha256 of the 0.17.1 wheel's equities and sequence generator files this audit reads (never imported)."""
    base = JD_ENV / JD_WHEEL_REL
    files = {rel: base / rel for rel in ("generators/equities/generator.py", "generators/equities/defaults.py", "generators/equities_seq/generator.py", "generators/_sequence.py", "generators/equities/sp500_constituents.csv")}
    out = {rel: sha256_file(p) for rel, p in files.items()}
    if not out["generators/equities/generator.py"].startswith(GENERATOR_SHA256_PREFIX):
        raise SystemExit("the JuniperData wheel's equities generator is not 0.17.1's (sha256 prefix 945913fd)")
    return out


def ticker_ciks() -> dict[str, int]:
    """ticker -> CIK from the 0.17.1 wheel's bundled constituents file (lines holding '@' are skipped unread)."""
    path = JD_ENV / JD_WHEEL_REL / "generators" / "equities" / "sp500_constituents.csv"
    out: dict[str, int] = {}
    with open(path, encoding="utf-8") as fh:
        header = fh.readline().strip().split(",")
        idx_t, idx_c = header.index("ticker"), header.index("cik")
        for line in fh:
            if "@" in line:
                continue
            parts = line.rstrip("\n").split(",")
            if len(parts) == len(header) and parts[idx_c].strip().isdigit():
                out[parts[idx_t]] = int(parts[idx_c])
    return out


def provenance(record: dict[str, Any] | None, script: str, extra: dict[str, Any] | None = None) -> dict[str, Any]:
    return {
        "script": tilde(script),
        "script_sha256": sha256_file(script),
        "prereg": check_prereg(),
        "activate": record,
        "written_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        **(extra or {}),
    }


def write_json(path: Path, payload: dict[str, Any], prov: dict[str, Any]) -> str:
    """Write ``{"provenance": prov, **payload}`` and its sha256 sidecar; return the sha256."""
    guard_write(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps({"provenance": prov, **payload}, indent=1, sort_keys=False, default=_default) + "\n"
    path.write_text(text, encoding="utf-8")
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    (path.parent / (path.name + ".sha256")).write_text(f"{digest}  {path.name}\n", encoding="utf-8")
    return digest


def _default(obj: Any) -> Any:
    if hasattr(obj, "tolist"):
        return obj.tolist()
    if hasattr(obj, "item"):
        return obj.item()
    raise TypeError(f"not JSON serialisable: {type(obj).__name__}")
