#!/usr/bin/env python3
#####################################################################################################################################################################################################
# Project:       Juniper
# Sub-Project:   juniper-ml
# Application:   experiments
# File Name:     run_suite.py
# Author:        Paul Calnon
# Version:       0.1.0
# License:       MIT License
#
# Description:
#   Sequential multi-run experiment suite driver (CLI experimentation plan §13.1/§13.2, Wave 7.1).
#   Expands a suite YAML (base configs × a dotted-path override matrix + include/exclude) into an
#   ordered cell list, materialises each cell as a standalone driver-validated experiment YAML,
#   executes cells sequentially (per-cell experiment_stack --up → run_experiment → --down), records
#   each outcome in the append-only SUITE_DIR/registry.jsonl + the global RUN_ROOT/index.jsonl, and
#   aggregates into aggregate.csv + REPORT.md + suite_manifest.json. Wave 7.5 adds bounded
#   parallelism (execution.mode: parallel + max_parallel; H-11 thread-budget split recorded per
#   cell; cascor parallel>1 still refused from one checkout — Q-6's override landed (cascor#523) but
#   run_suite cannot verify the installed cascor honours it (H-7) — recurrence is free).
#####################################################################################################################################################################################################
"""Run an experiment suite (sequential, or bounded-parallel for recurrence).

Usage:
    python util/experiments/run_suite.py --suite SUITE.yaml [--dry-run] [--resume SUITE_ID]
                                         [--only CELL_ID ...]
    python util/experiments/run_suite.py --reaggregate SUITE_DIR [--compare-baseline TAG]

``--reaggregate SUITE_DIR`` (APD-ML-002, 2026-10-26) re-renders an existing suite's ``aggregate.csv``
and ``REPORT.md`` from what is already on disk -- its ``suite_manifest.json``, its ``registry.jsonl`` and
each cell's run dir -- and LAUNCHES NOTHING: no ``--up``, no driver, no materialised cell, and no write
to ``registry.jsonl``, ``index.jsonl`` or ``suite_manifest.json``. It backfills the headline columns of
suites aggregated before those columns existed (every cascor suite until 2026-10-26). ``--resume`` is no
substitute: it re-runs every cell that is not already complete. SUITE_DIR may also be a suite id under
``$JUNIPER_EXP_RUN_ROOT/suites``. Its exit code is the completeness code below, computed by the same
``aggregate``.

Exit codes: 0 = every cell in the FULL EXPANSION has succeeded or is ``flagged`` (in this
invocation or an earlier one resumed with --resume); 1 = suite completed with failed, degraded
or not-run cells (or aggregation found none succeeded); 2 = misuse / suite-validation error.
A ``degraded`` cell trained but lost a phase its config enabled (W0.3); it is never a success.
A ``flagged`` cell succeeded and missed a ``mode: report`` acceptance band (W5.4 / R6); it is
complete, and the exit code ignores it. A ``mode: gate`` band miss makes the cell ``failed``.
So a partial --only run exits 1 even when every selected cell succeeded -- by design:
under --resume, 0 means "the suite is now complete". Read the cell's outcome instead
(docs/REFERENCE.md § "Resume, --only, and exit codes"; this line said "every executed
cell" until 2026-09-23, which is not what aggregate() does).

Test seams: ``JUNIPER_SUITE_LAUNCHER`` / ``JUNIPER_SUITE_DRIVER`` override the
launcher script and driver script paths; ``JUNIPER_SUITE_PYTHON`` overrides the
interpreter used for the driver (defaults to this interpreter).

``JUNIPER_SUITE_GRAFANA_BRIDGE=1`` adds ``--grafana-bridge`` to every ``--up``, so the
run's metrics are scraped into Prometheus (socat relay + file_sd target). Off by default:
without it a run is UNSCRAPED and ``metrics_scraped.scrape_confirmed`` is ``false``.
It is an env toggle rather than a suite key on purpose — see ``execute_cell``.

``--shared-equities-cache DIR`` (W5.6, plan H-9) goes to every cell's ``--up``, so the per-cell
juniper-data instances share one equities cache that outlives the suite instead of each paying
the cold Yahoo / SEC fetch (F-D6). ``JUNIPER_EXP_SHARED_EQUITIES_CACHE=DIR`` in the environment is
honoured the same way and passed explicitly, so the registry row and ``suite_manifest.json``
record it either way. Absolute path, or exit 2 before any launch. Like the bridge it is not a
suite key: it changes where fetches land, not the experiment, so cell ids and ``config_sha256``
are unchanged.

``execution.dataset_create_timeout_seconds`` (W1.5) forwards ``--dataset-create-timeout-seconds``
to the driver. A recurrence cell's dataset budget -- that key, else the cell's own
``outputs.dataset_create_timeout_seconds`` -- also reaches ``--up`` as
``JUNIPER_RECURRENCE_JUNIPER_DATA_TIMEOUT_SECONDS``, so the service's own juniper-data timeout is
the driver's budget rather than a different number. See ``recurrence_data_timeout_env``.

``execution.per_run_timeout_seconds`` (default 3600) is the subprocess ceiling on each cell's driver.
A suite is refused (exit 2) before the first ``--up`` when it does not exceed every cell's worst-case
driver budget: the health waits, dataset creation, each wall-bounded phase and save_model, summed by
the driver's own ``worst_case_budget`` (juniper-ml#2210). A lower ceiling can kill the driver before
it writes its manifest. See ``check_per_run_timeout``.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import math
import os
import re
import shlex
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

import yaml

# `util/` on the path so `from experiments import ...` resolves whether this file is run as a
# script (sys.path[0] = util/experiments) or imported as a module. Without it the sibling imports
# in _gate_metrics / _run_comparison raise ImportError and their features degrade to blank
# columns -- silently, which is how a feature ships doing nothing.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_LAUNCHER = REPO_ROOT / "util" / "experiment_stack.bash"
DEFAULT_DRIVER = Path(__file__).resolve().parent / "run_experiment.py"
DEFAULT_RUN_ROOT = Path(os.environ.get("JUNIPER_EXP_RUN_ROOT", str(Path.home() / ".local" / "state" / "juniper-experiments")))

RUN_ID_BANNER = re.compile(r"Experiment run (\S+) is up")
# The launcher prints this before it allocates anything, so a FAILED --up still names its run (and
# the partial run dir, when it got as far as making one).
RUN_ID_START_BANNER = re.compile(r"Bringing UP experiment run (\S+) ===")
# What a run id may be before it becomes part of a path: the launcher's <UTC stamp>-<hex>, a test stub's.
_SAFE_RUN_ID = re.compile(r"[0-9A-Za-z][0-9A-Za-z._-]*")

SUITE_KEYS = frozenset({"schema_version", "suite", "execution", "matrix", "include", "exclude", "outputs", "acceptance"})
# W5.4 (F-D3 / F-SCI4): acceptance bands. A band names one headline metric (a column `_headline_metrics`
# reads through `RECURRENCE_HEADLINE_PATHS` / `CASCOR_HEADLINE_PATHS` / `CASCOR_TEST_COLUMNS`, or a
# `PENDING_ACCEPTANCE_METRICS` name -- `ACCEPTANCE_METRICS`, below the tables), a `min` and / or `max` bound, and a `mode`. Bands
# live on the SUITE (every cell) or on an `include` row (that row only -- the R5 band is row-scoped to
# the E-H equities row because the irregular-sine control's cv_r2 0.975 would fail +0.5). Outcome
# semantics are R6's: a `gate` miss makes a succeeded cell `failed` (non-zero exit); a `report` miss
# makes it `flagged` (exit unchanged). A metric the band names that the cell did not produce follows the
# mode -- `failed (cv_r2 absent)` under gate, `flagged (cv_r2 absent)` under report -- and is distinct
# from `degraded`, which says an enabled PHASE did not run. A NaN or infinite value is inside no band:
# it is a `fail` of ANY band, `min` or `max` (APD-ML-002 ruling 4, 2026-10-26).
ACCEPTANCE_BAND_KEYS = frozenset({"metric", "min", "max", "mode"})
ACCEPTANCE_MODES = ("gate", "report")
SUITE_SUITE_KEYS = frozenset({"name", "description", "app", "base_config", "seed_policy"})
EXECUTION_KEYS = frozenset({"mode", "max_parallel", "continue_on_failure", "per_run_timeout_seconds", "stall_seconds", "max_wall_seconds", "dataset_create_timeout_seconds"})
#: W1.5 (F-D5 / F-S9): the recurrence service's own juniper-data client timeout, the setting
#: juniper-recurrence#192 added (default 120 s; the published 0.5.0 has no such setting and ignores it).
RECURRENCE_DATA_TIMEOUT_ENV = "JUNIPER_RECURRENCE_JUNIPER_DATA_TIMEOUT_SECONDS"
# `degraded` (W0.3, F-D1): the driver's outcome for a recurrence run whose train succeeded but
# whose ENABLED predict / crossval / save_model phase failed. Terminal -- the run is over -- but
# NOT a success: the summary counts it on its own, `--resume` re-runs it, and it keeps the suite's
# exit code non-zero (R6, the plan's recommended ruling, applied pending the Overtoad's).
TERMINAL_OUTCOMES = frozenset({"succeeded", "flagged", "degraded", "failed", "stalled", "timed_out"})
# The outcomes a cell is DONE with: `--resume` skips them and the exit code accepts them. `flagged`
# (W5.4) is a succeeded cell that missed a `mode: report` band -- information for a person, not a
# build outcome (R6), so it sits here and never in `failed`.
COMPLETE_OUTCOMES = frozenset({"succeeded", "flagged"})

# W0.4 (F-D2): each recurrence headline column and the path to it inside `stats["recurrence"]`, as
# `stats_summary.build_stats` writes that block. The first reader looked for `train_r2` / `cv_r2` /
# `r2` at the TOP of the block -- a shape no writer ever produced -- so every recurrence cell got
# `metrics: {}` and aggregate.csv / REPORT.md carried no r2 at all. `n_windows` is the TRAIN
# descriptor's window count, the same number REPORT.md's "reported instead" line prints.
RECURRENCE_HEADLINE_PATHS = (
    ("train_r2", ("final_metrics", "r2")),
    ("cv_r2", ("crossval", "eval_aggregate", "r2")),
    ("cv_r2_std", ("crossval", "eval_std", "r2")),
    ("n_windows", ("dataset_descriptor", "n_windows")),
)

# APD-ML-002 (Overtoad ruling 1, 2026-10-26, "A now, test later"): each cascor headline column and the path to
# it inside `stats["cascor"]`, as `stats_summary.build_stats` writes that block -- `final` is the
# `/v1/metrics` read the driver takes when training ends. The first reader asked for `final_accuracy` /
# `test_accuracy` / `val_accuracy` at the TOP of the block, where no writer ever put them, so every cascor
# cell got `metrics: {}` (0 of 439 cascor registry rows on the run corpus, 2026-10-26).
#
# `val_accuracy` keeps its name and is SELECTED-ON, not held out: the VAL split drove early stopping (and,
# before decision 11, the service's "val" was the `X_test` partition doing the same job). The held-out
# columns are `CASCOR_TEST_COLUMNS`, below.
CASCOR_HEADLINE_PATHS = (
    ("train_accuracy", ("final", "train_accuracy")),
    ("val_accuracy", ("final", "val_accuracy")),
)

# juniper-ml#2064 (APD-ML-002 ruling 1's "test later", 2026-10-27): the held-out columns, each with the key it
# reads in the labelled final-evaluation block `stats["cascor"]["eval_scalars"]` (`stats_summary.cascor_eval_blocks`:
# cascor's `eval_metrics.final`). They are read ONLY when that block's `split` is `CASCOR_HELD_OUT_SPLIT`. With no
# test split loaded cascor scores the validation split instead, which early stopping read, and a `validation`
# block must never fill a `test_*` column. `test_accuracy` exists from juniper-cascor#731; an older service
# reports no accuracy, so the column is absent there. The in-loop values (`eval_scalars_in_loop`) are never
# mapped: live mid-training values, and 19 corpus runs computed them on the TRAINING split.
CASCOR_HELD_OUT_SPLIT = "test"
CASCOR_TEST_COLUMNS = (
    ("test_accuracy", "accuracy"),
    ("test_f1", "f1"),
    ("test_precision", "precision"),
    ("test_recall", "recall"),
    ("test_roc_auc", "roc_auc"),
)

#: APD-ML-002 ruling 2 (2026-10-26): band metrics ``parse_acceptance`` ACCEPTS although no run produces them
#: yet, each with the reason ``main`` prints before any launch. A band on one reads ``absent`` until its
#: producer lands -- so a ``gate`` band fails its cell, and a ``report`` band flags it. EMPTY since
#: juniper-ml#2064 gave ``test_accuracy``, its only entry, a path (``CASCOR_TEST_COLUMNS``); kept for the next
#: name a ruling accepts ahead of its producer.
PENDING_ACCEPTANCE_METRICS: "dict[str, str]" = {}

#: Band metrics that are REFUSED, each with the reason the refusal prints (APD-ML-002 ruling 2).
RETIRED_ACCEPTANCE_METRICS = {
    "final_accuracy": "removed 2026-10-26 (APD-ML-002): no writer has ever produced it, at any depth of stats.json",
}

#: Every name a band may use: a column a table above can produce, or a pending name.
ACCEPTANCE_METRICS = frozenset(column for column, _ in RECURRENCE_HEADLINE_PATHS + CASCOR_HEADLINE_PATHS + CASCOR_TEST_COLUMNS) | frozenset(PENDING_ACCEPTANCE_METRICS)


class SuiteError(Exception):
    """Suite-validation misuse — exits 2."""


def _sha8(payload: str) -> str:
    return hashlib.sha256(payload.encode()).hexdigest()[:8]


def _require_mapping(doc: dict, key: str) -> None:
    """`doc[key]`, if present and non-empty, must be a mapping.

    Absent / None / empty stays legal -- every caller writes `doc.get(key) or {}` and an empty
    block is a valid suite. What must not pass is a TRUTHY NON-MAPPING, which is exactly what
    the falsy guard lets through.
    """
    value = doc.get(key)
    if value and not isinstance(value, dict):
        raise SuiteError(f"{key}: must be a mapping, got {type(value).__name__}")


def _require_sequence(doc: dict, key: str) -> None:
    """`doc[key]`, if present and non-empty, must be a list -- not a mapping or a string.

    A string is the trap worth naming: `exclude: foo` iterates as CHARACTERS, so the
    per-entry check downstream reports "entries must be non-empty mappings" about letters.
    """
    value = doc.get(key)
    if value and not isinstance(value, list):
        raise SuiteError(f"{key}: must be a list, got {type(value).__name__}")


def load_suite(path: Path) -> dict:
    try:
        doc = yaml.safe_load(path.read_text())
    except (OSError, yaml.YAMLError) as exc:
        raise SuiteError(f"cannot read suite YAML {path}: {exc}") from exc
    if not isinstance(doc, dict):
        raise SuiteError("suite YAML must be a mapping")
    unknown = set(doc) - SUITE_KEYS
    if unknown:
        raise SuiteError(f"unknown top-level suite keys: {sorted(unknown)}")
    if doc.get("schema_version") != 1:
        raise SuiteError("schema_version must be 1")
    # `or {}` is a FALSY guard, not a TYPE guard: it fixes None and {} and passes a value that
    # is truthy and not a mapping straight through. This function type-checks `doc` itself two
    # lines above and then trusted `or {}` for every nested block, so a suite whose `suite:` is
    # a LIST reached `set(suite) - SUITE_SUITE_KEYS` and died with
    # `TypeError: unhashable type: 'dict'` -- an internal traceback from the one function whose
    # entire job is to turn malformed operator YAML into a clean SuiteError. Reproduced before
    # this fix on `schema_version: 1` + `suite:` as a two-item list.
    _require_mapping(doc, "suite")
    _require_mapping(doc, "execution")
    _require_mapping(doc, "matrix")
    _require_mapping(doc, "outputs")
    _require_sequence(doc, "include")
    _require_sequence(doc, "exclude")
    suite = doc.get("suite") or {}
    unknown = set(suite) - SUITE_SUITE_KEYS
    if unknown:
        raise SuiteError(f"unknown suite: keys: {sorted(unknown)}")
    if suite.get("app") not in ("cascor", "recurrence"):
        raise SuiteError("suite.app must be 'cascor' or 'recurrence'")
    if not suite.get("name"):
        raise SuiteError("suite.name is required")
    base = suite.get("base_config") or []
    if not isinstance(base, list) or not base:
        raise SuiteError("suite.base_config must be a non-empty list")
    seed_policy = suite.get("seed_policy", "fixed")
    if seed_policy not in ("fixed", "per_cell"):
        raise SuiteError("suite.seed_policy must be 'fixed' or 'per_cell'")
    execution = doc.get("execution") or {}
    unknown = set(execution) - EXECUTION_KEYS
    if unknown:
        raise SuiteError(f"unknown execution: keys: {sorted(unknown)}")
    mode = execution.get("mode", "sequential")
    if mode not in ("sequential", "parallel"):
        raise SuiteError("execution.mode must be 'sequential' or 'parallel'")
    max_parallel = int(execution.get("max_parallel", 1))
    if max_parallel < 1:
        raise SuiteError("execution.max_parallel must be >= 1")
    dataset_budget = execution.get("dataset_create_timeout_seconds")
    if dataset_budget is not None and not _is_positive_seconds(dataset_budget):
        raise SuiteError(f"execution.dataset_create_timeout_seconds must be a positive, finite number of seconds, got {dataset_budget!r}")
    # W5.4: a malformed band refuses the suite HERE, before any cell launches -- a band that cannot be
    # evaluated is a suite defect, and finding out after the E-H row's twenty-minute run is too late.
    _require_sequence(doc, "acceptance")
    parse_acceptance(doc.get("acceptance"), "acceptance")
    for position, item in enumerate(doc.get("include") or []):
        if isinstance(item, dict) and item.get("acceptance") is not None:
            parse_acceptance(item["acceptance"], f"include[{position}].acceptance")
    return doc


def parse_acceptance(spec, where: str) -> "list[dict]":
    """Validate one ``acceptance:`` list and return its bands normalised (``min`` / ``max`` ``None`` when absent).

    ``None`` (the key absent) is an empty list. Every other shape is checked strictly: a list of
    mappings whose keys are exactly from ``ACCEPTANCE_BAND_KEYS``, ``metric`` one of
    ``ACCEPTANCE_METRICS`` (a headline column ``_headline_metrics`` can produce, or a name in
    ``PENDING_ACCEPTANCE_METRICS``; a ``RETIRED_ACCEPTANCE_METRICS`` name is refused with its reason),
    ``mode`` one of ``ACCEPTANCE_MODES`` (required -- a band that does not say whether it gates is the
    ambiguity R6 exists to remove), at least one of ``min`` / ``max``, both numbers (never ``bool``),
    ``min <= max``. Any violation is a ``SuiteError``.
    """
    if spec is None:
        return []
    if not isinstance(spec, list):
        raise SuiteError(f"{where} must be a list of bands, got {type(spec).__name__}")
    bands: "list[dict]" = []
    for index, band in enumerate(spec):
        label = f"{where}[{index}]"
        if not isinstance(band, dict):
            raise SuiteError(f"{label} must be a mapping with metric / min / max / mode, got {type(band).__name__}")
        unknown = set(band) - ACCEPTANCE_BAND_KEYS
        if unknown:
            raise SuiteError(f"{label}: unknown keys {sorted(unknown)} (allowed: {sorted(ACCEPTANCE_BAND_KEYS)})")
        metric = band.get("metric")
        if metric not in ACCEPTANCE_METRICS:
            # A retired name says why it went: the W5.4 docs listed `final_accuracy` for a week.
            why = f" ({RETIRED_ACCEPTANCE_METRICS[metric]})" if metric in RETIRED_ACCEPTANCE_METRICS else ""
            raise SuiteError(f"{label}.metric must be one of {sorted(ACCEPTANCE_METRICS)}, got {metric!r}{why}")
        mode = band.get("mode")
        if mode not in ACCEPTANCE_MODES:
            raise SuiteError(f"{label}.mode must be one of {list(ACCEPTANCE_MODES)}, got {mode!r}")
        low, high = band.get("min"), band.get("max")
        if low is None and high is None:
            raise SuiteError(f"{label}: at least one of min / max is required")
        for name, value in (("min", low), ("max", high)):
            if value is not None and (not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value)):
                raise SuiteError(f"{label}.{name} must be a finite number, got {value!r}")
        if low is not None and high is not None and low > high:
            raise SuiteError(f"{label}: min {low!r} is above max {high!r}")
        bands.append({"metric": metric, "min": low, "max": high, "mode": mode})
    return bands


def pending_band_warnings(cells: "list[dict]") -> "list[str]":
    """One warning per ``PENDING_ACCEPTANCE_METRICS`` name a band names, saying why it reads ``absent``.

    APD-ML-002 ruling 2 (2026-10-26) lets a band name a metric while nothing produces it, so such a band
    is accepted at load and then reads ``absent`` on every cell -- a ``gate`` band fails the cell. ``main``
    prints these before anything launches (and under ``--dry-run``), once per metric however many cells
    carry the band, rather than letting the first sign be a failed suite. ``test_accuracy`` was the one
    such name until juniper-ml#2064 gave it a path; the set is empty now, so this returns nothing.
    """
    counts: "dict[str, int]" = {}
    for cell in cells:
        for metric in {band.get("metric") for band in cell.get("acceptance") or [] if isinstance(band, dict)}:
            if metric in PENDING_ACCEPTANCE_METRICS:
                counts[metric] = counts.get(metric, 0) + 1
    warnings: "list[str]" = []
    for metric, count in sorted(counts.items()):
        why = PENDING_ACCEPTANCE_METRICS[metric]
        warnings.append(f"an acceptance band names {metric} on {count} of {len(cells)} cell(s), and no run produces it yet: {why}. Until then the band reads `absent`, so a `gate` band fails its cell and a `report` band flags it (APD-ML-002).")
    return warnings


def _is_positive_seconds(value) -> bool:
    """A usable timeout: an int or float (never a bool), finite and above zero -- the rule
    ``run_experiment.py`` applies to ``outputs.dataset_create_timeout_seconds``."""
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and value > 0


def _seconds_text(value: float) -> str:
    """``value`` as an exact plain decimal (``600``, ``0.5``, ``0.0000001``), never exponent notation:
    the only form ``experiment_stack.bash`` accepts for ``JUNIPER_RECURRENCE_JUNIPER_DATA_TIMEOUT_SECONDS``,
    because it records the value in ``ports.json`` as a JSON number."""
    text = format(Decimal(repr(float(value))), "f")
    return text.rstrip("0").rstrip(".") if "." in text else text


def recurrence_data_timeout_env(app: str, cell_doc, suite_budget: "float | None") -> "dict[str, str]":
    """W1.5 (F-D5 / F-S9): the ``--up`` env that gives a recurrence service the driver's dataset budget.

    The driver bounds its own ``POST /v1/datasets`` by the cell's dataset budget, and the service
    bounds every juniper-data call it makes by its own setting (default 120 s since
    juniper-recurrence#192; the client's 30 s before it). Exporting the budget makes the two the
    same number, so a juniper-data slow enough to fit the driver's budget cannot fail inside the
    service first. On the driver's path the service only downloads an artifact the driver already
    created (``dataset_id`` refs), so this is alignment rather than a fix for a reproduced failure.

    The budget is ``suite_budget`` (``execution.dataset_create_timeout_seconds``, which also reaches
    the driver as ``--dataset-create-timeout-seconds``), else the cell's own
    ``outputs.dataset_create_timeout_seconds``. With neither set nothing is exported: the driver's
    default and the service's are both 120 s, and an operator's own export is left in charge.
    Cascor cells get nothing, and the YAML ``service:`` block still outranks env in the service.
    """
    if app != "recurrence":
        return {}
    budget = suite_budget
    if budget is None:
        outputs = cell_doc.get("outputs") if isinstance(cell_doc, dict) else None
        value = outputs.get("dataset_create_timeout_seconds") if isinstance(outputs, dict) else None
        budget = float(value) if _is_positive_seconds(value) else None
    return {} if budget is None else {RECURRENCE_DATA_TIMEOUT_ENV: _seconds_text(budget)}


def check_cascor_parallel_floor(doc: dict) -> None:
    """Refuse a parallel cascor suite whose LAUNCH tree is below the Q-6 version floor.

    Wave 7.5 / Q-6: cascor's file logger targets the shared checkout logs/juniper_cascor.log
    (H-7); N parallel cascor instances from ONE checkout race it, and because that file is the
    ONLY place the parent logger writes, the race destroys run evidence rather than merely
    interleaving it. Recurrence suites parallelise freely.

    The blanket refusal is LIFTED as of cascor 0.10.0 (2026-08-30), the first release carrying
    the JUNIPER_CASCOR_LOG_DIR override (cascor#523) that experiment_stack.bash exports per run.
    What replaces it is the version floor the old comment demanded — read from the tree that will
    actually be LAUNCHED, not from the driver's own environment.

    FAILS CLOSED. An undeterminable version refuses, because "we could not read it" and "it is
    new enough" must not resolve the same way: the failure this guards is silent, so a guard that
    defaults to permissive would restore the exact race it exists to prevent.

    **Why this is NOT part of ``load_suite``** (Overtoad decision D5, 2026-09-11;
    ``notes/JUNIPER_2026-09-11_JUNIPER-ECOSYSTEM_PERF-LANE-SIX-OWNER-DECISIONS-RULED.md``).
    ``tests/test_experiment_suite_yamls.py::test_every_suite_loads`` calls ``load_suite`` on every
    checked-in suite. CI clones only juniper-ml, so ``_cascor_tree_version()`` finds no sibling,
    returns ``None``, and this check fires — turning the R-6 drift gate **red on every CI run**
    for a suite that is perfectly valid and passes locally. Structural validation ("is this YAML
    well-formed?") must not depend on a sibling repo being present; "may this suite launch here
    and now?" legitimately does. Splitting the two is what lets a parallel cascor suite live under
    ``suites/perf/``.

    The guard itself is unchanged in strength: ``main`` calls this before any cell is
    materialised or launched, and before ``--dry-run`` prints its plan, so an operator sees the
    same refusal at the same point in the workflow as when it lived in ``load_suite``.
    """
    suite = doc.get("suite") or {}
    execution = doc.get("execution") or {}
    mode = execution.get("mode", "sequential")
    max_parallel = int(execution.get("max_parallel", 1))
    if not (mode == "parallel" and max_parallel > 1 and suite.get("app") == "cascor"):
        return
    version, how = _cascor_tree_version()
    if version is None:
        raise SuiteError(
            f"app: cascor with max_parallel > 1 needs a verifiable cascor >= "
            f"{'.'.join(map(str, CASCOR_PARALLEL_FLOOR))} (JUNIPER_CASCOR_LOG_DIR, cascor#523), "
            f"and the version could not be read: {how}. Refusing rather than assuming — the "
            f"shared-log race (Q-6 / H-7) destroys run evidence silently. Use mode: sequential."
        )
    if version < CASCOR_PARALLEL_FLOOR:
        raise SuiteError(
            f"app: cascor with max_parallel > 1 needs cascor >= "
            f"{'.'.join(map(str, CASCOR_PARALLEL_FLOOR))}; the tree that will run is "
            f"{'.'.join(map(str, version))} ({how}). Below that floor "
            f"JUNIPER_CASCOR_LOG_DIR is silently ignored and parallel cells race the shared "
            f"logs/juniper_cascor.log (Q-6 / H-7). Use mode: sequential, or point "
            f"JUNIPER_EXP_CASCOR_SRC_DIR at a tree >= the floor."
        )


#: Q-6: the first cascor release carrying JUNIPER_CASCOR_LOG_DIR (cascor#523, published
#: 2026-08-30). Below this the export is silently ignored and parallel cells race the shared
#: logs/juniper_cascor.log — the H-7 evidence-destroying race, with no signal that it happened.
CASCOR_PARALLEL_FLOOR = (0, 10, 0)


def _cascor_tree_version() -> "tuple[tuple | None, str]":
    """Version of the cascor tree the stack will LAUNCH, and how it was resolved.

    Returns ``(version_tuple_or_None, description)``.

    **Not** ``importlib.metadata.version("juniper-cascor")``. That reads the DRIVER's
    environment, which is not necessarily what runs: ``experiment_stack.bash`` launches uvicorn
    with the cascor tree as CWD, and ``JuniperCascor1``'s editable finder registers itself with
    ``sys.meta_path.append`` — *after* the default ``PathFinder`` — so CWD wins and the installed
    distribution is only a fallback (measured, ml#1488). A metadata read would therefore be a
    vacuous check: it can report a compliant version while a pinned worktree runs an older tree.

    Resolution mirrors ``experiment_stack.bash:112`` exactly, so the version reported here is the
    version of the code that will actually serve the run.
    """
    src = os.environ.get("JUNIPER_EXP_CASCOR_SRC_DIR", "").strip()
    project = os.environ.get("JUNIPER_EXP_PROJECT_DIR", "").strip()
    if src:
        tree, how = Path(src).parent, "JUNIPER_EXP_CASCOR_SRC_DIR"
    elif project:
        tree, how = Path(project) / "juniper-cascor", "JUNIPER_EXP_PROJECT_DIR"
    else:
        # No fixed parent depth. From the canonical checkout the ecosystem root is parents[3],
        # but from a session worktree the same index lands on `.../.claude/worktrees` — the trap
        # experiment_stack.bash calls out at its own PROJECT_DIR resolution, and which the first
        # version of this function walked straight into. Probe upward for the ancestor that
        # actually contains a juniper-cascor sibling instead of asserting a layout.
        tree, how = None, "ancestor probe (no JUNIPER_EXP_* override set)"
        for parent in Path(__file__).resolve().parents:
            candidate = parent / "juniper-cascor"
            if (candidate / "pyproject.toml").is_file():
                tree, how = candidate, "ancestor probe"
                break
        if tree is None:
            return None, f"{how}: no juniper-cascor sibling found above {Path(__file__).resolve()}"
    pyproject = tree / "pyproject.toml"
    if not pyproject.is_file():
        return None, f"{how} -> {tree} (no pyproject.toml)"
    m = re.search(r'(?m)^version\s*=\s*"([0-9]+(?:\.[0-9]+)*)"', pyproject.read_text(encoding="utf-8"))
    if not m:
        return None, f"{how} -> {tree} (no static version in pyproject.toml)"
    return tuple(int(p) for p in m.group(1).split(".")), f"{how} -> {tree} @ {m.group(1)}"


def _resolve_base_config(suite_path: Path, config_rel: str) -> Path:
    """Resolve a base_config entry relative to the suite file.

    Sibling-repo references (``../../../../juniper-cascor/...``) assume the
    canonical ecosystem layout; from a session worktree the relative walk lands
    outside the ecosystem. When ``JUNIPER_EXP_PROJECT_DIR`` is set (the launcher's
    own worktree override), the path is rebased onto it from its first
    ``juniper-*`` component.

    The override WINS over a literal walk that happens to resolve. It used to be
    consulted only when the literal missed, which made it an override in name and a
    fallback in fact: launched from the canonical juniper-ml checkout the literal
    always resolves, so a campaign that pinned cascor to a worktree would silently
    take its CODE from the worktree and its CONFIG from the primary. That mixed tree
    is worse than either pure one, and nothing in the manifest would have shown it.
    An override that does not exist on disk still falls back, so a stale or
    mistyped ``JUNIPER_EXP_PROJECT_DIR`` degrades rather than hard-failing the suite.
    """
    literal = (suite_path.parent / config_rel).resolve()
    project_dir = os.environ.get("JUNIPER_EXP_PROJECT_DIR", "").strip()
    if project_dir:
        parts = Path(config_rel).parts
        for i, part in enumerate(parts):
            if part.startswith("juniper-"):
                rebased = (Path(project_dir) / Path(*parts[i:])).resolve()
                if rebased.exists():
                    return rebased
                break
    return literal


def _set_dotted(config: dict, dotted: str, value) -> None:
    parts = dotted.split(".")
    node = config
    for part in parts[:-1]:
        nxt = node.get(part)
        if nxt is None:
            nxt = {}
            node[part] = nxt
        if not isinstance(nxt, dict):
            raise SuiteError(f"override path {dotted!r} crosses non-mapping node {part!r}")
        node = nxt
    node[parts[-1]] = value


def expand_cells(doc: dict, suite_path: Path) -> "list[dict]":
    """Ordered cell list: configs × matrix product, minus exclude, plus include."""
    suite = doc["suite"]
    matrix = doc.get("matrix") or {}
    include = doc.get("include") or []
    exclude = doc.get("exclude") or []
    for row in exclude:
        if not isinstance(row, dict) or not row:
            raise SuiteError("exclude entries must be non-empty mappings of dotted path -> value")

    combos: "list[dict]" = [{}]
    if matrix:
        keys = list(matrix)
        for key, values in matrix.items():
            if not isinstance(values, list) or not values:
                raise SuiteError(f"matrix.{key} must be a non-empty list")
        combos = [dict(zip(keys, values)) for values in itertools.product(*(matrix[k] for k in keys))]

    def excluded(overrides: dict) -> bool:
        return any(all(overrides.get(k) == v for k, v in row.items()) for row in exclude)

    # W5.4: suite-level bands reach every cell; an include row's bands reach that row only. Bands are
    # NOT part of the cell id -- they judge the result, they do not change the experiment, so adding a
    # band to a row keeps its id (and its resume identity) stable.
    suite_bands = parse_acceptance(doc.get("acceptance"), "acceptance")

    cells: "list[dict]" = []
    index = 0
    for config_rel in suite["base_config"]:
        config_path = _resolve_base_config(suite_path, config_rel)
        for overrides in combos:
            if excluded(overrides):
                continue
            # Hash the RELATIVE reference, not the resolved path — cell ids stay
            # identical between the canonical checkout and a worktree (JUNIPER_EXP_PROJECT_DIR rebase).
            cell_id = f"c{index:03d}-{_sha8(config_rel + json.dumps(overrides, sort_keys=True))}"
            cells.append({"cell_id": cell_id, "index": index, "name": None, "config_path": str(config_path), "overrides": dict(overrides), "acceptance": list(suite_bands)})
            index += 1
    for position, item in enumerate(include):
        if not isinstance(item, dict) or "overrides" not in item:
            raise SuiteError("include entries must be mappings with an 'overrides' key")
        config_rel = item.get("config", suite["base_config"][0])
        config_path = _resolve_base_config(suite_path, config_rel)
        overrides = dict(item["overrides"])
        cell_id = f"c{index:03d}-{_sha8(config_rel + json.dumps(overrides, sort_keys=True))}"
        row_bands = parse_acceptance(item.get("acceptance"), f"include[{position}].acceptance")
        cells.append({"cell_id": cell_id, "index": index, "name": item.get("name"), "config_path": str(config_path), "overrides": overrides, "acceptance": list(suite_bands) + row_bands})
        index += 1
    if not cells:
        raise SuiteError("suite expands to zero cells")
    return cells


def materialise_cell(cell: dict, suite: dict, suite_dir: Path, validate) -> Path:
    """Write the fully-resolved standalone experiment YAML for one cell."""
    config_path = Path(cell["config_path"])
    try:
        config = yaml.safe_load(config_path.read_text())
    except (OSError, yaml.YAMLError) as exc:
        raise SuiteError(f"{cell['cell_id']}: cannot read base config {config_path}: {exc}") from exc
    for dotted, value in cell["overrides"].items():
        _set_dotted(config, dotted, value)
    if suite.get("seed_policy", "fixed") == "per_cell":
        base_seed = int(config.get("experiment", {}).get("seed", 0))
        derived = base_seed + cell["index"]
        config.setdefault("experiment", {})["seed"] = derived
        params = config.get("dataset", {}).get("params")
        if isinstance(params, dict) and "seed" in params:
            params["seed"] = derived
    exp = config.setdefault("experiment", {})
    exp["name"] = f"{suite['name']}-{cell['cell_id']}"
    cell_dir = suite_dir / "cells" / cell["cell_id"]
    cell_dir.mkdir(parents=True, exist_ok=True)
    out = cell_dir / "experiment.yaml"
    out.write_text(yaml.safe_dump(config, sort_keys=False))
    if validate is not None:
        try:
            validate(out)
        except Exception as exc:
            raise SuiteError(f"{cell['cell_id']}: resolved config rejected by the driver: {exc}") from exc
    return out


def _driver_module():
    """The real driver module, imported by path — None if unavailable."""
    try:
        import importlib.util

        spec = importlib.util.spec_from_file_location("run_experiment_for_suite", DEFAULT_DRIVER)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    except Exception:
        return None


def _driver_validator():
    """The real driver's load_config, imported by path — None if unavailable.

    A wrapper over ``_driver_module`` since juniper-ml#2210, which needs the whole module for
    ``worst_case_budget``; ``main`` validates through the module directly.
    """
    mod = _driver_module()
    return None if mod is None else (lambda path: mod.load_config(path))


def driver_budgets(driver, configs: "dict[str, dict]", max_wall_seconds: "float | None", dataset_create_timeout_seconds: "float | None") -> "dict[str, dict[str, float]]":
    """juniper-ml#2210: each cell's worst-case driver budget, phase by phase.

    ``configs`` maps cell id to the driver's ``load_config`` result for the cell's materialised YAML.
    The driver does both halves, so this is not a second copy of its defaults: ``load_config``
    normalises the cell (defaults, phase switches) and ``worst_case_budget`` adds up the bounds, given
    the two budgets run_suite forwards as flags. run_suite forwards no ``--health-timeout``, so the
    driver's default applies there.
    """
    return {cell_id: driver.worst_case_budget(config, max_wall_seconds=max_wall_seconds, dataset_create_timeout_seconds=dataset_create_timeout_seconds) for cell_id, config in configs.items()}


def check_per_run_timeout(timeout: float, budgets: "dict[str, dict[str, float]]", declared: bool = True) -> None:
    """Refuse the suite when ``per_run_timeout_seconds`` does not exceed every cell's worst-case driver budget.

    juniper-ml#2210. ``per_run_timeout_seconds`` is run_suite's SUBPROCESS ceiling. When it fires,
    ``execute_cell`` records ``timed_out`` with ``exit_code: null`` and returns before the manifest
    read: the driver's ``finally`` never writes ``manifest.json``, the row carries no ``run_dir``,
    phases or metrics, and ``--resume`` runs the cell again. So the driver must be what stops a run,
    and that holds only while this ceiling sits above everything the driver may spend.

    The R-6 gate (``tests/test_experiment_suite_yamls.py``) compared it with the wall budget alone,
    but the driver's other budgets ADD to that one: the health waits, dataset creation, and on
    recurrence a fresh wall budget for predict and for crossval, plus save_model. ``driver_budgets``
    sums them per cell. The test is ``>``, not ``>=``: at equality the kill still lands before the
    manifest write.

    Here and not in ``load_suite``, for the reason D5 moved the cascor floor out of it: the sum needs
    each cell's RESOLVED config, and a recurrence suite's base config lives in a sibling repo CI does
    not clone. Still before the first ``--up``, like D2's ``runtime:`` check: a refusal after N cells
    would come after N runs. ``declared`` says whether the suite set the value or got the default.
    """
    short = {cell_id: terms for cell_id, terms in budgets.items() if not timeout > sum(terms.values())}
    if not short:
        return
    cell_id = max(short, key=lambda key: sum(short[key].values()))
    terms = short[cell_id]
    total = sum(terms.values())
    source = "" if declared else " (the default: the suite sets none)"
    raise SuiteError(
        f"execution.per_run_timeout_seconds={timeout:g}{source} does not exceed the worst-case driver budget of {len(short)} of {len(budgets)} cell(s); "
        f"the largest is {cell_id} at {total:g}s ({' + '.join(f'{name} {seconds:g}' for name, seconds in terms.items())}). "
        "run_suite would kill the driver before it writes manifest.json, recording 'timed_out' with exit_code null. "
        f"Raise per_run_timeout_seconds above {total:g}, or lower the budgets those terms come from (juniper-ml#2210)."
    )


_JSONL_LOCK = threading.Lock()


def _append_jsonl(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with _JSONL_LOCK:
        with path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, sort_keys=True) + "\n")


def thread_budget_env(app: str, max_parallel: int) -> "dict[str, str]":
    """H-11 budget split for parallel cells: CASCOR_NUM_PROCESSES (or the BLAS vars for
    recurrence) = max(1, floor(nproc / (2 * max_parallel))); cascor BLAS pinned at 2."""
    nproc = os.cpu_count() or 1
    split = max(1, nproc // (2 * max_parallel))
    if app == "cascor":
        return {"OMP_NUM_THREADS": "2", "MKL_NUM_THREADS": "2", "OPENBLAS_NUM_THREADS": "2", "CASCOR_NUM_PROCESSES": str(split)}
    return {"OMP_NUM_THREADS": str(split), "MKL_NUM_THREADS": str(split), "OPENBLAS_NUM_THREADS": str(split)}


#: ``runtime:`` key -> the process environment variables it sets. D2 (below) chose the
#: environment route, so every entry here is a variable name, never a Python-level setter.
#: ``blas_threads`` fans out to all three BLAS families because which one binds depends on the
#: BLAS the environment resolved -- ``JuniperCascor1`` ships MKL and OpenBLAS both, and pinning
#: only one leaves the other at its default of "every core".
RUNTIME_BLAS_VARS: "tuple[str, ...]" = ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS")

#: `runtime:` sub-key -> the variables it sets. Used to decide which of a cell's runtime values
#: were asked for BY THE SUITE (matrix / include) rather than inherited from a base config.
RUNTIME_KEY_VARS: "dict[str, tuple[str, ...]]" = {
    "blas_threads": RUNTIME_BLAS_VARS,
    "num_processes": ("CASCOR_NUM_PROCESSES",),
    "eval_metrics_enabled": ("JUNIPER_CASCOR_EVAL_METRICS_ENABLED",),
}

#: The variables the H-11 parallel budget also sets, and therefore the only ones whose
#: precedence is contested. Everything else in a `runtime:` block applies unconditionally.
_H11_CONTESTED_VARS: frozenset = frozenset(RUNTIME_BLAS_VARS) | {"CASCOR_NUM_PROCESSES"}


def _explicit_runtime_vars(overrides: dict) -> "set[str]":
    """The env vars this cell's own overrides name, via dotted `runtime.<key>` paths."""
    named: "set[str]" = set()
    for path in overrides or {}:
        if isinstance(path, str) and path.startswith("runtime."):
            named.update(RUNTIME_KEY_VARS.get(path.split(".", 1)[1], ()))
    return named


def runtime_block_env(doc: dict, app: str = "cascor") -> "dict[str, str]":
    """Map a cell's ``runtime:`` block onto the environment the launcher exports to the service.

    **The Overtoad decision D2**
    (``notes/JUNIPER_2026-09-11_JUNIPER-ECOSYSTEM_PERF-LANE-SIX-OWNER-DECISIONS-RULED.md``):
    implement ``runtime:`` as *the launcher exporting the variables at cascor bring-up* -- the
    process-tree-wide route -- and not as ``torch.set_num_threads`` on the training thread. The
    alternative was put to the Overtoad and declined: cascor's two width mechanisms are independent,
    and only the environment one reaches the candidate workers, which inherit the ancestor's pool
    through ``forkserver``.

    **The gate on that ruling is PARTLY discharged, and the remaining part is named here so this
    docstring does not become the place the gap goes to die.**
    ``notes/JUNIPER_2026-09-16_JUNIPER-ECOSYSTEM_PERF-LANE-THREAD-WIDTH-SWEEP.md`` §2 establishes
    the two things that justify wiring the route up at all: ``icv_in`` equals the requested width
    in every arm (so the route *binds*), and capping at 2 measurably reduces output-pass time.
    Do NOT re-quote that note's "-33%" -- its §2 correction of 2026-09-22 shows the column it was
    computed from sums every output pass rather than the first, so the figure is real but
    mislabelled, and it UNDERSTATES the true initial-pass benefit.
    What the note does NOT establish is the gate's item 4, *"epoch counts per phase"*:
    ``util/ad-hoc/2026-09-16_thread_width_arm.py`` emits ``later_pass_count`` and
    ``candidate_phase_count``, which are counts of STAGES, not of epochs -- the string "epoch"
    does not occur anywhere in the 40 evidence files, though the arm's own docstring claims it
    reports "epochs completed". So the note's headline that cascor#531's 1.52x penalty "does not
    reproduce" rests on candidate-phase WALL TIME alone. Wall time is epochs x time-per-epoch, so
    a flat wall is consistent with no effect **and** with two effects cancelling -- and cancelling
    is the live possibility, because the ruling's §1 records exactly two channels moving in
    opposite directions (throughput 1.26x -> 1.14x, epoch count 1.21x -> 1.03x). The epoch-count
    channel is numerics-driven (thread count changes BLAS reduction order, hence where a
    patience-based loop stops), so it bears on result IDENTITY, not merely speed.

    None of that blocks this function: a ``runtime:`` key that is accepted and discarded is a
    defect whichever way the penalty question resolves. It does mean **no one should cite this
    code as evidence that the penalty question is closed.**

    **Until this function existed the whole block was accepted and discarded.**
    ``run_experiment.py`` validates all three keys (``RUNTIME_KEYS``, :171) and rejects unknown
    ones, and nothing anywhere read a value. Three consequences, in increasing order of harm:

    1. A suite that wrote ``runtime: {blas_threads: 2}`` ran 16-wide anyway -- i.e. paid the full
       burst the cap was written to avoid.
    2. A **matrix** that varied the key measured one configuration N times. That is the inert-axis
       failure PF-2 was re-specified to escape, and it is exactly what D3's ruling tells the next
       session to dry-run-check for before committing PF-3's ~6.7 h matrix ("verify that the
       cell's ``thread_env`` is non-null"). That check is only meaningful once something binds.
    3. ``eval_metrics_enabled`` was the worst of the three, because the schema *herds* authors
       into it: putting it in ``service:`` raises *"eval_metrics_enabled belongs in runtime:
       (process env), not service:"* (``run_experiment.py:604``). The error message routed people
       to a key that did nothing.

    Values are validated here rather than coerced. A ``blas_threads: 0`` that silently became
    "unset" would reproduce the original defect one layer down -- a key that looks applied and
    is not -- so a bad value raises ``SuiteError`` and the suite refuses to start.

    Returns ``{}`` for a cell with no ``runtime:`` block, which leaves the launcher's inherited
    environment exactly as it is today.
    """
    # `doc` itself is type-checked before `.get` for the same reason its `runtime` block is
    # below: a materialised cell is always a mapping TODAY, but a hand-edited or truncated one
    # would reach here as a list or a string and raise AttributeError -- an internal traceback
    # from a function whose entire job is to turn malformed YAML into a clean SuiteError. That
    # is exactly the failure `load_suite` already documents against itself.
    if not isinstance(doc, dict):
        raise SuiteError(f"cell YAML must be a mapping, got {type(doc).__name__}")
    raw = doc.get("runtime")
    if raw is None:
        return {}
    # `or {}` guards ABSENCE, not TYPE: `runtime: []` is truthy-empty and would sail through it
    # into `.get`, which lists do not have. Type-check instead.
    if not isinstance(raw, dict):
        raise SuiteError(f"runtime block must be a mapping, got {type(raw).__name__}")

    env: "dict[str, str]" = {}

    def _present(key: str) -> bool:
        """Present AND non-null.

        ``null`` means CLEAR, not "error". This repo's dotted-override mechanism cannot delete a
        key -- ``_set_dotted`` WRITES ``None`` -- so ``runtime.blas_threads: null`` in a matrix
        is the only way an author can say "this cell runs unpinned", and
        ``suites/p4/e-e-recurrence-readout-spectrum.yaml`` already uses exactly that idiom on
        ``train.rff_features``. Treating ``None`` as a validation error would mean that the very
        change which made ``blas_threads`` matter also removed the only way to turn it off --
        and it would do so by refusing the whole suite with exit 2.
        """
        return key in raw and raw[key] is not None

    def _positive_int(key: str) -> int:
        value = raw[key]
        # bool is an int subclass and `runtime: {blas_threads: true}` would otherwise become 1.
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise SuiteError(f"runtime.{key} must be a positive integer, got {value!r}")
        return value

    if _present("blas_threads"):
        width = str(_positive_int("blas_threads"))
        env.update({var: width for var in RUNTIME_BLAS_VARS})
    if _present("num_processes"):
        # Withheld for recurrence for the same reason `thread_budget_env` withholds it: it is a
        # cascor knob (`cascade_correlation.py` reads the bare `CASCOR_NUM_PROCESSES`), and
        # exporting it into a recurrence run would put a meaningless variable into that run's
        # manifest `thread_env` and its baseline `HOST.json.thread_budget` -- where it becomes a
        # host-identity field and can refuse a comparison over a knob nothing read.
        if app == "cascor":
            env["CASCOR_NUM_PROCESSES"] = str(_positive_int("num_processes"))
        else:
            _positive_int("num_processes")  # still validated, so a typo is not silently ignored
    if _present("eval_metrics_enabled"):
        flag = raw["eval_metrics_enabled"]
        if not isinstance(flag, bool):
            raise SuiteError(f"runtime.eval_metrics_enabled must be a boolean, got {flag!r}")
        # cascor's `_env_flag` (manager.py:45, called at :1212) reads 1/0, true/false, yes/no, on/off and treats
        # BLANK as the default -- so emitting "" for false would enable it. Emit the word.
        env["JUNIPER_CASCOR_EVAL_METRICS_ENABLED"] = "true" if flag else "false"
    return env


def _read_registry(suite_dir: Path) -> "dict[str, dict]":
    registry = suite_dir / "registry.jsonl"
    rows: "dict[str, dict]" = {}
    if registry.exists():
        for line in registry.read_text().splitlines():
            if line.strip():
                row = json.loads(line)
                rows[row["cell_id"]] = row
    return rows


def _is_metric(value) -> bool:
    """A number worth a column. An isinstance test, NEVER truthiness: `cv_r2 == 0.0` is a real
    result and must be surfaced, as must `-18081.0`. `bool` is an `int` subclass and is excluded."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _dig(block, path: "tuple[str, ...]"):
    """`block[path[0]][path[1]]...`, or None as soon as a level is absent or not a mapping --
    which is how a `crossval: null` block yields no `cv_*` key rather than an exception."""
    for key in path:
        if not isinstance(block, dict):
            return None
        block = block.get(key)
    return block


def _read_stats(run_dir: Path, name: str = "stats.json") -> "dict | None":
    """The run's ``artifacts/results/stats.json`` as a mapping, or ``None`` when it is missing, unreadable
    or not a JSON object -- which ``_row_metrics`` must tell apart from a readable file with no headline.
    ``name`` reads another results file the same way: ``_final_eval_block`` reads ``metrics_final.json``."""
    stats_file = run_dir / "artifacts" / "results" / name
    if not stats_file.exists():
        return None
    try:
        stats = json.loads(stats_file.read_text())
    except (OSError, ValueError):
        return None
    return stats if isinstance(stats, dict) else None


def _final_eval_block(stats: dict, run_dir: "Path | None") -> "dict | None":
    """The labelled final-evaluation block behind a parsed stats.json (juniper-ml#2064), or ``None``.

    A stats.json written since juniper-ml#2064 (``juniper-experiment-stats/2``) carries it as
    ``cascor.eval_scalars``. One written before (``/1``) does not: its ``eval_scalars`` are the in-loop values,
    unlabelled, and are never read as held out. For such a file the block is re-derived from the run's own
    ``metrics_final.json`` -- the ``/v1/metrics`` body the stats were built from, which has carried
    ``eval_metrics.final`` since juniper-cascor#614 -- by the writer's own ``stats_summary.cascor_eval_blocks``.
    stats.json is not rewritten. This is how ``--reaggregate`` gives a suite run before juniper-ml#2064 its
    ``test_*`` columns.
    """
    cascor = stats.get("cascor")
    if not isinstance(cascor, dict):
        return None
    # Not wrapped in try/except ImportError, like `_gate_metrics`: a missing sibling is a packaging bug.
    from experiments import stats_summary as ss

    block = cascor.get("eval_scalars")
    if ss.is_labelled_eval_block(block):
        return block
    body = _read_stats(run_dir, "metrics_final.json") if run_dir is not None else None
    return ss.cascor_eval_blocks(body)["eval_scalars"] if body is not None else None


def _held_out_columns(stats: dict, run_dir: "Path | None") -> dict:
    """``CASCOR_TEST_COLUMNS`` from the final-evaluation block, and ONLY when it scored the ``test`` split.

    A ``validation`` block is the finished model scored on the split early stopping read; it fills no
    ``test_*`` column, and neither does an absent block. Each value passes ``_is_metric``, as every column does.
    """
    block = _final_eval_block(stats, run_dir)
    if not isinstance(block, dict) or block.get("split") != CASCOR_HELD_OUT_SPLIT:
        return {}
    return {column: block[key] for column, key in CASCOR_TEST_COLUMNS if _is_metric(block.get(key))}


def _stats_headline(stats: dict, run_dir: "Path | None" = None) -> dict:
    """Every path-table column whose value in this parsed stats.json is a number (``_is_metric``), plus the
    held-out ``test_*`` columns (``_held_out_columns``; ``run_dir`` lets a pre-juniper-ml#2064 stats.json
    re-derive them from its ``metrics_final.json``)."""
    out: dict = {}
    for block_name, table in (("cascor", CASCOR_HEADLINE_PATHS), ("recurrence", RECURRENCE_HEADLINE_PATHS)):
        block = stats.get(block_name)
        if not isinstance(block, dict):
            continue
        for column, path in table:
            value = _dig(block, path)
            if _is_metric(value):
                out[column] = value
    out.update(_held_out_columns(stats, run_dir))
    return out


def _headline_metrics(run_dir: Path) -> dict:
    """The per-cell numbers ``aggregate.csv`` / ``REPORT.md`` carry, read from the run's stats.json.

    Both apps read the nested shape ``stats_summary.build_stats`` writes, through one path table each:
    recurrence through ``RECURRENCE_HEADLINE_PATHS`` (W0.4, F-D2), cascor through
    ``CASCOR_HEADLINE_PATHS`` (APD-ML-002, 2026-10-26) -- ``train_accuracy`` and ``val_accuracy`` from
    ``stats["cascor"]["final"]``. A missing or null ``crossval`` block yields no ``cv_*`` key at all: an
    absent cross-validation is not a cross-validation that scored nothing. Likewise a run with no val
    split yields no ``val_accuracy``. The held-out ``test_*`` columns (juniper-ml#2064,
    ``CASCOR_TEST_COLUMNS``) come from the labelled final-evaluation block, and only when it scored the
    ``test`` split (``_held_out_columns``).

    The test is ``_is_metric`` for every column: ``0.0`` is kept, ``bool`` / ``None`` / strings are
    dropped, and a NaN or infinite number is KEPT -- it is a result, and ``evaluate_acceptance`` fails it
    against any band rather than calling it absent. Names at the TOP of either block are never read: the
    pre-fix readers looked there (``final_accuracy`` / ``test_accuracy`` / ``val_accuracy``, ``r2`` /
    ``train_r2`` / ``cv_r2``) and no writer ever put anything there. ``final_accuracy`` is gone
    (``RETIRED_ACCEPTANCE_METRICS``).

    A missing, unreadable or non-object stats.json yields ``{}``.
    """
    stats = _read_stats(run_dir)
    return {} if stats is None else _stats_headline(stats, run_dir)


def _row_metrics(row: dict) -> dict:
    """The headline numbers ``aggregate`` prints for one registry row.

    Re-read from the run's own stats.json whenever it is readable -- the same rule ``_gate_metrics``
    already follows for ``step_count`` -- and the row's recorded ``metrics`` only when it is not (the run
    dir pruned, moved or never written). The recorded value is what ``apply_acceptance`` judged when the
    cell ran, and ``registry.jsonl`` keeps it unchanged; reading the file again is what lets a suite
    aggregated before a column existed gain it (``--reaggregate``, APD-ML-002), and keeps it gained after
    a later ``--resume`` re-aggregates the suite. A stats.json written before juniper-ml#2064 gains the
    ``test_*`` columns from the run's ``metrics_final.json`` the same way (``_final_eval_block``).
    """
    run_dir = row.get("run_dir")
    stats = _read_stats(Path(run_dir)) if isinstance(run_dir, str) and run_dir else None
    if stats is not None:
        return _stats_headline(stats, Path(run_dir))
    recorded = row.get("metrics")
    return recorded if isinstance(recorded, dict) else {}


def _failed_phase_summary(phases) -> str:
    """``crossval failed: HTTP 422: ...`` for each phase the driver's manifest records as neither
    ``ok`` nor ``skipped`` -- the same rule ``run_experiment.derive_recurrence_outcome`` uses.

    Reads the per-phase block ``run_experiment.py`` writes (W0.3). ``""`` when there is none, so a
    manifest from a driver that predates the block falls back to the bare outcome.
    """
    if not isinstance(phases, dict):
        return ""
    parts = []
    for name, record in phases.items():
        if not isinstance(record, dict) or record.get("status") in ("ok", "skipped"):
            continue
        if record.get("status") == "failed":
            parts.append(f"{name} failed: {record.get('error') or 'no error recorded'}")
        else:
            parts.append(f"{name} {record.get('status')}")
    return "; ".join(parts)


def _outcome_line(row: dict) -> str:
    """The outcome plus the parenthesised reason the suite prints for one cell.

    A degraded cell names the phase it lost -- ``degraded (crossval failed: HTTP 422: ...)`` --
    from the driver's per-phase record; every other outcome keeps the suite-level ``error`` it
    always printed.
    """
    detail = _failed_phase_summary(row.get("phases")) if row.get("outcome") == "degraded" else ""
    detail = detail or row.get("error") or ""
    return f"{row.get('outcome')}" + (f" ({detail})" if detail else "")


def _band_text(band: dict) -> str:
    """``[-1.0, 0.5]``, ``>= -1.0`` or ``<= 0.5`` -- the bound as the report prints it."""
    low, high = band.get("min"), band.get("max")
    if low is not None and high is not None:
        return f"[{low}, {high}]"
    return f">= {low}" if low is not None else f"<= {high}"


def evaluate_acceptance(bands: "list[dict]", metrics: dict) -> "list[dict]":
    """Compare each band with the cell's headline metrics (W5.4).

    One result per band: the band's own fields plus ``value`` (the metric as ``_headline_metrics``
    read it, ``None`` when absent) and ``result`` -- ``pass``, ``fail`` or ``absent``. ``absent`` is
    its own word rather than a ``fail`` because the plan separates the two (a gate that cannot be
    evaluated has not passed, but the report must say WHY). Bounds are inclusive; the comparison is
    the plain float comparison, so ``cv_r2 = -18081.0`` against ``[-1.0, 0.5]`` fails and ``-1.0``
    passes.

    A NaN or infinite value is ``fail`` against ANY band, and keeps its value so the report prints it
    (APD-ML-002 ruling 4, 2026-10-26). The plain comparison let every one of them through somewhere:
    every comparison with NaN is false, so NaN passed ``min`` and ``max`` alike; ``+inf`` passed a
    ``min`` band and ``-inf`` a ``max`` band. A diverged run is not inside a band. Only a ``float`` can
    be non-finite -- an ``int`` never is, and ``math.isfinite`` would overflow on a huge one.
    """
    results: "list[dict]" = []
    for band in bands:
        value = (metrics or {}).get(band["metric"])
        if not _is_metric(value):
            result = "absent"
            value = None
        elif isinstance(value, float) and not math.isfinite(value):
            result = "fail"
        else:
            low, high = band.get("min"), band.get("max")
            below = low is not None and value < low
            above = high is not None and value > high
            result = "fail" if (below or above) else "pass"
        results.append({**band, "value": value, "result": result})
    return results


def _acceptance_summary(results: "list[dict]") -> str:
    """``cv_r2=-18081.0 outside [-1.0, 0.5] (gate); cv_r2_std absent (gate)`` -- the misses, for the console and the row's ``error``."""
    parts = []
    for item in results:
        if item["result"] == "pass":
            continue
        if item["result"] == "absent":
            parts.append(f"{item['metric']} absent ({item['mode']})")
        else:
            parts.append(f"{item['metric']}={item['value']} outside {_band_text(item)} ({item['mode']})")
    return "; ".join(parts)


def _acceptance_cell(row: dict) -> str:
    """The one-cell summary for ``aggregate.csv`` / the REPORT table: ``""`` without bands, ``pass``, or the misses."""
    results = row.get("acceptance")
    if not results:
        return ""
    return _acceptance_summary(results) or "pass"


def apply_acceptance(row: dict, bands: "list[dict]") -> None:
    """Record the band results on the registry row and apply R6's outcome semantics (W5.4).

    Only a ``succeeded`` cell can change outcome here: a cell that is already ``failed``,
    ``degraded``, ``stalled`` or ``timed_out`` keeps that outcome (the phase failure is the finding;
    its bands are still evaluated and recorded so the report can say what the numbers were). For a
    succeeded cell, any ``gate`` miss or absence makes it ``failed`` and names the misses in
    ``error``; otherwise any ``report`` miss or absence makes it ``flagged`` with the same note.
    Cells with no bands are untouched and carry no ``acceptance`` key.
    """
    if not bands:
        return
    results = evaluate_acceptance(bands, row.get("metrics") or {})
    row["acceptance"] = results
    if row.get("outcome") != "succeeded":
        return
    gate_misses = [r for r in results if r["mode"] == "gate" and r["result"] != "pass"]
    report_misses = [r for r in results if r["mode"] == "report" and r["result"] != "pass"]
    if gate_misses:
        row["outcome"] = "failed"
        row["error"] = "acceptance: " + _acceptance_summary(gate_misses + report_misses)
    elif report_misses:
        row["outcome"] = "flagged"
        row["error"] = "acceptance: " + _acceptance_summary(report_misses)


def _stack_transcript(argv: "list[str]", proc: subprocess.CompletedProcess) -> str:
    """One launcher call, whole: the argv it ran, its exit code, all of stdout, all of stderr."""
    return f"$ {shlex.join(argv)}\nexit {proc.returncode}\n--- stdout ---\n{proc.stdout or ''}--- stderr ---\n{proc.stderr or ''}"


def _keep_stack_log(action: str, transcript: str, run_id: "str | None", cell_dir: Path) -> "str | None":
    """Keep a launcher call's full output beside the run's other evidence; return where, or None.

    ``execute_cell`` captures ``--up`` and ``--down`` and used to keep a 500-character tail of
    ``--up``, and only on failure. When four suite cells shared one data port (juniper-ml#2752), no
    "allocated juniper-data port" line survived anywhere; only each run's ``ports.json`` and the
    services' own logs witnessed it. The transcript now goes to ``<run_dir>/logs/stack_<action>.log`` whenever the run dir
    exists, and otherwise -- an ``--up`` that failed before making one, or named no run -- to
    ``stack_<action>-<run id or UTC time>.log`` in the cell's suite directory, so a re-run of the cell
    adds a file instead of overwriting one. Keeping evidence never decides a cell's outcome: a write
    that fails is reported on stderr and returns None.

    Nothing is written THROUGH a symlink (juniper-ml#2752 review, round 2). The launcher makes no symlinked
    run dir or ``logs/``, so either one sends the transcript to the cell's directory instead of into whatever
    it points at, and the file itself is opened with O_NOFOLLOW. A character UTF-8 cannot encode, such as
    a non-UTF-8 path byte decoded with surrogateescape, is written as a backslash escape, never raised.
    """
    safe_id = run_id if run_id and _SAFE_RUN_ID.fullmatch(run_id) else None
    run_dir = DEFAULT_RUN_ROOT / safe_id if safe_id else None
    if run_dir is not None and run_dir.is_dir() and not run_dir.is_symlink() and not (run_dir / "logs").is_symlink():
        path = run_dir / "logs" / f"stack_{action}.log"
    else:
        path = cell_dir / f"stack_{action}-{safe_id or datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')}.log"
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        # The opener adds O_NOFOLLOW to open()'s own flags; the file object owns the fd from the start.
        with open(path, "w", encoding="utf-8", errors="backslashreplace", opener=lambda name, flags: os.open(name, flags | os.O_NOFOLLOW, 0o600)) as handle:
            handle.write(transcript)
    except (OSError, ValueError) as exc:
        print(f"[suite] warning: could not keep the launcher's --{action} output at {path}: {exc}", file=sys.stderr, flush=True)
        return None
    return str(path)


def execute_cell(
    cell: dict,
    cell_yaml: Path,
    app: str,
    timeout: float,
    launcher: Path,
    driver: Path,
    python_bin: str,
    extra_env: "dict[str, str] | None" = None,
    stall_seconds: "float | None" = None,
    max_wall_seconds: "float | None" = None,
    suite_name: "str | None" = None,
    runtime_env: "dict[str, str] | None" = None,
    dataset_create_timeout_seconds: "float | None" = None,
    service_env: "dict[str, str] | None" = None,
    shared_equities_cache: "str | None" = None,
) -> dict:
    """--up → driver → --down for one cell; never raises for a cell-level failure.

    ``shared_equities_cache`` (W5.6) is passed through as ``--shared-equities-cache DIR`` on the
    ``--up`` and recorded on the row; ``main`` resolves it from the flag or the launcher's env knob.

    ``stall_seconds`` forwards ``execution.stall_seconds`` to the driver's Q-2 stall
    detector. It matters because the detector watches ``current_epoch``, which only
    advances during OUTPUT-layer training — no progress is reported while the CANDIDATE
    pool trains. A cell whose candidate phase runs longer than the driver default (120 s)
    is therefore marked ``stalled`` while perfectly healthy, and the suite has no way to
    say otherwise. Observed on the P4 E-A grid: every ``candidate_pool_size >= 16`` cell
    stalled at ~130 s, then completed normally in 513–1258 s once the window was raised.

    ``runtime_env`` is the cell's ``runtime:`` block resolved by ``runtime_block_env`` (D2).
    It is applied AFTER ``extra_env``, so a per-cell value **overrides** the H-11 parallel
    budget split. That precedence is not a preference, it is what makes PF-3 expressible:
    PF-3's second axis IS per-cell thread width, so if the H-11 split won, every cell of that
    matrix would run at the same width and the axis would be inert -- the identical defect that
    wasted PF-2's dataset axis and that D3's ruling now demands a one-cell run to rule out.

    ``main`` narrows that override to the keys the SUITE NAMES before calling this, so a width
    merely inherited from a base config still loses to H-11 and cannot silently oversubscribe a
    parallel run. Both values are recorded on the registry row (``thread_budget`` and
    ``runtime_env``) so the contest is legible **in ``registry.jsonl``** -- note that
    ``aggregate()`` writes neither to ``aggregate.csv`` nor to ``REPORT.md``, so a reader who
    only opens the report will not see it.

    ``max_wall_seconds`` forwards ``execution.max_wall_seconds`` to the driver's Q-2
    wall-clock budget, and is the same class of defect one field over. A suite could
    always reach the budget through a dotted ``matrix`` / ``include`` override — the
    widest suite in the repo does exactly that
    (``suites/p4/e-i-cascor-cap-ceiling.yaml`` sets ``outputs.max_wall_seconds``) — but
    an un-overridden cell silently inherited ``base_config``'s value (3600 s for
    ``spiral-baseline``) with no signal at all. Measured on the E-I run
    (``20260814T091542Z``), its cap-128 cell took 4243.6 s and would have been truncated by
    that inherited default, while cap 64 cleared it by only 693 s. Note this is NOT
    ``per_run_timeout_seconds``, which kills the driver from the OUTSIDE and records
    ``timed_out`` where the driver would otherwise write an honest ``timed_out``
    manifest of its own.

    ``dataset_create_timeout_seconds`` forwards ``execution.dataset_create_timeout_seconds`` to the
    driver's dataset-create budget (W1.5, F-D5), on the same omit-when-unset rule. ``service_env``
    is ``recurrence_data_timeout_env``'s result: it joins the environment ``--up`` (and the driver)
    get, and the row records it as ``service_env``.

    The launcher's full ``--up`` and ``--down`` output is kept on every path (``_keep_stack_log``),
    and the row names where: ``stack_up_log`` and ``stack_down_log``.
    """
    started = time.time()
    # D-C: the suite is the only layer that knows the cell id, and the launcher passes
    # it through to cascor's process env so every snapshot this cell writes records
    # which cell produced it. Note the launcher is invoked with ``--experiment
    # cell_id`` below, so without this the cell id would be the ONLY identity recorded
    # and the suite it belongs to would be lost.
    provenance_env = {"JUNIPER_CASCOR_CELL_ID": cell["cell_id"]}
    if suite_name:
        provenance_env["JUNIPER_CASCOR_EXPERIMENT"] = suite_name
    env = {**os.environ, **provenance_env, **(service_env or {}), **(extra_env or {}), **(runtime_env or {})}

    # Grafana bridge: OPT-IN via environment, deliberately NOT a suite key.
    #
    # Two reasons, and the first is the load-bearing one. (1) A suite key would change the suite
    # file, and therefore every cell's `config_sha256`, between a bridged and an unbridged run of
    # the SAME scenario — destroying the comparability that repeat-measurement scenarios like PF-1
    # exist to provide. An env toggle leaves the YAML byte-identical. (2) The bridge is a
    # host-capability concern (it needs docker and the monitoring network) rather than a property
    # of the experiment; a suite that hard-declared it would simply fail on a host without them,
    # and `bridge_up` failing tears the whole run down.
    bridge = os.environ.get("JUNIPER_SUITE_GRAFANA_BRIDGE", "").strip().lower() in ("1", "true", "yes", "on")
    up_args = ["/bin/bash", str(launcher), "--up", f"--{app}", "--config", str(cell_yaml), "--experiment", cell["cell_id"]]
    if bridge:
        up_args.append("--grafana-bridge")
    # W5.6 (F-D6): the shared equities cache is a launcher flag, not a suite key, for the same reason as
    # the bridge -- it changes where juniper-data's fetches land, never the experiment or its cell id.
    if shared_equities_cache:
        up_args += ["--shared-equities-cache", shared_equities_cache]

    row = {"cell_id": cell["cell_id"], "name": cell["name"], "overrides": cell["overrides"], "config_sha256": hashlib.sha256(cell_yaml.read_bytes()).hexdigest(), "run_id": None, "outcome": "failed", "exit_code": None, "error": None, "thread_budget": dict(extra_env) if extra_env else None, "runtime_env": dict(runtime_env) if runtime_env else None, "service_env": dict(service_env) if service_env else None, "grafana_bridge": bridge, "shared_equities_cache": shared_equities_cache or None}
    up = subprocess.run(up_args, capture_output=True, text=True, timeout=max(timeout, 300), env=env)
    match = RUN_ID_BANNER.search(up.stdout + up.stderr)
    up_banner = match or RUN_ID_START_BANNER.search(up.stdout + up.stderr)
    row["stack_up_log"] = _keep_stack_log("up", _stack_transcript(up_args, up), up_banner.group(1) if up_banner else None, cell_yaml.parent)
    if up.returncode != 0 or not match:
        row["error"] = f"launcher --up failed (exit {up.returncode}): {(up.stderr or up.stdout)[-500:]}"
        row["wall_seconds"] = round(time.time() - started, 3)
        return row
    run_id = match.group(1)
    row["run_id"] = run_id
    run_dir = DEFAULT_RUN_ROOT / run_id
    try:
        try:
            drv_argv = [python_bin, str(driver), "--config", str(cell_yaml), "--run-dir", str(run_dir)]
            if stall_seconds is not None:
                drv_argv += ["--stall-seconds", str(stall_seconds)]
            if max_wall_seconds is not None:
                drv_argv += ["--max-wall-seconds", str(max_wall_seconds)]
            if dataset_create_timeout_seconds is not None:
                drv_argv += ["--dataset-create-timeout-seconds", str(dataset_create_timeout_seconds)]
            drv = subprocess.run(drv_argv, capture_output=True, text=True, timeout=timeout, env=env)
            row["exit_code"] = drv.returncode
        except subprocess.TimeoutExpired:
            row["exit_code"] = None
            row["outcome"] = "timed_out"
            row["error"] = f"driver exceeded per_run_timeout_seconds={timeout}"
            return row
        manifest_file = run_dir / "manifest.json"
        if manifest_file.exists():
            try:
                manifest = json.loads(manifest_file.read_text())
                row["outcome"] = manifest.get("outcome", "failed")
                # W0.3: carry the driver's per-phase record, so the console line and REPORT.md
                # can say WHICH phase a degraded cell lost without re-opening its manifest.
                if isinstance(manifest.get("phases"), dict):
                    row["phases"] = manifest["phases"]
            except (OSError, ValueError):
                row["outcome"] = "failed"
                row["error"] = "unreadable manifest.json"
        else:
            row["outcome"] = "failed"
            row["error"] = f"driver exit {drv.returncode} with no manifest: {(drv.stderr or drv.stdout)[-300:]}"
        row["metrics"] = _headline_metrics(run_dir)
        row["run_dir"] = str(run_dir)
    finally:
        down_args = ["/bin/bash", str(launcher), "--down", run_id]
        down = subprocess.run(down_args, capture_output=True, text=True, timeout=300, env=env)
        row["teardown_ok"] = down.returncode == 0
        row["stack_down_log"] = _keep_stack_log("down", _stack_transcript(down_args, down), run_id, cell_yaml.parent)
        row["wall_seconds"] = round(time.time() - started, 3)
    return row


def _gate_metrics(suite_dir: Path, cells: "list[dict]") -> "dict[str, dict]":
    """Per-cell WORK and SPEED, the perf lane's two ratified gate inputs (P2 item 1.4).

    ``aggregate.csv`` used to carry ``wall_seconds`` and nothing else -- and ``wall_seconds`` is
    DE-RATIFIED: it absorbs plot rendering and stack bring-up, and enabling the Grafana bridge alone
    moves it ~5%. A reader who opened the aggregate was analysing the wrong quantity with nothing
    flagging it. These columns put the right ones beside it.
    """
    # NOT wrapped in try/except ImportError. The first draft was, and when the import failed the
    # columns came out BLANK and REPORT.md said "work invariant: BROKEN -- step_count not measured"
    # -- indistinguishable from a genuinely broken suite. A missing sibling module is a packaging
    # bug and should say so loudly.
    from experiments import read_run_metrics as rrm

    out: "dict[str, dict]" = {}
    registry = _read_registry(suite_dir)
    for cell in cells:
        row = registry.get(cell["cell_id"], {})
        run_dir = row.get("run_dir")
        if not run_dir:
            continue
        metrics = rrm.read_run(Path(run_dir))
        metrics["workload_fingerprint"] = rrm.workload_fingerprint(suite_dir, cell["cell_id"])
        out[cell["cell_id"]] = metrics
    return out


def _run_comparison(tag: str, suite_dir: Path) -> str:
    """Render a baseline comparison for REPORT.md, never changing the suite's own exit code.

    REPORTING ONLY, and deliberately so. Wiring a comparator verdict to run_suite's exit status
    would silently make the run tier a gate -- and §6 of the P1 design records that as a SEPARATE
    Overtoad decision, still open. A failure here is information for a person, not a build outcome.
    """
    from experiments import compare_baseline as cb

    try:
        payload, host = cb._load_baseline(DEFAULT_RUN_ROOT, tag)
    except cb.CompareError as exc:
        return f"comparison could not run: {exc}"
    return cb.render(cb.compare(payload, host, [suite_dir]))


def aggregate(suite_dir: Path, suite: dict, cells: "list[dict]", comparison: "str | None" = None) -> int:
    """Write ``aggregate.csv`` + ``REPORT.md`` for the full expansion ``cells``; 0 when every cell is complete, else 1.

    It only READS: ``registry.jsonl`` (outcomes, errors, phases, the band results recorded when each cell
    ran), each cell's run dir (the gate inputs through ``_gate_metrics``, the headline columns through
    ``_row_metrics``) and, when asked, a baseline. It launches, appends and materialises nothing, which is
    what lets ``--reaggregate`` call it on a finished suite (APD-ML-002).
    """
    registry = _read_registry(suite_dir)
    # APD-ML-002: one headline read per row, from the run's stats.json while it is on disk (`_row_metrics`).
    row_metrics = {cell_id: _row_metrics(row) for cell_id, row in registry.items()}
    metric_keys = sorted({k for metrics in row_metrics.values() for k in metrics})
    override_keys = sorted({k for cell in cells for k in cell["overrides"]})
    gate = _gate_metrics(suite_dir, cells)
    csv_path = suite_dir / "aggregate.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        # step_count / mean_step_seconds sit next to wall_seconds deliberately: the de-ratified
        # metric stays for continuity, but it is no longer the only thing on offer.
        # W5.4: the `acceptance` column is LAST so every earlier column keeps its position (the
        # REPORT.md row prefix `| c000 | succeeded | 1000.0 | 50.000 |` is pinned by a test).
        # One word per cell: `pass`, or the misses `_acceptance_summary` prints; blank without bands.
        writer.writerow(["cell_id", "name", "run_id", "outcome", "exit_code", "wall_seconds", "step_count", "mean_step_seconds", *override_keys, *metric_keys, "acceptance"])
        for cell in cells:
            row = registry.get(cell["cell_id"], {})
            cell_gate = gate.get(cell["cell_id"], {})
            writer.writerow(
                [
                    cell["cell_id"],
                    cell["name"] or "",
                    row.get("run_id") or "",
                    row.get("outcome") or "not-run",
                    row.get("exit_code"),
                    row.get("wall_seconds"),
                    cell_gate.get("step_count", ""),
                    cell_gate.get("mean_step_seconds", ""),
                    *[cell["overrides"].get(k, "") for k in override_keys],
                    *[row_metrics.get(cell["cell_id"], {}).get(k, "") for k in metric_keys],
                    _acceptance_cell(row),
                ]
            )
    succeeded = [c for c in cells if registry.get(c["cell_id"], {}).get("outcome") == "succeeded"]
    # W0.3: counted on its own rather than folded into failed/other, so the summary says what
    # happened -- and never into `succeeded`, which is what the driver used to record (F-D1).
    degraded = [c for c in cells if registry.get(c["cell_id"], {}).get("outcome") == "degraded"]
    # W5.4 / R6: a `flagged` cell completed and missed a report-mode band. Counted on its own, never
    # in failed/other, and it does not move the exit code.
    flagged = [c for c in cells if registry.get(c["cell_id"], {}).get("outcome") == "flagged"]
    failed = [c for c in cells if registry.get(c["cell_id"], {}).get("outcome") not in (None, "succeeded", "degraded", "flagged")]
    banded = [c for c in cells if c.get("acceptance")]
    lines = [
        f"# Suite report — {suite['name']}",
        "",
        f"{suite.get('description', '')}".strip(),
        "",
        f"Cells: {len(cells)} total, {len(succeeded)} succeeded, " + (f"{len(flagged)} flagged, " if flagged else "") + f"{len(degraded)} degraded, {len(failed)} failed/other, {len(cells) - len(succeeded) - len(flagged) - len(degraded) - len(failed)} not run.",
        "",
        "| cell | outcome | step_count | mean step (ms) | wall (s) | " + " | ".join(override_keys + metric_keys + (["acceptance"] if banded else [])) + " |",
        "|---|---|---|---|---|" + "---|" * (len(override_keys) + len(metric_keys) + (1 if banded else 0)),
    ]
    for cell in cells:
        row = registry.get(cell["cell_id"], {})
        cell_gate = gate.get(cell["cell_id"], {})
        mean_step = cell_gate.get("mean_step_seconds")
        values = [str(cell["overrides"].get(k, "")) for k in override_keys] + [str(row_metrics.get(cell["cell_id"], {}).get(k, "")) for k in metric_keys]
        if banded:
            values.append(_acceptance_cell(row))
        lines.append(
            f"| {cell['cell_id']} | {row.get('outcome') or 'not-run'} | {cell_gate.get('step_count') or ''} | "
            f"{f'{mean_step * 1000:.3f}' if isinstance(mean_step, float) else ''} | {row.get('wall_seconds') or ''} | " + " | ".join(values) + " |"
        )
    if banded:
        lines += [
            "",
            "## Acceptance bands",
            "",
            "One row per band per cell (W5.4). `gate` misses make the cell `failed` and the suite exit non-zero; `report` misses make it `flagged` and leave the exit code alone (R6). `absent` means the cell produced no such headline metric; a NaN or infinite value is a `fail` of any band.",
            "",
            "| cell | metric | band | mode | value | result |",
            "|---|---|---|---|---|---|",
        ]
        for cell in banded:
            row = registry.get(cell["cell_id"], {})
            if not row:
                results = [{**band, "value": None, "result": "not-run"} for band in cell["acceptance"]]
            else:
                # A row written by this run carries its results; one from an older registry does not.
                results = row.get("acceptance") or evaluate_acceptance(cell["acceptance"], row_metrics.get(cell["cell_id"], {}))
            for item in results:
                lines.append(f"| {cell['cell_id']} | {item['metric']} | {_band_text(item)} | {item['mode']} | {'' if item['value'] is None else item['value']} | {item['result']} |")
    if degraded:
        lines += [
            "",
            "## Degraded cells",
            "",
            "These cells trained, but a phase their config enabled did not complete. They are not counted as succeeded, and the suite exits non-zero.",
            "",
        ]
        lines += [f"- {cell['cell_id']}: {_failed_phase_summary(registry.get(cell['cell_id'], {}).get('phases')) or 'no phase record in the registry row'}" for cell in degraded]

    counts = {g.get("step_count") for g in gate.values() if g.get("step_count") is not None}
    fingerprints = {g.get("workload_fingerprint") for g in gate.values() if g.get("workload_fingerprint")}
    # ASK `summarise`, do not re-derive. `len(counts) == 1` is the vacuous form ml#1776
    # removed from `summarise` -- it is True for one measured cell beside one unmeasured
    # one, so a half-measured suite printed HOLDS here long after the gate itself stopped
    # saying so. Re-deriving a predicate next to the function that owns it is how the two
    # drift apart with nothing failing.
    from experiments import read_run_metrics as _rrm

    _rows = [dict(g, run_id=cid) for cid, g in gate.items()]
    _summary = _rrm.summarise(_rows)
    if _rows and not _summary.get("work_countable", True):
        # `_rows and` is load-bearing. `summarise([])` reports work_countable False because
        # it saw no countable kind, and without this guard an EMPTY gate would print the
        # recurrence third state instead of the cascor-unmeasured one (#1685).
        #
        # Recurrence exposes no work counter; BROKEN would claim these cells disagreed
        # about something that was never counted.
        _work_state = "not countable"
        _work_detail = f"kind {_summary.get('kinds')} has no work counter"
    elif _summary.get("work_invariant"):
        _work_state = "HOLDS"
        _work_detail = f"step_count {sorted(int(c) for c in counts)}"
    else:
        _work_state = "BROKEN"
        _work_detail = f"step_count {sorted(int(c) for c in counts) if counts else 'not measured'}"
        if counts and len(counts) == 1:
            _work_detail += f" measured on {len(counts)} of {len(_rows)} cell(s)"
    lines += [
        "",
        "## Gate inputs",
        "",
        "**`wall_seconds` is DE-RATIFIED** — it absorbs plot rendering and stack bring-up, and enabling the",
        "Grafana bridge alone moves it ~5%. It is kept for continuity only. The gated quantity is",
        "**`step_count`** (work, compared exactly); **mean step duration** is reported and never gated,",
        "because this host's own drift floor is 13–20.5%.",
        "",
        f"- **work invariant**: {_work_state} — {_work_detail}",
        f"- **single workload**: {'yes' if len(fingerprints) == 1 else 'NO'} — fingerprint {sorted(f[:12] + '...' for f in fingerprints) if fingerprints else 'unknown'}",
    ]
    if _work_state == "BROKEN":
        lines.append("- These cells are **not repeats of each other**; a baseline must not be cut from them.")
    if _work_state == "not countable":
        # Say what WAS measured. "The gate does not apply" is only half an answer; the
        # third state exists because the run is still worth reporting.
        _epochs = sorted({str(g.get("n_epochs")) for g in gate.values() if g.get("n_epochs") is not None})
        _stopped = sorted({str(g.get("stopped_reason")) for g in gate.values() if g.get("stopped_reason")})
        _windows = sorted({str(g.get("n_windows")) for g in gate.values() if g.get("n_windows") is not None})
        lines.append(
            f"- **reported instead**: n_epochs {_epochs or 'unknown'}, stopped_reason {_stopped or 'unknown'}, "
            f"n_windows {_windows or 'unknown'} — these are INPUT size and readout type, not work done, "
            f"so they are reported and never gated."
        )
    if comparison is not None:
        lines += ["", "## Baseline comparison", "", "```text", comparison, "```", ""]
        lines.append("The suite's own exit code does NOT reflect this verdict — whether the run tier gates is a")
        lines.append("separate Overtoad decision (§6 of the P1 design). Read the verdict, or run `compare_baseline.py`.")
    (suite_dir / "REPORT.md").write_text("\n".join(lines) + "\n")
    # R6: `flagged` is complete -- the exit code counts it with `succeeded`.
    return 0 if len(succeeded) + len(flagged) == len(cells) else 1


def load_suite_manifest(suite_dir: Path) -> "tuple[dict, list[dict]]":
    """The ``suite`` block and the full cell expansion an existing suite dir recorded, for ``--reaggregate``.

    Read from ``SUITE_DIR/suite_manifest.json``, which every run of the suite rewrites before its first
    cell: it is what that run actually expanded, where re-expanding the suite YAML would give whatever
    the YAML says today. A cell keeps ``cell_id`` / ``name`` / ``overrides`` and its recorded bands (none
    before W5.4); a band is kept as recorded, so one naming a since-retired metric still renders.
    Anything that is not that shape is a ``SuiteError``.
    """
    manifest_file = suite_dir / "suite_manifest.json"
    try:
        manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise SuiteError(f"--reaggregate: cannot read {manifest_file}: {exc}") from exc
    suite = manifest.get("suite") if isinstance(manifest, dict) else None
    raw_cells = manifest.get("cells") if isinstance(manifest, dict) else None
    if not isinstance(suite, dict) or not suite.get("name"):
        raise SuiteError(f"--reaggregate: {manifest_file} has no suite block with a name")
    if not isinstance(raw_cells, list) or not raw_cells:
        raise SuiteError(f"--reaggregate: {manifest_file} records no cells")
    cells: "list[dict]" = []
    for position, raw in enumerate(raw_cells):
        overrides = raw.get("overrides") if isinstance(raw, dict) else None
        bands = (raw.get("acceptance") if isinstance(raw, dict) else None) or []
        if not isinstance(raw, dict) or not isinstance(raw.get("cell_id"), str) or not isinstance(overrides, dict):
            raise SuiteError(f"--reaggregate: {manifest_file} cells[{position}] is not a cell record (a string cell_id and an overrides mapping)")
        if not isinstance(bands, list) or not all(isinstance(band, dict) and isinstance(band.get("metric"), str) and band.get("mode") in ACCEPTANCE_MODES for band in bands):
            raise SuiteError(f"--reaggregate: {manifest_file} cells[{position}].acceptance is not a list of recorded bands")
        cells.append({"cell_id": raw["cell_id"], "index": raw.get("index", position), "name": raw.get("name"), "config_path": raw.get("config_path"), "overrides": overrides, "acceptance": bands})
    return suite, cells


def reaggregate(suite_dir: Path, compare_baseline: "str | None" = None) -> int:
    """APD-ML-002 ruling 3 (2026-10-26): re-render ``aggregate.csv`` + ``REPORT.md`` from disk, LAUNCHING NOTHING.

    The backfill for suites aggregated before a headline column existed -- every cascor suite until
    2026-10-26. The suite and its expansion come from ``load_suite_manifest``; ``aggregate`` reads the
    rest. Nothing is launched or materialised, and ``registry.jsonl``, ``index.jsonl`` and
    ``suite_manifest.json`` are not written: only the two rendered files change. The headline reaches
    them because ``aggregate`` re-reads each run's stats.json (``_row_metrics``).

    The registry rows' own ``metrics`` stay as recorded, deliberately. ``registry.jsonl`` is append-only,
    and ``read_run_metrics.read_suite`` reads EVERY line of it, so appending a re-derived copy of each row
    would count every cell twice in ``compare_baseline`` / ``make_baseline``; rewriting it in place could
    lose a row a still-running suite appends meanwhile. Outcomes and band results are likewise the ones
    recorded when each cell ran: this re-renders, it does not re-judge.

    ``--compare-baseline`` is honoured (it only reads). Returns ``aggregate``'s completeness code.
    """
    suite, cells = load_suite_manifest(suite_dir)
    for warning in pending_band_warnings(cells):
        print(f"[suite] warning: {warning}", file=sys.stderr)
    comparison = _run_comparison(compare_baseline, suite_dir) if compare_baseline else None
    return aggregate(suite_dir, suite, cells, comparison=comparison)


def _reaggregate_main(args: argparse.Namespace) -> int:
    """``main`` for ``--reaggregate``: refuse the execution flags, resolve SUITE_DIR, call ``reaggregate``.

    The refusal is the point, not tidiness: every one of those flags belongs to the path that launches
    cells, and ``--reaggregate`` must never reach it. Misuse exits 2, as everywhere else in this driver.
    """
    conflicting = [flag for flag, given in (("--suite", args.suite is not None), ("--dry-run", args.dry_run), ("--resume", args.resume is not None), ("--only", args.only is not None), ("--shared-equities-cache", args.shared_equities_cache is not None)) if given]
    if conflicting:
        print(f"suite error: --reaggregate launches nothing and reads the suite from SUITE_DIR/suite_manifest.json, so it takes no {' / '.join(conflicting)}", file=sys.stderr)
        return 2
    given = Path(args.reaggregate)
    by_id = DEFAULT_RUN_ROOT / "suites" / args.reaggregate
    suite_dir = given if given.is_dir() else by_id
    if not suite_dir.is_dir():
        print(f"suite error: --reaggregate {args.reaggregate}: no such suite dir (looked for {given} and {by_id})", file=sys.stderr)
        return 2
    try:
        rc = reaggregate(suite_dir, args.compare_baseline)
    except SuiteError as exc:
        print(f"suite error: {exc}", file=sys.stderr)
        return 2
    print(f"[suite] re-rendered {suite_dir}/aggregate.csv + REPORT.md from disk; launched nothing")
    return rc


def main(argv: "list[str] | None" = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    # Required for every mode but --reaggregate, which reads the suite from SUITE_DIR -- checked after parsing.
    parser.add_argument("--suite", type=Path, default=None, help="The suite YAML. Required, except with --reaggregate")
    parser.add_argument("--dry-run", action="store_true", help="Print the expanded cell list and every command; write nothing")
    parser.add_argument("--resume", metavar="SUITE_ID", default=None, help="Resume an existing suite dir, skipping only cells whose registry.jsonl outcome is already 'succeeded' (failed / degraded / stalled / timed_out cells re-run)")
    parser.add_argument("--only", nargs="*", default=None, metavar="CELL_ID", help="Execute only these cell ids")
    parser.add_argument(
        "--compare-baseline",
        metavar="TAG",
        default=None,
        help="After aggregating, compare against this Q-8 baseline and record the verdict in REPORT.md. "
        "REPORTING ONLY: the suite's exit code is unchanged by the verdict (whether the run tier gates is a separate Overtoad decision).",
    )
    parser.add_argument(
        "--shared-equities-cache",
        metavar="DIR",
        default=None,
        help="OPT-IN (W5.6, plan H-9): pass --shared-equities-cache DIR to every cell's --up, so the per-cell juniper-data instances "
        "share one equities cache that outlives the suite (absolute path; created if absent). Default: each cell's own RUN_DIR/equities-cache, "
        "a cold Yahoo / SEC fetch per cell. JUNIPER_EXP_SHARED_EQUITIES_CACHE=DIR in the environment is honoured the same way. "
        "Cell ids and config_sha256 are unchanged: the cache changes where fetches land, not the experiment.",
    )
    parser.add_argument(
        "--reaggregate",
        metavar="SUITE_DIR",
        default=None,
        help="Re-render SUITE_DIR's aggregate.csv + REPORT.md from what is already on disk -- its suite_manifest.json, registry.jsonl and each cell's run dir -- "
        "and LAUNCH NOTHING (APD-ML-002): the backfill for suites aggregated before a headline column existed. SUITE_DIR may also be a suite id under "
        "$JUNIPER_EXP_RUN_ROOT/suites. Takes no --suite and no execution flag (--dry-run / --resume / --only / --shared-equities-cache); "
        "--compare-baseline is honoured. Not --resume, which re-runs every cell that is not complete.",
    )
    args = parser.parse_args(argv)

    if args.reaggregate is not None:
        return _reaggregate_main(args)
    if args.suite is None:
        parser.error("--suite is required (or --reaggregate SUITE_DIR, to re-render a finished suite without launching anything)")

    # W5.6: resolve the shared cache from the flag or the launcher's own env knob HERE, so the registry row
    # and suite_manifest.json record what every --up was given either way, and a bad value refuses the
    # suite before anything is written or launched.
    shared_cache = (args.shared_equities_cache or os.environ.get("JUNIPER_EXP_SHARED_EQUITIES_CACHE", "")).strip() or None
    if shared_cache is not None and not os.path.isabs(shared_cache):
        print(f"suite error: --shared-equities-cache needs an absolute path (got {shared_cache!r}): the launcher's data leg starts from the run dir, so a relative path would be per-run again", file=sys.stderr)
        return 2

    try:
        doc = load_suite(args.suite)
        cells = expand_cells(doc, args.suite)
        # D5 (2026-09-11): the Q-6 launch gate lives HERE, not in load_suite — structural
        # validation must not need a cascor sibling, but launching must. Before --dry-run prints
        # and before any cell is materialised, so the refusal reaches the operator at exactly the
        # point it always did. Still fail-closed.
        check_cascor_parallel_floor(doc)
    except SuiteError as exc:
        print(f"suite error: {exc}", file=sys.stderr)
        return 2
    # APD-ML-002 ruling 2: a band on a metric nothing produces yet is legal, and says so before any launch.
    for warning in pending_band_warnings(cells):
        print(f"[suite] warning: {warning}", file=sys.stderr)

    suite = doc["suite"]
    execution = doc.get("execution") or {}
    outputs = doc.get("outputs") or {}
    timeout = float(execution.get("per_run_timeout_seconds", 3600))
    # None => omit the flag entirely, so the driver keeps owning its own default.
    stall_seconds = float(execution["stall_seconds"]) if execution.get("stall_seconds") is not None else None
    max_wall_seconds = float(execution["max_wall_seconds"]) if execution.get("max_wall_seconds") is not None else None
    # W1.5 (F-D5): the dataset-create budget, on the same omit-when-unset rule (load_suite validated it).
    dataset_create_timeout_seconds = float(execution["dataset_create_timeout_seconds"]) if execution.get("dataset_create_timeout_seconds") is not None else None
    continue_on_failure = bool(execution.get("continue_on_failure", True))
    launcher = Path(os.environ.get("JUNIPER_SUITE_LAUNCHER", str(DEFAULT_LAUNCHER)))
    driver = Path(os.environ.get("JUNIPER_SUITE_DRIVER", str(DEFAULT_DRIVER)))
    python_bin = os.environ.get("JUNIPER_SUITE_PYTHON", sys.executable)

    if args.resume:
        suite_id = args.resume
    else:
        suite_id = f"{suite['name']}-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"
    suite_dir = Path(outputs.get("suite_dir") or (DEFAULT_RUN_ROOT / "suites" / suite_id))

    if args.dry_run:
        print(f"suite {suite['name']} ({suite['app']}): {len(cells)} cells -> {suite_dir}")
        # W1.5: only the suite-level budget is known here -- a cell's own outputs.dataset_create_timeout_seconds
        # is read from its materialised YAML, which a dry run does not write.
        up_env = "".join(f"{key}={value} " for key, value in recurrence_data_timeout_env(suite["app"], {}, dataset_create_timeout_seconds).items())
        cache_flag = f" --shared-equities-cache {shared_cache}" if shared_cache else ""
        for cell in cells:
            print(f"  {cell['cell_id']}  config={Path(cell['config_path']).name}  overrides={json.dumps(cell['overrides'], sort_keys=True)}" + (f"  name={cell['name']}" if cell["name"] else "") + (f"  acceptance={json.dumps(cell['acceptance'], sort_keys=True)}" if cell.get("acceptance") else ""))
            print(f"    $ {up_env}{launcher} --up --{suite['app']} --config {suite_dir}/cells/{cell['cell_id']}/experiment.yaml --experiment {cell['cell_id']}{cache_flag}")
            stall_flag = f" --stall-seconds {stall_seconds}" if stall_seconds is not None else ""
            wall_flag = f" --max-wall-seconds {max_wall_seconds}" if max_wall_seconds is not None else ""
            dataset_flag = f" --dataset-create-timeout-seconds {dataset_create_timeout_seconds}" if dataset_create_timeout_seconds is not None else ""
            print(f"    $ {python_bin} {driver} --config …/experiment.yaml --run-dir <RUN_DIR>{stall_flag}{wall_flag}{dataset_flag} && {launcher} --down <RUN_ID>")
        return 0

    if args.resume and not suite_dir.is_dir():
        print(f"suite error: --resume {suite_id}: no such suite dir {suite_dir}", file=sys.stderr)
        return 2

    suite_dir.mkdir(parents=True, exist_ok=True)
    driver_module = _driver_module()
    # juniper-ml#2210: validation keeps each cell's normalised config, so the budget check below sums what
    # the driver will read without loading every cell (and repeating its config warnings) a second time.
    normalised: "dict[Path, dict]" = {}

    def _validate(path: Path) -> None:
        normalised[path] = driver_module.load_config(path)

    validate = None if driver_module is None else _validate
    registry_rows = _read_registry(suite_dir) if args.resume else {}
    selected = [c for c in cells if args.only is None or c["cell_id"] in args.only]
    if args.only is not None and len(selected) != len(args.only):
        missing = set(args.only) - {c["cell_id"] for c in selected}
        print(f"suite error: --only ids not in the expansion: {sorted(missing)}", file=sys.stderr)
        return 2

    (suite_dir / "suite_manifest.json").write_text(
        json.dumps({"schema": "juniper-experiment-suite/1", "suite_id": suite_id, "suite": suite, "execution": execution, "cells": [{k: c[k] for k in ("cell_id", "index", "name", "config_path", "overrides", "acceptance")} for c in cells], "suite_yaml_sha256": hashlib.sha256(args.suite.read_bytes()).hexdigest(), "shared_equities_cache": shared_cache}, indent=2, sort_keys=True)
        + "\n"
    )

    mode = execution.get("mode", "sequential")
    max_parallel = int(execution.get("max_parallel", 1)) if mode == "parallel" else 1
    budget = thread_budget_env(suite["app"], max_parallel) if mode == "parallel" else None

    runnable = []
    for cell in selected:
        prior = registry_rows.get(cell["cell_id"])
        if prior and prior.get("outcome") in COMPLETE_OUTCOMES:
            # `flagged` (W5.4) is complete: the cell ran to the end and a report-mode band missed.
            # Re-running it would measure the same thing again; the miss is in the registry row.
            print(f"[suite] {cell['cell_id']}: already {prior.get('outcome')} — skipped (resume)")
            continue
        runnable.append(cell)
    try:
        materialised = {cell["cell_id"]: materialise_cell(cell, suite, suite_dir, validate) for cell in runnable}
        # D2: resolve every cell's `runtime:` block BEFORE the first `--up`. A bad value must
        # refuse the suite rather than one cell, for the same reason D5 moved the cascor floor
        # check onto the execution path: a guard that fires after N cells have run has already
        # let N runs of unusable evidence onto disk. `execute_cell` deliberately never raises,
        # so this cannot live there.
        runtime_envs = {cell_id: runtime_block_env(yaml.safe_load(path.read_text()) or {}, suite["app"]) for cell_id, path in materialised.items()}
        # W1.5 (F-D5 / F-S9): the dataset budget each recurrence cell's driver will use, for --up.
        service_envs = {cell_id: recurrence_data_timeout_env(suite["app"], yaml.safe_load(path.read_text()) or {}, dataset_create_timeout_seconds) for cell_id, path in materialised.items()}
        # ...then, under a parallel budget, keep only the thread keys this SUITE actually asked
        # for. The override exists to make PF-3's per-cell width axis expressible, and that
        # argument reaches exactly as far as keys the suite names in its matrix/include. A value
        # merely INHERITED from a base config carries no such intent: `spiral-baseline.yaml` sets
        # `num_processes: 4`, so without this filter any parallel cascor suite built on it would
        # silently beat the H-11 split -- 4 cells x 4 processes on a 16-core host, 2x
        # oversubscribed, and invisible because `REPORT.md` prints neither budget.
        # `eval_metrics_enabled` is exempt: it is not a thread budget and H-11 has no opinion.
        if budget:
            for cell in runnable:
                named = _explicit_runtime_vars(cell["overrides"])
                runtime_envs[cell["cell_id"]] = {var: value for var, value in runtime_envs[cell["cell_id"]].items() if var not in _H11_CONTESTED_VARS or var in named}
        # juniper-ml#2210: the subprocess ceiling must clear every cell's worst-case driver budget, and,
        # like the runtime block, is checked before the first --up. Without the driver module there is
        # no normalised config to sum, so the skipped check is announced rather than passed.
        if driver_module is not None:
            configs = {cell_id: normalised[path] for cell_id, path in materialised.items()}
            check_per_run_timeout(timeout, driver_budgets(driver_module, configs, max_wall_seconds, dataset_create_timeout_seconds), declared="per_run_timeout_seconds" in execution)
        else:
            print("[suite] warning: the driver module did not import, so per_run_timeout_seconds was not checked against the cells' driver budgets (juniper-ml#2210)", file=sys.stderr)
    except SuiteError as exc:
        print(f"suite error: {exc}", file=sys.stderr)
        return 2
    except (OSError, yaml.YAMLError) as exc:
        # OSError is the realistic one -- the YAMLError branch is near-unreachable because
        # `materialise_cell` wrote these files with `yaml.safe_dump` moments ago, while an
        # unreadable path (permissions, a full or unmounted suite dir) is an ordinary failure
        # that would otherwise escape as a traceback from the suite's own validation phase.
        print(f"suite error: cannot read a materialised cell YAML: {exc}", file=sys.stderr)
        return 2

    def _record(cell: dict, row: dict) -> None:
        # W5.4: judge the row BEFORE it is written anywhere, so registry.jsonl, index.jsonl, the console
        # line and the exit code all see one outcome. The cell's bands are suite-level + its own row's.
        apply_acceptance(row, cell.get("acceptance") or [])
        row["suite_id"] = suite_id
        _append_jsonl(suite_dir / "registry.jsonl", row)
        _append_jsonl(DEFAULT_RUN_ROOT / "index.jsonl", {"suite_id": suite_id, "cell_id": cell["cell_id"], "run_id": row.get("run_id"), "outcome": row.get("outcome"), "run_dir": row.get("run_dir")})
        print(f"[suite] {cell['cell_id']}: {_outcome_line(row)}", flush=True)

    any_failed = False
    if mode == "parallel" and max_parallel > 1:
        # Wave 7.5: bounded worker pool. Port lockdirs serialise allocation; W-6 gives each
        # run its own snapshots dir; the H-11 budget env keeps N cells from thrashing the host.
        # Stop-on-failure = stop SUBMITTING after the first failure; running cells drain.
        stop = threading.Event()
        with ThreadPoolExecutor(max_workers=max_parallel) as pool:
            futures = {}
            for cell in runnable:
                if stop.is_set():
                    break
                print(f"[suite] {cell['cell_id']}: submitted ({json.dumps(cell['overrides'], sort_keys=True)})", flush=True)
                futures[pool.submit(execute_cell, cell, materialised[cell["cell_id"]], suite["app"], timeout, launcher, driver, python_bin, budget, stall_seconds, max_wall_seconds, suite["name"], runtime_envs[cell["cell_id"]], dataset_create_timeout_seconds=dataset_create_timeout_seconds, service_env=service_envs[cell["cell_id"]], shared_equities_cache=shared_cache)] = cell
            for future in as_completed(futures):
                cell = futures[future]
                row = future.result()
                _record(cell, row)
                if row["outcome"] not in COMPLETE_OUTCOMES:
                    any_failed = True
                    if not continue_on_failure:
                        stop.set()
    else:
        for cell in runnable:
            print(f"[suite] {cell['cell_id']}: running ({json.dumps(cell['overrides'], sort_keys=True)})", flush=True)
            row = execute_cell(cell, materialised[cell["cell_id"]], suite["app"], timeout, launcher, driver, python_bin, budget, stall_seconds, max_wall_seconds, suite["name"], runtime_envs[cell["cell_id"]], dataset_create_timeout_seconds=dataset_create_timeout_seconds, service_env=service_envs[cell["cell_id"]], shared_equities_cache=shared_cache)
            _record(cell, row)
            if row["outcome"] not in COMPLETE_OUTCOMES:
                any_failed = True
                if not continue_on_failure:
                    break

    comparison = _run_comparison(args.compare_baseline, suite_dir) if getattr(args, "compare_baseline", None) else None
    rc = aggregate(suite_dir, suite, cells, comparison=comparison)
    print(f"[suite] wrote {suite_dir}/aggregate.csv + REPORT.md")
    return 1 if (any_failed or rc) else 0


if __name__ == "__main__":
    sys.exit(main())
