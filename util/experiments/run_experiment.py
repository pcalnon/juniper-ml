#!/usr/bin/env python3
"""run_experiment.py -- single-run experiment driver (Wave 2.2 cascor + Wave 2.3 recurrence service paths).

Project: juniper-ml
Sub-Project: cascor + recurrence CLI test/validation/experimentation program
Application: experiment driver (util/experiments/)
Author: Paul Calnon
License: MIT License

Plan of record: ``notes/JUNIPER_2026-07-29_JUNIPER-ECOSYSTEM_CASCOR-RECURRENCE-CLI-TEST-VALIDATION-EXPERIMENTATION-PLAN.md``
(SS6.3 driver responsibilities, SS6.4 RUN_DIR layout, SS13.4 run manifest, SS10.6 test contract) plus the Wave-0
preflight evidence doc (finding F-1 binds the ``/metrics`` sampling to redirect-following GETs).

WHAT IT DOES (SS6.3, in order):

  1. loads + validates the experiment YAML (SS5.6 driver-enforced subset: unknown blocks/keys,
     ``schema_version``, the mandatory ``experiment.seed``, and the rule-6 infra-key rejection);
     resolves the app kind from the config shape (``training:`` => cascor, ``train:`` => recurrence);
  2. health-waits on the run's juniper-data and cascor services (bounded);
  3. pre-flights the dataset: ``GET /v1/generators`` must list ``dataset.generator`` with ``available: true``;
  4. drives the run: ``POST /v1/datasets`` on juniper-data (recording the content-addressed ``dataset_id``),
     then stages EVERY generator via ``POST /v1/training/dataset`` (G-6) and asserts the loaded shape
     afterwards -- spiral included since F-P4-1: the inline ``dataset`` source materialized cascor's
     in-process fallback (unit-radius, params ignored) instead of the configured juniper-data dataset,
     so every service spiral run terminated below_threshold with zero hidden units at chance accuracy;
     polls ``GET /v1/training/status`` to ``COMPLETED`` / ``FAILED`` under the Q-2 wall-clock
     budget (``outputs.max_wall_seconds``, default 3600) and stall detector (no ``current_epoch`` change for
     ``--stall-seconds``, default 120 -> ``outcome: "stalled"``, never a silent hang); on every poll samples
     the app's own loopback ``/metrics`` exposition (redirect-following, F-1) and appends the allowlisted
     family subset to ``artifacts/results/metrics_series.csv`` -- ``juniper_cascor_candidate_correlation``
     exists ONLY there (``/v1/metrics/history`` rows carry no correlation field);
  5. collects results into ``artifacts/results/``: ``metrics_final.json``, ``metrics_history.json``,
     ``topology.json``, ``decision_boundary.npz`` (2-D input only), and optionally ``POST /v1/snapshots``;
  6. writes the SS13.4 ``manifest.json`` (always -- also for stalled / timed-out / failed runs, so every
     run leaves evidence) and prints a one-screen summary.

Exit codes (SS6.3 item 8):
  0  success (run COMPLETED and the acceptance checks passed)
  1  run did not meet acceptance criteria (stalled, timed_out, interrupted, G-6 shape mismatch,
     an essential artifact could not be collected, or a recurrence run ended ``degraded`` -- train
     succeeded but an ENABLED predict / crossval / save_model phase failed)
  2  misuse / validation error (bad CLI, bad YAML, unknown/unavailable generator, 422 from the API)
  3  service unreachable (health-wait timeout or repeated connection failures)
  4  run reached FAILED / a 5xx from a service

The recurrence path (Wave 2.3, SS6.3 step 4 *recurrence* + SS5.5): ``POST /v1/train`` is
**synchronous** -- the response IS completion (``routers/training.py:37``), so there is no poll loop;
the Q-2 wall-clock budget is enforced as the request's socket timeout (a timeout -> ``timed_out``,
exit 1, distinct from connection failure). Health gate is ``/v1/health/ready``. The driver creates the
dataset on the run's juniper-data first (content-addressed ``dataset_id`` for the SS13.4 manifest) and
drives every phase by ``dataset_id`` ref (H-8: never a bare name). Optional ``POST /v1/predict``
(re-refs the dataset with ``predict.from_dataset_split``, default ``test``) and ``POST /v1/crossval``
(same LMU hyperparameters as the train block, so bench comparability holds -- SS10.4) follow; a
predict/crossval failure is recorded and the run continues to the manifest rather than dying
mid-evidence. Every phase leaves a record in the manifest's ``phases`` block (``ok``, ``failed``
with its ``error``, ``skipped`` when not enabled, ``not_reached``), and a run whose train succeeded
but whose ENABLED predict, crossval or save_model phase failed is ``outcome: "degraded"`` (exit 1),
never ``succeeded`` (W0.3, F-D1). ``outputs.save_model: true`` (G-18: service mode leaves no
model artifact) persists the model the run trained and scored (juniper-ml#2211): ``POST
/v1/model/snapshots`` with the train response's ``operation_id`` as ``expect_operation_id``, then a
copy of the service's ``<snapshots_dir>/<id>.npz`` (``recurrence_launch.snapshots_dir``, W1.10) to
``.../model.npz``, size-checked against the response. A 409 -- the service no longer holds this
run's model -- fails the phase, and nothing re-fits a substitute. Only a train response without an
``operation_id`` (juniper-recurrence 0.5.0) falls back to re-running the ``juniper-recurrence train``
CLI with ``--dataset <dataset_id>`` + the identical hyperparameter flags + ``--out .../model.npz`` --
that pre-0.6.0 CLI has no ``--params`` flag (``train --params`` / ``--params-file`` arrived with
juniper-recurrence#190 in 0.6.0, the release that also returns an ``operation_id``), so the
``dataset_id`` ref is the only faithful form.
That CLI is the one the launcher recorded for the served process (``ports.json``
``recurrence_launch.cli``, W1.9 / F-D4), with ``shutil.which`` on the driver's PATH only as the
fallback for a run dir that records none; and the re-run must resolve the served process's
interpreter and model version (rerun parity), or the phase fails without running it. The manifest's
``save_model`` block names the path that produced ``model.npz`` (``source``: ``snapshot`` or ``refit``).

Budgets and run identity (W1.5 of ``notes/JUNIPER_2026-10-03_JUNIPER-RECURRENCE_EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md``;
F-D5, F-S6, F-CON1, F-CON2): dataset creation has its own budget, separate from the wall budget --
``outputs.dataset_create_timeout_seconds`` (``--dataset-create-timeout-seconds``; default 120, the
value it had as a literal) bounds ``POST /v1/datasets`` on both paths, where a cold equities fetch
spends its time, while the wall budget bounds train, predict and crossval. Either one expiring is
``outcome: timed_out`` (exit 1). Neither cancels anything: the driver stops waiting and asks no
service to stop, and the recurrence fit in particular runs to its end and holds the service's
``train_lock`` until it does. ``POST /v1/train`` therefore sends ``X-Request-ID``, which the service
records as the fit's ``requested_by`` (a timed-out fit is findable in ``GET /v1/training/status``),
and the ``operation_id`` it returns goes back on predict as ``expect_operation_id``: a model another
caller trained or restored in between is refused with 409 instead of scored. A service that returns
no ``operation_id`` (juniper-recurrence 0.5.0 predates it) gets no ``expect_operation_id``, and the
manifest's ``operation`` block records that the predict scored an unverified model. ``save_model``
sends the same id on the snapshot save (juniper-ml#2211), so it persists this run's model or
nothing; without an id it re-fits instead, as above. These bounds add up phase after phase, and
``worst_case_budget`` is that sum for one config. ``run_suite.py`` refuses a suite whose
``per_run_timeout_seconds`` does not exceed it for every cell (juniper-ml#2210), because its subprocess
kill would land before the driver writes its manifest.

Plots (Wave 2.4, SS8.1): when ``outputs.plots`` requests them, the cascor path renders the SS8.1 set
client-side from the collected payloads via ``plots_cascor.py`` (lazily loaded -- the driver stays
importable without matplotlib): ``dataset`` (the fetched NPZ artifact; 2-feature generators only),
``decision_boundary`` (the collected grid + sample overlay), ``training_history`` (history rows with
hidden-unit-insertion markers), ``candidate_correlation`` (from the driver's own metrics_series.csv --
the sole source), and ``eval_metrics`` (the final evaluation's bars beside the in-loop ones, each labelled
with its split and n -- juniper-ml#2064). Structurally-unavailable data is a recorded
per-plot SKIP (exit 0); a render error / failed fetch / missing matplotlib on a requested plot is an
acceptance failure (exit 1). The recurrence set (SS8.2, Wave 2.5 -- closes G-5) renders the same way
via ``plots_recurrence.py``: ``dataset_overview`` / ``dt_histogram`` from the fetched 3-D NPZ
(``{X,y,dt,target_dt}_{split}``; ``y_reg_{split}`` preferred when present -- the equities regression
target), ``forecast_vs_truth`` / ``residuals`` from the predict response vs the predict split's
target, ``crossval_folds`` from the CrossValResponse folds, and ``metrics_table``; a disabled or
failed predict/crossval phase is a per-plot SKIP. There is deliberately no recurrence
training-history plot (TrainResponse carries no per-epoch series -- SS8.2 note).

Stats (Wave 2.6, SS8.3): every run also writes ``artifacts/results/stats.json`` + a human-readable
``summary.md`` via ``stats_summary.py`` (stdlib-only) -- identity / dataset-shape / outcome-timing
blocks from the manifest, the cascor candidate-correlation-per-round and step-duration p50/p95 stats
from the driver's own ``metrics_series.csv`` (the sole source; the duration quantiles are honestly
labeled per-poll means -- true per-step quantiles are not recoverable from a sum/count exposition),
the cascor eval scalars as cascor's labelled final evaluation beside the labelled in-loop values
(juniper-ml#2064), the recurrence train/CV/theta/readout block, and the degraded-mode notes. Written for every outcome;
a stats failure is recorded on the manifest (``stats_error``), never fatal. W5.5 (F-D8 of the equities
end-to-end plan) adds ``dataset.target_summary``: after the dataset phase the driver fetches the artifact
once (``GET /v1/datasets/<id>/artifact``, the body the plot set reads) and summarises every
``y_reg_<split>`` array per split (mean / population std / min / max / finite fraction, computed by the
stdlib ``stats_summary``); numpy is imported lazily for the decode, and a host without it, a failed fetch
or an unreadable artifact becomes a degraded-mode note, never a run failure.

Wave boundaries (SS14): the ``docs/REFERENCE.md`` operator section is Wave 2.7.

Dependencies: stdlib + PyYAML; numpy is imported lazily only to write ``decision_boundary.npz`` (with a
JSON fallback when absent). HTTP is stdlib ``urllib`` rather than ``requests`` -- lighter than the SS6.3
allowance and redirect-following by default, which is exactly what F-1 requires.

``util/`` is not pre-commit-lint-gated; ``tests/test_run_experiment.py`` is the gate.
"""

from __future__ import annotations

import argparse
import contextlib
import csv
import hashlib
import importlib.util
import json
import logging
import math
import os
import platform
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
import uuid
from urllib.parse import quote
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Tuple

try:
    import yaml
except ImportError as _exc:  # pragma: no cover - PyYAML is a declared driver dependency (SS6.3)
    raise SystemExit(f"run_experiment.py requires PyYAML: {_exc}")

# --------------------------------------------------------------------------- #
# constants / contract surface (imported by tests/test_run_experiment.py)
# --------------------------------------------------------------------------- #

SCHEMA_VERSION_MAX = 1

DEFAULT_POLL_INTERVAL = 5.0
DEFAULT_STALL_SECONDS = 120.0  # Q-2 ratified default
DEFAULT_MAX_WALL_SECONDS = 3600.0  # Q-2 ratified default (outputs.max_wall_seconds)
#: W1.5 (F-D5): the budget for ``POST /v1/datasets`` (outputs.dataset_create_timeout_seconds), kept
#: apart from the wall budget. 120 s is what dataset creation always had, as a literal.
DEFAULT_DATASET_CREATE_TIMEOUT_SECONDS = 120.0
DEFAULT_HEALTH_TIMEOUT = 90.0  # matches the launcher's JUNIPER_EXP_HEALTH_TIMEOUT default (F-8)
DEFAULT_HTTP_TIMEOUT = 10.0
DEFAULT_METRICS_HISTORY_COUNT = 1000
CONSECUTIVE_POLL_ERRORS_MAX = 3

# SS6.3: the allowlisted /metrics families sampled into metrics_series.csv each poll.
# The histogram contributes its _sum/_count exposition lines explicitly.
METRIC_FAMILIES: Tuple[str, ...] = (
    "juniper_cascor_candidate_correlation",
    "juniper_cascor_hidden_units_total",
    "juniper_cascor_training_loss",
    "juniper_cascor_training_accuracy_ratio",
    "juniper_cascor_training_step_duration_seconds_sum",
    "juniper_cascor_training_step_duration_seconds_count",
)

SERIES_CSV_COLUMNS: Tuple[str, ...] = ("ts_unix", "fsm_status", "current_epoch", "current_hidden_units", *METRIC_FAMILIES)

# SS5.6 driver-enforced YAML surface. ``training:`` selects the cascor path; ``train:`` (with
# optional ``crossval:``/``predict:``) selects the recurrence path (SS5.5).
TOP_LEVEL_BLOCKS = frozenset({"schema_version", "experiment", "service", "dataset", "training", "train", "crossval", "predict", "runtime", "outputs"})
EXPERIMENT_KEYS = frozenset({"name", "description", "seed"})
DATASET_KEYS_CASCOR = frozenset({"generator", "params", "persist", "tags", "ttl_seconds"})
DATASET_KEYS_RECURRENCE = frozenset({"generator", "split", "params", "persist", "tags", "ttl_seconds"})
# The NPZ partition names, which are what ``dataset.split`` and
# ``predict.from_dataset_split`` select. ``val`` was added 2026-09-05 with the third
# partition (juniper-data 0.13.0). Before it a recurrence run could read only train,
# test or full, so a caller wanting an in-loop split had to point at ``test`` -- and
# then report a number selected on the split it trained against.
#
# ``val``, not ``validation``: the artifact key is ``X_val`` and the config value that
# selects it has to match. ``validation`` stays REJECTED, and the two tests pinning
# that rejection are deliberate, not stale.
RECURRENCE_SPLITS = frozenset({"train", "val", "test", "full"})
TRAINING_KEYS = frozenset({"start_fresh", "epochs", "params"})
# SS5.5 train block: the LMU hyperparameters, forwarded verbatim to TrainRequest (rule 5 --
# ranges + the readout-conditional constraints are validated by the live pydantic model; a 422
# surfaces as exit 2 with the server's detail). ``alignment`` (juniper-recurrence#247) is the
# memory's input alignment, ``previous`` or ``current``; the service takes it from app 0.9.0, and
# an older one ignores it, which :func:`_train_alignment_mismatch` turns into exit 2.
TRAIN_KEYS_RECURRENCE = frozenset({"d", "theta", "ridge", "readout", "rff_features", "rff_gamma", "mlp_hidden", "mlp_weight_decay", "mlp_lr", "mlp_max_epochs", "mlp_patience", "alignment"})
CROSSVAL_KEYS = frozenset({"enabled", "n_folds", "scheme", "embargo", "min_train"})
PREDICT_KEYS = frozenset({"enabled", "from_dataset_split"})
# SS8.1 / SS8.2 plot names. The cascor set renders in Wave 2.4 (plots_cascor.py); the
# recurrence names are validated now and render in Wave 2.5.
CASCOR_PLOT_NAMES = frozenset({"dataset", "decision_boundary", "training_history", "candidate_correlation", "eval_metrics"})
RECURRENCE_PLOT_NAMES = frozenset({"dataset_overview", "dt_histogram", "forecast_vs_truth", "residuals", "crossval_folds", "metrics_table"})
RUNTIME_KEYS = frozenset({"num_processes", "blas_threads", "eval_metrics_enabled"})
OUTPUTS_KEYS = frozenset({"decision_boundary_resolution", "metrics_history_count", "plots", "snapshot_at_end", "max_wall_seconds", "dataset_create_timeout_seconds", "grafana_bridge", "save_model"})
# SS5.6 rule 6: infrastructure is launcher-owned; ``eval_metrics_enabled`` is process-env
# territory (``runtime:``), not a Settings field.
SERVICE_FORBIDDEN_KEYS = frozenset({"host", "port", "juniper_data_url", "eval_metrics_enabled"})

# G-6 staging aliases: juniper-data generator name -> cascor StageDatasetRequest.dataset_type
# Literal member (src/api/models/training.py StageDatasetRequest; the manager maps the
# plurals back and translates gaussian's n_samples to n_samples_per_class -- W-3,
# juniper-cascor#490). Generators outside this map (arc_agi, csv_import, the 3-D
# sequence family) are not cascade-correlation staging targets (plan SS10.3).
STAGEABLE_GENERATOR_ALIASES: Dict[str, str] = {
    "spiral": "spirals",
    "xor": "xor",
    "circles": "circles",
    "moon": "moons",
    "mnist": "mnist",
    "equities": "equities",
    "gaussian": "gaussian",
    "checkerboard": "checkerboard",
}

FSM_TERMINAL_OK = "COMPLETED"
FSM_TERMINAL_FAIL = "FAILED"
# Lifecycle states holding an ACTIVE training run, i.e. the ones a `stop` can clear.
# Deliberately NOT the whole "start is rejected" set: REPLAYING rejects every training
# command (exit is /replay/control) and INVESTIGATING needs /retrain or /resume, so a
# stop there fails and buries the real reason (juniper-cascor state_machine.py:21-52).
FSM_ACTIVE = frozenset({"STARTED", "PAUSED"})
PREEMPT_TIMEOUT_SECONDS = 120.0
PREEMPT_POLL_SECONDS = 2.0

# Drive outcomes that leave the service STILL TRAINING: the driver gave up on the run,
# the run did not give up on itself. `succeeded` / `failed` are already terminal service-side.
TERMINAL_UNSETTLED = frozenset({"stalled", "timed_out"})
#: Budget for the teardown-path stop, deliberately shorter than PREEMPT_TIMEOUT_SECONDS.
#: That one gates a run that has not started yet and can afford to wait; this one runs
#: AFTER the wall budget is already spent, and every second it takes is taken from the
#: margin the manifest write needs before run_suite's `per_run_timeout_seconds` kills the
#: subprocess -- and a kill there records `timed_out` with exit_code null and NO manifest
#: (the failure mode p4/e-c-cascor-noise-robustness.yaml:36-41 raised its timeout to avoid).
TEARDOWN_PREEMPT_TIMEOUT_SECONDS = 30.0
#: The bound on cascor's opt-in ``outputs.snapshot_at_end`` ``POST /v1/snapshots`` (:func:`collect_results`).
SNAPSHOT_AT_END_TIMEOUT_SECONDS = 120.0
#: The save_model re-fit path's two subprocess bounds: the model-version probe its parity check runs
#: (:func:`_probe_model_version`), then the ``juniper-recurrence train`` CLI (:func:`_save_model_rerun`).
#: Named, like the two above, so :func:`worst_case_budget` sums what the code enforces (juniper-ml#2210).
MODEL_VERSION_PROBE_TIMEOUT_SECONDS = 60.0
SAVE_MODEL_REFIT_TIMEOUT_SECONDS = 600.0

EXIT_SUCCESS = 0
EXIT_ACCEPTANCE = 1
EXIT_MISUSE = 2
EXIT_UNREACHABLE = 3
EXIT_RUN_FAILED = 4

MANIFEST_SCHEMA = "juniper-experiment-manifest/1"
DRIVER_WAVE = "2.6"

# W0.3 (F-D1): the recurrence manifest's per-phase record, ``phases``. Each phase is ``ok``,
# ``failed`` (with an ``error``), ``skipped`` (not enabled in the config, so never asked for) or
# ``not_reached`` (enabled, but the run ended before it). Adding the key does not bump
# MANIFEST_SCHEMA: no reader dispatches on the schema string, and the earlier additive changes
# (``teardown_preempt``, the ``metrics_scraped`` split) left it unchanged as well.
PHASE_STATUSES = frozenset({"ok", "failed", "skipped", "not_reached"})
#: The phases that run only after a successful train. One of these not ending ``ok`` while ENABLED
#: is what makes a recurrence run ``degraded`` -- see :func:`derive_recurrence_outcome`.
RECURRENCE_AUX_PHASES: Tuple[str, ...] = ("predict", "crossval", "save_model")
#: Written when a phase starts and overwritten when it finishes, so a phase cut short by an
#: interrupt or an uncaught exception is recorded as begun-and-failed rather than ``not_reached``.
PHASE_CUT_SHORT = "the phase started but did not finish (interrupted, or the run aborted mid-phase)"

# W1.9 (F-D4): the launcher's record of the recurrence leg it served -- ports.json
# ``recurrence_launch``, written by ``util/experiment_stack.bash`` ``recurrence_up``.
RECURRENCE_LAUNCH_KEY = "recurrence_launch"
#: The probe behind ``recurrence_launch.model_version``, byte-identical to the launcher's copy (a test
#: pins that): run without ``-s`` and from ``/``, because that is how the console script imports.
RECURRENCE_MODEL_VERSION_PROBE = 'from importlib.metadata import version; print(version("juniper-recurrence-model"))'
#: What the launcher accepts as a probe answer: one version-shaped token (its bash ``=~`` pattern).
_MODEL_VERSION_RE = re.compile(r"[A-Za-z0-9.+!_-]+")

# W1.5 (F-S6 / F-CON1 / F-CON2): operation identity on the recurrence path, against the API of
# juniper-recurrence#192. The service has one train_lock and one in-memory model for every caller.
#: Sent on ``POST /v1/train``. The service stores it verbatim as the fit's ``requested_by``, shows it
#: in the busy 409 it gives other callers, and reports it in ``GET /v1/training/status``.
REQUEST_ID_HEADER = "X-Request-ID"
#: The predict-body key carrying the train response's ``operation_id``. The service answers 409
#: instead of scoring when its in-memory model came from another operation. The snapshot save
#: carries it too, and answers 409 instead of writing (juniper-ml#2211).
EXPECT_OPERATION_ID_KEY = "expect_operation_id"
#: juniper-ml#2211: the route that persists the service's in-memory model (juniper-recurrence
#: ``routers/snapshots.py``). It writes ``<snapshots_dir>/<id>.npz`` and answers 201 with the
#: snapshot's ``id``, ``created``, ``size_bytes``, ``description`` and the serializer's ``meta``.
SNAPSHOT_ROUTE = "/v1/model/snapshots"
#: A snapshot id as the service mints and accepts it (its ``_ID_RE``). The driver builds a path from
#: the id the response carries, so anything else is refused rather than joined onto a directory.
_SNAPSHOT_ID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}")
#: Characters kept from the run id in the ``X-Request-ID`` value. A header value cannot carry CR or
#: LF, and ``http.client`` encodes it as latin-1, so anything else becomes ``_``.
_REQUEST_ID_UNSAFE = re.compile(r"[^A-Za-z0-9._-]")

# SS13.4 git-provenance repos, probed relative to the ecosystem root (best-effort).
MANIFEST_GIT_REPOS: Tuple[str, ...] = ("juniper-cascor", "juniper-recurrence", "juniper-data", "juniper-data-client", "juniper-deploy", "juniper-ml")
THREAD_ENV_VARS: Tuple[str, ...] = ("CASCOR_NUM_PROCESSES", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS")

LOGGER_NAME = "run_experiment"
log = logging.getLogger(LOGGER_NAME)


def _warn_epoch_budget_split(training_params: Dict[str, Any], config: Dict[str, Any]) -> None:
    """Flag ``max_epochs`` set without ``output_epochs`` -- they are NOT the same budget.

    The two keys mean different things on the two paths, and the difference is silent:

    * SERVICE -- ``TrainingParams.max_epochs`` is forwarded to ``fit()`` as the **initial**
      output-training pass budget only. Every later per-round pass reads
      ``self.output_epochs`` (``cascade_correlation.py:4591`` / ``:4768`` / ``:4820``), which falls
      back to ``_PROJECT_MODEL_OUTPUT_EPOCHS = 10000`` when the config leaves it unset
      (``:716``). The network source states it outright at ``:1876-1882``: *"The two therefore
      agree only while a caller leaves max_epochs unset"*.
    * DIRECT CLI -- ``_W11_TRAINING_KEY_MAP`` aliases ``max_epochs -> output_epochs``
      (``main.py:238-249``), so it bounds **every** output pass; an explicit ``output_epochs``
      wins over the alias (``main.py:291-292``).

    So a config carrying only ``max_epochs: N`` runs the CLI at N epochs per output pass and the
    service at N for the first pass and 10000 for every pass after it. On a run that grows 64-128
    units that is a several-fold per-pass asymmetry, and it makes the service arm both slower and
    better-trained than the config appears to ask for. It cost the wide-budget head-to-head
    campaign a rerun to notice (juniper-ml#1143 SS2.2).

    **CORRECTED 2026-09-02 -- smoke-scale runs DO surface it.** This docstring previously ended
    "at a 1-2 unit cap there is only the initial pass, so smoke-scale runs cannot surface it".
    That is wrong, and it is the kind of claim that stops the next reader from checking. A cap of
    N units yields the initial pass *plus one pass per added unit*, so even ``max_hidden_units: 2``
    has two non-initial passes. Measured on ``spiral-smoke.yaml`` at its NATIVE (2, 2) budget:
    ``output_epoch`` history rows reach epoch **10000** for both -- ``hidden_units=1`` maxing at
    10000, ``hidden_units=2`` spanning 1-10000. 10000 can only be the ``output_epochs`` fallback,
    because the candidate budget default is 400
    (cascor ``constants_candidates.py:130``).

    At PF-1's (10, 10) override the cost is a factor of ~125 in work:
    ``drive`` 65-126 s / ``step_count`` 4012 without the key, against 15.1 s / 32 with it
    (cascor#618, which sets both keys in ``spiral-smoke.yaml``).

    This WARNS rather than raises: a service-only run may legitimately want the split, and the
    canonical ``spiral-baseline.yaml`` ships that way. The warning is also recorded on the config
    so the manifest carries it into the run's evidence rather than living only in a log nobody
    re-reads.
    """
    if "max_epochs" in training_params and "output_epochs" not in training_params:
        note = (
            f"training.params.max_epochs={training_params['max_epochs']!r} is set without output_epochs: "
            "on the SERVICE this bounds only the INITIAL output pass (later passes fall back to the "
            "output_epochs default 10000), while the direct CLI aliases max_epochs onto EVERY output "
            "pass. Set BOTH to the same value for a like-for-like budget, or set output_epochs "
            "explicitly to confirm the split is intended (juniper-ml#1143 SS2.2)."
        )
        config.setdefault("validation_warnings", []).append(note)
        log.warning("config: %s", note)


#: cascor's only documented way past its section 6.1 refusal. Spelled out rather than
#: imported: juniper-ml does not depend on juniper-cascor, and a wrong guess here would
#: fail OPEN (no warning recorded) rather than loudly, so the name is pinned by a test.
CASCOR_ALLOW_MISSING_VALIDATION_SPLIT_ENV = "JUNIPER_CASCOR_ALLOW_MISSING_VALIDATION_SPLIT"

#: Values that mean "on" for that override, matching pydantic-settings' bool parsing.
_TRUTHY = frozenset({"1", "true", "t", "yes", "y", "on"})


def _warn_on_missing_validation_split_override(config: dict, env: Optional[Mapping[str, str]] = None) -> None:
    """Record a ``validation_warnings`` entry when the run may report a selected-on metric.

    cascor refuses an artifact without ``X_val`` (design section 6.1 rule 1) precisely so
    that the in-loop signal and the reported score cannot be the same rows.
    ``JUNIPER_CASCOR_ALLOW_MISSING_VALIDATION_SPLIT`` is the override that lets a run
    proceed anyway -- at which point early stopping reads ``X_test`` and the reported
    f1 / roc_auc are no longer held out.

    Section 6.1 rule 2 says such a run must be MARKED, not merely permitted. This is the
    marking: ``validation_warnings`` travels onto the manifest, and ``make_baseline.py``
    already refuses to bless a warned run without ``--accept-warnings``. Warning rather
    than raising is deliberate -- the override exists for a reason (a legacy artifact, a
    producer not yet released) and the harness is not the right place to overrule it.
    """
    source = os.environ if env is None else env
    raw = source.get(CASCOR_ALLOW_MISSING_VALIDATION_SPLIT_ENV)
    if raw is None or str(raw).strip().lower() not in _TRUTHY:
        return
    note = (
        f"{CASCOR_ALLOW_MISSING_VALIDATION_SPLIT_ENV}={raw!r} is set: cascor will accept an artifact with no "
        "X_val and early-stop on X_test instead, so this run's reported f1 / roc_auc are SELECTED-ON rather "
        "than held out. They are not comparable with a run made against a three-way artifact. Unset the "
        "override, or use a juniper-data >= 0.13.0 dataset, to get a held-out score (design section 6.1 rule 2)."
    )
    config.setdefault("validation_warnings", []).append(note)
    log.warning("config: %s", note)


class ConfigError(Exception):
    """Invalid CLI usage or experiment YAML -> exit 2."""


class ServiceUnreachable(Exception):
    """A required service could not be reached -> exit 3."""


class RequestTimeout(ServiceUnreachable):
    """An HTTP request hit its socket timeout.

    Subclass of :class:`ServiceUnreachable` so generic handlers keep working; the
    recurrence train call catches it FIRST -- there a timeout means the Q-2 wall-clock
    budget expired on the synchronous ``POST /v1/train`` (-> ``timed_out``, exit 1),
    not that the service is down.
    """


class DatasetCreateTimeout(RequestTimeout):
    """``POST /v1/datasets`` outlived the dataset-create budget (W1.5, F-D5).

    Raised by :func:`create_dataset`, with a message naming the budget and the knob that sets it.
    Both run paths catch it ahead of :class:`ServiceUnreachable` and record ``timed_out`` (exit 1),
    as the train call does for the wall budget: an expired budget is not an unreachable service.
    """


class RunFailed(Exception):
    """The run reached FAILED or a service answered 5xx -> exit 4."""


# --------------------------------------------------------------------------- #
# HTTP helpers (stdlib urllib; redirect-following GETs per F-1)
# --------------------------------------------------------------------------- #


#: Where to ask whether a run's metrics actually reached Prometheus. Overridable because the
#: experiment host and the compose stack do not always agree on the address.
PROMETHEUS_URL = os.environ.get("JUNIPER_EXP_PROMETHEUS_URL", "http://127.0.0.1:9090").rstrip("/")


def _metrics_scraped(run_dir: Path, run_id: str, bridge: bool) -> Dict[str, Any]:
    """Did this run's metrics actually reach Prometheus? Ask Prometheus, not the filesystem.

    The field this replaces was ``present: prometheus_target.json.is_file()`` — it asserted that a
    JSON file existed, under a key named ``metrics_scraped``. That could not fail: writing the
    target file is the same act that set the flag. It read as "metrics were scraped" and meant
    "we wrote a file", and on 2026-09-01 five bridged PF-1 runs all reported ``present: true``
    while Prometheus held **zero** series for any of them — the target was never discovered inside
    the ~20 s the service lived (file_sd refresh 15 s + scrape 15 s).

    So the two facts are now reported separately and named for what they are:

    ``target_file_written`` — the local act, still useful for debugging a bridge that did nothing.
    ``scrape_confirmed``    — a query against Prometheus for at least one sample carrying this
                              ``run_id``. Falsifiable: it is false exactly when no sample exists.

    Never raises, and never lets an unreachable Prometheus masquerade as a negative result:
    ``scrape_confirmed`` is ``None`` (not ``False``) when the question could not be asked, with the
    reason recorded. "We could not check" and "nothing was scraped" are different findings and must
    not collapse into the same value — that collapse is the defect this function exists to end.
    """
    target = run_dir / "artifacts" / "prometheus_target.json"
    out: Dict[str, Any] = {
        "grafana_bridge": bridge,
        "target_file": str(target),
        "target_file_written": target.is_file(),
        "scrape_confirmed": None,
        "series_found": None,
        "reason": None,
        "prometheus_url": PROMETHEUS_URL,
    }
    if not bridge:
        out["reason"] = "grafana bridge was OFF for this run; nothing was published to scrape"
        out["scrape_confirmed"] = False
        return out
    query = f'count({{__name__=~"juniper_.+", run_id="{run_id}"}})'
    try:
        code, payload = _http_json("GET", f"{PROMETHEUS_URL}/api/v1/query?query={quote(query)}", timeout=10.0)
    except Exception as exc:  # noqa: BLE001 - provenance must never break a run
        out["reason"] = f"could not reach Prometheus at {PROMETHEUS_URL}: {exc}"
        return out
    if code != 200 or not isinstance(payload, dict) or payload.get("status") != "success":
        out["reason"] = f"Prometheus query returned HTTP {code} / status {payload.get('status') if isinstance(payload, dict) else '?'}"
        return out
    result = _mapping(payload.get("data")).get("result") or []
    found = int(float(result[0]["value"][1])) if result else 0
    out["series_found"] = found
    out["scrape_confirmed"] = found > 0
    if found == 0:
        out["reason"] = "target file written but Prometheus holds no series for this run_id — discovery/scrape did not complete within the run's lifetime"
    return out


def _http_json(method: str, url: str, body: Optional[dict] = None, timeout: float = DEFAULT_HTTP_TIMEOUT, headers: Optional[Mapping[str, str]] = None) -> Tuple[int, Any]:
    """JSON request returning ``(status_code, parsed_body)``.

    Non-2xx responses are returned (not raised) so callers can branch on the
    code; connection-level failures raise :class:`ServiceUnreachable`. ``headers`` are
    added to ``Accept`` / ``Content-Type`` (W1.5: ``X-Request-ID`` on the recurrence train).
    """
    data = None
    request_headers = {"Accept": "application/json"}
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        request_headers["Content-Type"] = "application/json"
    if headers:
        request_headers.update(headers)
    req = urllib.request.Request(url, data=data, headers=request_headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:  # nosec B310 - loopback experiment services
            raw = resp.read().decode("utf-8", "replace")
            return resp.status, (json.loads(raw) if raw.strip() else None)
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", "replace")
        try:
            parsed: Any = json.loads(raw)
        except ValueError:
            parsed = {"detail": raw[:500]}
        return exc.code, parsed
    except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as exc:
        if isinstance(exc, TimeoutError) or isinstance(getattr(exc, "reason", None), TimeoutError):
            raise RequestTimeout(f"{method} {url}: timed out: {exc}") from exc
        raise ServiceUnreachable(f"{method} {url}: {exc}") from exc


def _http_text(url: str, timeout: float = DEFAULT_HTTP_TIMEOUT) -> str:
    """GET a text body (the Prometheus exposition). urllib follows the F-1 307 redirect by default."""
    req = urllib.request.Request(url, headers={"Accept": "text/plain"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:  # nosec B310 - loopback experiment services
            return resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        raise RunFailed(f"GET {url} -> HTTP {exc.code}") from exc
    except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as exc:
        raise ServiceUnreachable(f"GET {url}: {exc}") from exc


def _http_bytes(url: str, timeout: float = 60.0) -> bytes:
    """GET a binary body (the juniper-data NPZ artifact for the dataset plot)."""
    req = urllib.request.Request(url, headers={"Accept": "application/octet-stream"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:  # nosec B310 - loopback experiment services
            return resp.read()
    except urllib.error.HTTPError as exc:
        raise RunFailed(f"GET {url} -> HTTP {exc.code}") from exc
    except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as exc:
        raise ServiceUnreachable(f"GET {url}: {exc}") from exc


def _unwrap(payload: Any) -> Any:
    """Unwrap the cascor ``{"status", "data", "meta"}`` response envelope; pass raw bodies through."""
    if isinstance(payload, dict) and payload.get("status") in {"success", "error"} and "data" in payload:
        return payload["data"]
    return payload


def _detail(payload: Any) -> str:
    """Best-effort human detail from an error body (FastAPI ``detail`` or the envelope)."""
    if isinstance(payload, dict):
        for key in ("detail", "message", "error"):
            if payload.get(key):
                return str(payload[key])[:500]
    return str(payload)[:500]


# --------------------------------------------------------------------------- #
# Prometheus exposition parsing (the SS6.3 allowlist)
# --------------------------------------------------------------------------- #


def parse_metric_samples(text: str, families: Tuple[str, ...] = METRIC_FAMILIES) -> Dict[str, float]:
    """Extract the latest sample value per allowlisted family from a Prometheus text exposition.

    Handles both bare (``name value``) and labeled (``name{l="v"} value``) sample lines;
    comment/type lines are skipped. When a family exposes multiple series the last one wins
    (the cascor families in the allowlist are singleton gauges/counters in practice).
    """
    wanted = set(families)
    out: Dict[str, float] = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        brace = line.find("{")
        space = line.find(" ")
        if brace != -1 and (space == -1 or brace < space):
            name = line[:brace]
            close = line.rfind("}")
            if close == -1:
                continue
            rest = line[close + 1:].split()
        else:
            parts = line.split()
            if len(parts) < 2:
                continue
            name, rest = parts[0], parts[1:]
        if name not in wanted or not rest:
            continue
        try:
            value = float(rest[0])
        except ValueError:
            continue
        # Prometheus can emit NaN / ±Inf for empty gauges; accepting them poisons
        # correlation_per_round / step-duration stats and plot rendering. Skip non-finite.
        if not math.isfinite(value):
            continue
        out[name] = value
    return out


# --------------------------------------------------------------------------- #
# experiment YAML load + validation (SS5.6 driver-enforced subset)
# --------------------------------------------------------------------------- #


def _require_mapping(value: Any, where: str) -> Dict[str, Any]:
    if not isinstance(value, dict):
        raise ConfigError(f"{where} must be a mapping, got {type(value).__name__}")
    return value


def _mapping(value: Any) -> Dict[str, Any]:
    """Non-raising sibling of :func:`_require_mapping`, for BEST-EFFORT reads.

    Config blocks must raise -- a malformed experiment.yaml should stop the run. Provenance
    read back from Prometheus or from an installed dist's ``direct_url.json`` must not: it
    is annotation, and losing it is not worth failing a completed run over.

    Both forms it replaces are unsafe. ``x.get(k) or {}`` guards ABSENCE, not TYPE, so a
    truthy non-dict reaches the next ``.get`` and raises ``AttributeError``;
    ``x.get(k, {})`` substitutes only when the key is MISSING, so an explicit ``null``
    reaches it as ``None``.
    """
    return value if isinstance(value, dict) else {}


def _reject_unknown_keys(block: Dict[str, Any], allowed: frozenset, where: str) -> None:
    unknown = sorted(set(block) - allowed)
    if unknown:
        raise ConfigError(f"unknown key(s) in {where}: {', '.join(unknown)} (allowed: {', '.join(sorted(allowed))})")


def _is_positive_seconds(value: Any) -> bool:
    """A usable timeout: an int or float (never a bool), finite and above zero."""
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and value > 0


def _positive_seconds_arg(text: str) -> float:
    """argparse ``type=`` for a budget flag: a positive, finite number of seconds, else usage exit 2.

    ``socket.settimeout`` rejects a negative value with ``ValueError`` and treats zero as
    non-blocking, so either would surface mid-run as a crash or an instant timeout.
    """
    try:
        value = float(text)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"not a number of seconds: {text!r}") from exc
    if not _is_positive_seconds(value):
        raise argparse.ArgumentTypeError(f"must be a positive, finite number of seconds: {text!r}")
    return value


def _dataset_create_timeout(args: argparse.Namespace, config: Dict[str, Any]) -> float:
    """W1.5 (F-D5): the dataset-create budget -- ``--dataset-create-timeout-seconds`` > YAML
    ``outputs.dataset_create_timeout_seconds`` > :data:`DEFAULT_DATASET_CREATE_TIMEOUT_SECONDS`."""
    flag = getattr(args, "dataset_create_timeout_seconds", None)
    if flag is not None:
        return float(flag)
    return float(_mapping(config.get("outputs")).get("dataset_create_timeout_seconds", DEFAULT_DATASET_CREATE_TIMEOUT_SECONDS))


def worst_case_budget(config: Dict[str, Any], max_wall_seconds: Optional[float] = None, dataset_create_timeout_seconds: Optional[float] = None, health_timeout: float = DEFAULT_HEALTH_TIMEOUT) -> Dict[str, float]:
    """juniper-ml#2210: how long this driver can take on ``config`` before its manifest write, phase by phase.

    ``config`` is :func:`load_config`'s normalised config. The overrides are the
    ``--max-wall-seconds`` / ``--dataset-create-timeout-seconds`` / ``--health-timeout`` flags, with the
    precedence the run paths apply (flag > YAML > default). The phases run one after another, so their
    bounds add, and each term is the bound the driver puts on one of them:

    - ``health_wait``: :func:`wait_for_health` on juniper-data, then on the app;
    - ``dataset_create``: ``POST /v1/datasets`` (W1.5);
    - cascor: ``drive``, the poll loop's wall budget; ``teardown_preempt``, the settle a drive that ran out
      its budget gets before collect; ``snapshot_at_end`` when enabled;
    - recurrence: ``train``, then ``predict`` and ``crossval`` when enabled, each with a socket timeout of
      the WHOLE wall budget, not a share of one; ``save_model`` when enabled, which is one wall-bounded
      ``POST /v1/model/snapshots`` when the train returned an ``operation_id`` and otherwise the
      model-version probe plus the CLI re-fit. Which path runs is known only once the train has answered,
      so the term is the larger of the two.

    Not counted: the per-request timeouts on single quick calls (the generator preflight, the
    target-summary fetch, start, the stop request, the collect GETs, the Prometheus and git probes) and
    the local work after the last phase (plots, stats, the manifest). They take seconds: the
    2026-10-04 equities run (``reports/2026-10-04_recurrence-equities-cv-matrix/scenario-a-rerun/c001-manifest.json``)
    spent 1.7 s on plots and 22.6 s in total, 0.016 s of it in the health waits this sum books at 180 s.
    """
    max_wall = float(max_wall_seconds) if max_wall_seconds is not None else float(config["outputs"]["max_wall_seconds"])
    dataset = float(dataset_create_timeout_seconds) if dataset_create_timeout_seconds is not None else float(config["outputs"]["dataset_create_timeout_seconds"])
    terms: Dict[str, float] = {"health_wait": 2 * float(health_timeout), "dataset_create": dataset}
    if config["kind"] == "cascor":
        terms["drive"] = max_wall
        terms["teardown_preempt"] = TEARDOWN_PREEMPT_TIMEOUT_SECONDS
        if config["outputs"]["snapshot_at_end"]:
            terms["snapshot_at_end"] = SNAPSHOT_AT_END_TIMEOUT_SECONDS
        return terms
    terms["train"] = max_wall
    if config["predict"]["enabled"]:
        terms["predict"] = max_wall
    if config["crossval"]["enabled"]:
        terms["crossval"] = max_wall
    if config["outputs"]["save_model"]:
        terms["save_model"] = max(max_wall, MODEL_VERSION_PROBE_TIMEOUT_SECONDS + SAVE_MODEL_REFIT_TIMEOUT_SECONDS)
    return terms


def load_config(path: Path) -> Dict[str, Any]:
    """Load and validate the experiment YAML; return the normalised config dict.

    Enforces the SS5.6 rules the driver owns: unknown top-level blocks / unknown keys in
    driver-consumed blocks (rule 1), ``schema_version`` (rule 2), the mandatory
    ``experiment.seed`` (rule 3), and the rule-6 infra-key rejection. Value-range
    validation stays with the live pydantic models (rule 5) -- a 422 from the API
    surfaces as exit 2 with the server's detail.
    """
    try:
        raw_text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ConfigError(f"cannot read config {path}: {exc}") from exc
    try:
        cfg = yaml.safe_load(raw_text)
    except yaml.YAMLError as exc:
        raise ConfigError(f"config {path} is not valid YAML: {exc}") from exc
    cfg = _require_mapping(cfg, f"config {path}")

    unknown_blocks = sorted(set(cfg) - TOP_LEVEL_BLOCKS)
    if unknown_blocks:
        raise ConfigError(f"unknown top-level block(s): {', '.join(unknown_blocks)} (allowed: {', '.join(sorted(TOP_LEVEL_BLOCKS))})")

    version = cfg.get("schema_version")
    if not isinstance(version, int) or isinstance(version, bool) or not (1 <= version <= SCHEMA_VERSION_MAX):
        raise ConfigError(f"schema_version must be an integer in 1..{SCHEMA_VERSION_MAX}, got {version!r}")

    experiment = _require_mapping(cfg.get("experiment"), "experiment block") if "experiment" in cfg else None
    if experiment is None:
        raise ConfigError("missing required block: experiment")
    _reject_unknown_keys(experiment, EXPERIMENT_KEYS, "experiment")
    name = experiment.get("name")
    if not isinstance(name, str) or not name.strip():
        raise ConfigError("experiment.name must be a non-empty string")
    seed = experiment.get("seed")
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise ConfigError("experiment.seed is REQUIRED and must be an integer (SS5.6 rule 3: a seedless experiment is not reproducible by construction)")

    has_cascor = "training" in cfg
    has_recurrence = "train" in cfg
    if has_cascor and has_recurrence:
        raise ConfigError("config contains both 'training:' (cascor) and 'train:' (recurrence) -- exactly one app block is required")
    if not has_cascor and not has_recurrence:
        raise ConfigError("config contains neither 'training:' (cascor) nor 'train:' (recurrence) -- exactly one app block is required")
    kind = "cascor" if has_cascor else "recurrence"

    if "service" in cfg:
        service = _require_mapping(cfg["service"], "service block")
        forbidden = sorted(set(service) & SERVICE_FORBIDDEN_KEYS)
        if forbidden:
            raise ConfigError(
                f"service.{'/'.join(forbidden)} rejected (SS5.6 rule 6): host/port/juniper_data_url are launcher-owned; "
                "eval_metrics_enabled belongs in runtime: (process env), not service:"
            )

    if "runtime" in cfg:
        runtime = _require_mapping(cfg["runtime"], "runtime block")
        _reject_unknown_keys(runtime, RUNTIME_KEYS, "runtime")

    outputs_raw = _require_mapping(cfg.get("outputs", {}) or {}, "outputs block")
    _reject_unknown_keys(outputs_raw, OUTPUTS_KEYS, "outputs")
    max_wall = outputs_raw.get("max_wall_seconds", DEFAULT_MAX_WALL_SECONDS)
    if not isinstance(max_wall, (int, float)) or isinstance(max_wall, bool) or max_wall <= 0:
        raise ConfigError(f"outputs.max_wall_seconds must be a positive number, got {max_wall!r}")
    # W1.5 (F-D5): the dataset-create budget. Finite as well as positive: a YAML `.inf` would reach
    # the socket as an infinite timeout, which is no budget at all.
    dataset_budget = outputs_raw.get("dataset_create_timeout_seconds", DEFAULT_DATASET_CREATE_TIMEOUT_SECONDS)
    if not _is_positive_seconds(dataset_budget):
        raise ConfigError(f"outputs.dataset_create_timeout_seconds must be a positive, finite number of seconds, got {dataset_budget!r}")
    history_count = outputs_raw.get("metrics_history_count", DEFAULT_METRICS_HISTORY_COUNT)
    if not isinstance(history_count, int) or isinstance(history_count, bool) or history_count < 1:
        raise ConfigError(f"outputs.metrics_history_count must be a positive integer, got {history_count!r}")
    plots = outputs_raw.get("plots", [])
    if not isinstance(plots, list):
        raise ConfigError(f"outputs.plots must be a list, got {type(plots).__name__}")
    allowed_plots = CASCOR_PLOT_NAMES if kind == "cascor" else RECURRENCE_PLOT_NAMES
    bad_plots = [str(name) for name in plots if name not in allowed_plots]
    if bad_plots:
        raise ConfigError(f"unknown plot name(s) for the {kind} path: {', '.join(bad_plots)} (allowed: {', '.join(sorted(allowed_plots))})")
    outputs = {
        "decision_boundary_resolution": outputs_raw.get("decision_boundary_resolution"),
        "metrics_history_count": history_count,
        "plots": plots,
        "snapshot_at_end": bool(outputs_raw.get("snapshot_at_end", False)),
        "max_wall_seconds": float(max_wall),
        "dataset_create_timeout_seconds": float(dataset_budget),
        "grafana_bridge": bool(outputs_raw.get("grafana_bridge", False)),
        "save_model": bool(outputs_raw.get("save_model", False)),
    }

    config: Dict[str, Any] = {
        "kind": kind,
        "experiment": {"name": name.strip(), "description": experiment.get("description"), "seed": seed},
        "outputs": outputs,
        "raw": cfg,
    }
    if kind == "recurrence":
        dataset = _require_mapping(cfg.get("dataset"), "dataset block") if "dataset" in cfg else None
        if dataset is None:
            raise ConfigError("missing required block for the recurrence path: dataset")
        _reject_unknown_keys(dataset, DATASET_KEYS_RECURRENCE, "dataset")
        generator = dataset.get("generator")
        if not isinstance(generator, str) or not generator.strip():
            raise ConfigError("dataset.generator must be a non-empty string")
        params = dict(_require_mapping(dataset.get("params", {}) or {}, "dataset.params"))
        params.setdefault("seed", seed)
        split = dataset.get("split", "train")
        if split not in RECURRENCE_SPLITS:
            raise ConfigError(f"dataset.split must be one of {sorted(RECURRENCE_SPLITS)}, got {split!r}")
        tags = dataset.get("tags")
        if tags is None:
            tags = ["experiment", name.strip()]
        if not isinstance(tags, list):
            raise ConfigError(f"dataset.tags must be a list, got {type(tags).__name__}")
        config["dataset"] = {
            "generator": generator.strip(),
            "params": params,
            "persist": bool(dataset.get("persist", True)),
            "tags": tags,
            "ttl_seconds": dataset.get("ttl_seconds"),
            "split": split,
        }

        train_block = _require_mapping(cfg.get("train", {}) or {}, "train block")
        _reject_unknown_keys(train_block, TRAIN_KEYS_RECURRENCE, "train")
        config["train"] = dict(train_block)

        crossval_raw = _require_mapping(cfg.get("crossval", {}) or {}, "crossval block")
        _reject_unknown_keys(crossval_raw, CROSSVAL_KEYS, "crossval")
        crossval_enabled = bool(crossval_raw.get("enabled", True)) if "crossval" in cfg else False
        if crossval_enabled:
            n_folds = crossval_raw.get("n_folds")
            if not isinstance(n_folds, int) or isinstance(n_folds, bool) or n_folds < 2:
                raise ConfigError(f"crossval.n_folds must be an integer >= 2 when crossval is enabled, got {n_folds!r}")
        config["crossval"] = {
            "enabled": crossval_enabled,
            "n_folds": crossval_raw.get("n_folds"),
            "scheme": crossval_raw.get("scheme", "expanding"),
            # None = the config omitted it, and the request omits it too, so the service's default
            # applies: 0 on recurrence <= 0.7.0, one look-back from 0.8.0 (plan W5.2). A config that
            # names a value (the E-G sweep) still sends it.
            "embargo": crossval_raw.get("embargo"),
            "min_train": crossval_raw.get("min_train"),
        }

        predict_raw = _require_mapping(cfg.get("predict", {}) or {}, "predict block")
        _reject_unknown_keys(predict_raw, PREDICT_KEYS, "predict")
        predict_split = predict_raw.get("from_dataset_split", "test")
        if predict_split not in RECURRENCE_SPLITS:
            raise ConfigError(f"predict.from_dataset_split must be one of {sorted(RECURRENCE_SPLITS)}, got {predict_split!r}")
        config["predict"] = {
            "enabled": bool(predict_raw.get("enabled", True)) if "predict" in cfg else False,
            "from_dataset_split": predict_split,
        }
        return config

    dataset = _require_mapping(cfg.get("dataset"), "dataset block") if "dataset" in cfg else None
    if dataset is None:
        raise ConfigError("missing required block for the cascor path: dataset")
    _reject_unknown_keys(dataset, DATASET_KEYS_CASCOR, "dataset")
    generator = dataset.get("generator")
    if not isinstance(generator, str) or not generator.strip():
        raise ConfigError("dataset.generator must be a non-empty string")
    params = _require_mapping(dataset.get("params", {}) or {}, "dataset.params")
    params = dict(params)
    # SS13.4 seed derivation rule: dataset.params.seed defaults to experiment.seed
    # (generate_dataset_id is deterministic only when params['seed'] is set).
    params.setdefault("seed", seed)
    tags = dataset.get("tags")
    if tags is None:
        tags = ["experiment", name.strip()]  # H-8: run-scoped tags by default
    if not isinstance(tags, list):
        raise ConfigError(f"dataset.tags must be a list, got {type(tags).__name__}")
    config["dataset"] = {
        "generator": generator.strip(),
        "params": params,
        "persist": bool(dataset.get("persist", True)),
        "tags": tags,
        "ttl_seconds": dataset.get("ttl_seconds"),
    }

    training = _require_mapping(cfg.get("training", {}) or {}, "training block")
    _reject_unknown_keys(training, TRAINING_KEYS, "training")
    training_params = _require_mapping(training.get("params", {}) or {}, "training.params")
    _warn_epoch_budget_split(training_params, config)
    # Section 6.1 rule 2's marking obligation. Only the cascor path: the refusal this
    # override defeats lives in juniper-cascor, and the recurrence path drives a
    # different service.
    _warn_on_missing_validation_split_override(config)
    config["training"] = {
        # Experiment runs default to a clean-launch start (SS6.3 drives start with
        # start_fresh: true); YAML may opt out for continual-training experiments.
        "start_fresh": bool(training.get("start_fresh", True)),
        "epochs": training.get("epochs"),
        "params": dict(training_params),
    }
    return config


# --------------------------------------------------------------------------- #
# endpoint resolution (RUN_DIR/ports.json is the launcher's contract, SS6.4)
# --------------------------------------------------------------------------- #


def resolve_endpoints(run_dir: Path, data_url_arg: Optional[str], app_url_arg: Optional[str], kind: str = "cascor") -> Tuple[str, str, Dict[str, Any]]:
    """Resolve the juniper-data and target-app base URLs (CLI override > ports.json).

    ``kind`` selects which ports.json entry names the app: ``cascor`` or ``recurrence``.
    """
    ports: Dict[str, Any] = {}
    ports_file = run_dir / "ports.json"
    if ports_file.is_file():
        try:
            ports = json.loads(ports_file.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise ConfigError(f"cannot parse {ports_file}: {exc}") from exc
        if not isinstance(ports, dict):
            raise ConfigError(f"{ports_file} must contain a JSON object")

    app_key = "cascor" if kind == "cascor" else "recurrence"
    data_url = data_url_arg or ports.get("data_url") or (f"http://127.0.0.1:{ports['data']}" if ports.get("data") else None)
    app_url = app_url_arg or (f"http://127.0.0.1:{ports[app_key]}" if ports.get(app_key) else None)
    if not data_url:
        raise ConfigError(f"cannot resolve the juniper-data URL: pass --data-url or provide {ports_file} with a 'data'/'data_url' entry")
    if not app_url:
        raise ConfigError(f"cannot resolve the {app_key} URL: pass --{app_key}-url or provide {ports_file} with a '{app_key}' entry")
    return str(data_url).rstrip("/"), str(app_url).rstrip("/"), ports


# --------------------------------------------------------------------------- #
# service interaction phases
# --------------------------------------------------------------------------- #


def wait_for_health(base_url: str, path: str, timeout: float, interval: float = 2.0) -> float:
    """Poll ``base_url``+``path`` until 200 or ``timeout``; return the wait in seconds."""
    started = time.monotonic()
    deadline = started + max(timeout, 0.0)
    last_err = "no attempt made"
    while True:
        try:
            code, _ = _http_json("GET", f"{base_url}{path}", timeout=min(DEFAULT_HTTP_TIMEOUT, max(timeout, 0.1)))
            if code == 200:
                return time.monotonic() - started
            last_err = f"HTTP {code}"
        except ServiceUnreachable as exc:
            last_err = str(exc)
        if time.monotonic() >= deadline:
            raise ServiceUnreachable(f"{base_url}{path} not healthy after {timeout:.1f}s (last: {last_err})")
        time.sleep(min(interval, 0.25 if timeout < 5 else interval))


def preflight_generator(data_url: str, generator: str) -> Dict[str, Any]:
    """SS5.6 rule 4: the generator must exist AND report ``available: true`` before the run starts."""
    code, payload = _http_json("GET", f"{data_url}/v1/generators")
    if code != 200:
        raise RunFailed(f"GET /v1/generators -> HTTP {code}: {_detail(payload)}")
    entries = payload if isinstance(payload, list) else []
    by_name = {entry.get("name"): entry for entry in entries if isinstance(entry, dict)}
    entry = by_name.get(generator)
    if entry is None:
        known = ", ".join(sorted(k for k in by_name if isinstance(k, str)))
        raise ConfigError(f"dataset.generator '{generator}' is not registered on the run's juniper-data (known: {known})")
    if not entry.get("available", False):
        # Consume the hint rather than pointing at the response we are already holding. W-4 put
        # `install_hint` on GeneratorInfo precisely so a caller could say what to install; the
        # driver was still telling an operator to go and make the same call by hand.
        #
        # Absent is normal, not an error: juniper-data returns None for the thirteen numpy-only
        # synthetics (they declare no hook), and a juniper-data older than the field returns no
        # key at all — as of 2026-08-26 the newest RELEASE (v0.11.0) predates it, so on a
        # released deployment this always falls back. The pointer stays as that fallback.
        hint = entry.get("install_hint")
        remedy = hint.strip() if isinstance(hint, str) and hint.strip() else "see GET /v1/generators for the install hint"
        raise ConfigError(f"dataset.generator '{generator}' is registered but unavailable on this host (missing optional dependency): {remedy}")
    return entry


def create_dataset(data_url: str, dataset_cfg: Dict[str, Any], timeout: float = DEFAULT_DATASET_CREATE_TIMEOUT_SECONDS) -> Dict[str, Any]:
    """``POST /v1/datasets`` on the run's juniper-data; returns the CreateDatasetResponse body.

    ``timeout`` is the dataset-create budget (W1.5, F-D5), the request's socket timeout. Running
    past it raises :class:`DatasetCreateTimeout`, which names the knob. The driver only stops
    waiting: juniper-data is not asked to stop generating.
    """
    body: Dict[str, Any] = {
        "generator": dataset_cfg["generator"],
        "params": dataset_cfg["params"],
        "persist": dataset_cfg["persist"],
        "tags": dataset_cfg["tags"],
    }
    if dataset_cfg.get("ttl_seconds") is not None:
        body["ttl_seconds"] = dataset_cfg["ttl_seconds"]
    try:
        code, payload = _http_json("POST", f"{data_url}/v1/datasets", body=body, timeout=timeout)
    except RequestTimeout as exc:
        raise DatasetCreateTimeout(
            f"POST /v1/datasets ({dataset_cfg['generator']}) did not answer within the {timeout:g}s dataset-create budget; "
            f"raise outputs.dataset_create_timeout_seconds or pass --dataset-create-timeout-seconds (default {DEFAULT_DATASET_CREATE_TIMEOUT_SECONDS:g}s). "
            f"The driver stopped waiting; juniper-data was not asked to stop: {exc}"
        ) from exc
    if code in (200, 201) and isinstance(payload, dict) and payload.get("dataset_id"):
        return payload
    if code in (400, 422, 501):
        raise ConfigError(f"POST /v1/datasets rejected ({code}): {_detail(payload)}")
    raise RunFailed(f"POST /v1/datasets -> HTTP {code}: {_detail(payload)}")


def stage_dataset(cascor_url: str, dataset_cfg: Dict[str, Any]) -> Dict[str, Any]:
    """G-6: stage the dataset via ``POST /v1/training/dataset`` (applied at the next start; spiral included since F-P4-1)."""
    generator = dataset_cfg["generator"]
    alias = STAGEABLE_GENERATOR_ALIASES.get(generator)
    if alias is None:
        raise ConfigError(
            f"generator '{generator}' is not in cascor's staged dataset_type Literal "
            f"(stageable: {', '.join(sorted(STAGEABLE_GENERATOR_ALIASES))}); arc_agi/csv_import and the 3-D sequence generators are not cascade-correlation staging targets (plan SS10.3)"
        )
    body = {"dataset_type": alias, "params": dataset_cfg["params"]}
    code, payload = _http_json("POST", f"{cascor_url}/v1/training/dataset", body=body)
    if code == 422:
        raise ConfigError(f"POST /v1/training/dataset rejected (422): {_detail(payload)}")
    if code != 200:
        raise RunFailed(f"POST /v1/training/dataset -> HTTP {code}: {_detail(payload)}")
    return _unwrap(payload) or {}


def _training_fsm(cascor_url: str) -> str:
    """Current lifecycle status name, uppercased; ``""`` when unreadable."""
    try:
        _code, payload = _http_json("GET", f"{cascor_url}/v1/training/status")
    except (ServiceUnreachable, RunFailed):
        return ""
    data = _unwrap(payload)
    if not isinstance(data, dict):
        return ""
    return str((_mapping(data.get("state_machine")).get("status")) or "").upper()


def preempt_training(cascor_url: str, timeout: float = PREEMPT_TIMEOUT_SECONDS, label: str = "retrying start") -> bool:
    """``POST /v1/training/stop`` an active run, then wait for it to leave that state.

    Returns True when the lifecycle is startable again, False otherwise. Never raises:
    a failed preemption falls back to surfacing the original 409.

    ``label`` names what the caller does next, because the two callers do different things
    and the log line is read as evidence: the 409-on-start path retries the start, the
    teardown path settles the service so collect reads a final network.
    """
    code, payload = _http_json("POST", f"{cascor_url}/v1/training/stop", body={}, timeout=60.0)
    if code != 200:
        log.error("POST /v1/training/stop -> HTTP %s: %s", code, _detail(payload))
        return False
    deadline = time.time() + timeout
    while time.time() < deadline:
        fsm = _training_fsm(cascor_url)
        if fsm and fsm not in FSM_ACTIVE:
            log.info("preempted the in-flight session -- lifecycle is %s, %s", fsm, label)
            return True
        time.sleep(PREEMPT_POLL_SECONDS)
    log.error("in-flight session did not leave %s within %.0fs of the stop", "/".join(sorted(FSM_ACTIVE)), timeout)
    return False


def start_training(cascor_url: str, config: Dict[str, Any]) -> Dict[str, Any]:
    """``POST /v1/training/start`` against the staged (pending) dataset config.

    F-P4-1: every generator — spiral included — is staged via ``stage_dataset``
    before this call. The old spiral-only inline ``dataset`` source made cascor
    materialize its in-process fallback spiral (unit-radius, params silently
    ignored) instead of the configured juniper-data dataset, which pinned
    candidate correlation at ~2.7e-4 and terminated every service spiral run
    below_threshold with zero hidden units.

    A 409 gets ONE preemption attempt, and only from an active state.
    ``start_fresh: true`` does not stop a live run — the lifecycle lock is held, so
    the 409 is raised before ``start_fresh`` is ever consulted. After a driver-side
    stall/budget abort the service keeps training, and the naive re-run then dies on
    ``HTTP 409: Training already in progress`` (observed across the R-5 campaign,
    worked around with an ad-hoc attach-poller).

    The discrimination matters: ``routes/training.py:117`` wraps EVERY start failure
    as 409, including "Training data not provided". Preempting on that would paper
    over a real staging bug, so the decision is made on the lifecycle state, not the
    message text. Only ``STARTED`` / ``PAUSED`` are stoppable: ``REPLAYING`` rejects
    every training command (exit is ``/replay/control``) and ``INVESTIGATING`` needs
    ``/retrain`` or ``/resume`` — issuing a stop in either would fail and then mask
    the real reason.
    """
    training = config["training"]
    body: Dict[str, Any] = {"start_fresh": training["start_fresh"]}
    if training.get("epochs") is not None:
        body["epochs"] = training["epochs"]
    if training.get("params"):
        body["params"] = training["params"]
    code, payload = _http_json("POST", f"{cascor_url}/v1/training/start", body=body, timeout=60.0)
    if code == 409:
        fsm = _training_fsm(cascor_url)
        if fsm in FSM_ACTIVE:
            log.warning("POST /v1/training/start -> 409 with lifecycle %s: %s -- preempting", fsm, _detail(payload))
            if preempt_training(cascor_url):
                code, payload = _http_json("POST", f"{cascor_url}/v1/training/start", body=body, timeout=60.0)
        else:
            log.error("POST /v1/training/start -> 409 with lifecycle %r -- not an active run, not preempting", fsm)
    if code == 422:
        raise ConfigError(f"POST /v1/training/start rejected (422 -- TrainingParams is extra='forbid'): {_detail(payload)}")
    if code != 200:
        raise RunFailed(f"POST /v1/training/start -> HTTP {code}: {_detail(payload)}")
    return _unwrap(payload) or {}


# --------------------------------------------------------------------------- #
# the drive loop (Q-2: wall-clock budget + stall detector; F-1 metrics sampling)
# --------------------------------------------------------------------------- #


def drive_training(
    cascor_url: str,
    series_path: Path,
    poll_interval: float,
    stall_seconds: float,
    max_wall_seconds: float,
) -> Tuple[str, Dict[str, Any], Dict[str, Any]]:
    """Poll ``/v1/training/status`` to a terminal state; sample ``/metrics`` each poll.

    Returns ``(outcome, last_status_data, loop_stats)`` with outcome one of
    ``succeeded`` / ``failed`` / ``stalled`` / ``timed_out``.
    """
    started = time.monotonic()
    deadline = started + max_wall_seconds
    last_epoch: Optional[int] = None
    last_progress = started
    consecutive_errors = 0
    polls = 0
    sampling_errors = 0
    sampling_error_logged = False
    last_data: Dict[str, Any] = {}

    series_path.parent.mkdir(parents=True, exist_ok=True)
    with series_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(SERIES_CSV_COLUMNS)
        while True:
            try:
                code, payload = _http_json("GET", f"{cascor_url}/v1/training/status")
                consecutive_errors = 0
            except ServiceUnreachable:
                consecutive_errors += 1
                if consecutive_errors >= CONSECUTIVE_POLL_ERRORS_MAX:
                    raise
                time.sleep(poll_interval)
                continue
            if code >= 500:
                raise RunFailed(f"GET /v1/training/status -> HTTP {code}: {_detail(payload)}")
            data = _unwrap(payload)
            if isinstance(data, dict):
                last_data = data
            polls += 1

            # `or {}` guards absence, not type: a truthy non-dict here reaches `.get` and
            # raises mid-poll, killing a LIVE run instead of recording an outcome for it.
            # An unreadable status leaves fsm "" -- never terminal -- so the run ends at its
            # wall-clock budget as `timed_out`, which is a result rather than a traceback.
            fsm = str((_mapping(last_data.get("state_machine")).get("status")) or "").upper()
            monitor = _mapping(last_data.get("monitor"))
            epoch = monitor.get("current_epoch")
            hidden = monitor.get("current_hidden_units")

            samples: Dict[str, float] = {}
            try:
                samples = parse_metric_samples(_http_text(f"{cascor_url}/metrics"))
            except (ServiceUnreachable, RunFailed) as exc:
                sampling_errors += 1
                if not sampling_error_logged:
                    log.warning("metrics sampling degraded (%s) -- continuing; is JUNIPER_CASCOR_METRICS_ENABLED=true? (G-3)", exc)
                    sampling_error_logged = True
            writer.writerow([f"{time.time():.3f}", fsm, epoch, hidden, *[samples.get(fam, "") for fam in METRIC_FAMILIES]])
            handle.flush()

            if fsm == FSM_TERMINAL_OK:
                outcome = "succeeded"
                break
            if fsm == FSM_TERMINAL_FAIL:
                outcome = "failed"
                break
            now = time.monotonic()
            if isinstance(epoch, int) and epoch != last_epoch:
                last_epoch = epoch
                last_progress = now
            elif now - last_progress > stall_seconds:
                log.error("no current_epoch progress for %.1fs (stall threshold %.1fs) -- outcome: stalled (Q-2)", now - last_progress, stall_seconds)
                outcome = "stalled"
                break
            if now >= deadline:
                log.error("wall-clock budget %.1fs exhausted -- outcome: timed_out (Q-2)", max_wall_seconds)
                outcome = "timed_out"
                break
            time.sleep(poll_interval)

    stats = {
        "polls": polls,
        "metrics_sampling_errors": sampling_errors,
        "final_epoch": last_epoch,
        "wall_seconds": round(time.monotonic() - started, 3),
    }
    return outcome, last_data, stats


# --------------------------------------------------------------------------- #
# result collection (SS6.3 step 5 -> artifacts/results/)
# --------------------------------------------------------------------------- #


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8")


def _write_boundary(path_base: Path, boundary: Dict[str, Any]) -> Path:
    """Persist the decision-boundary payload as ``.npz`` (numpy lazily imported; JSON fallback)."""
    try:
        import numpy as np  # noqa: PLC0415 - lazy: the only numpy-touching artifact (SS6.3 deps note)
    except ImportError:
        json_path = path_base.with_suffix(".json")
        _write_json(json_path, boundary)
        log.warning("numpy unavailable -- wrote %s instead of .npz", json_path.name)
        return json_path
    arrays: Dict[str, Any] = {}
    scalars: Dict[str, Any] = {}
    for key, value in boundary.items():
        if isinstance(value, (list, tuple)):
            try:
                arrays[key] = np.asarray(value)
                continue
            except (ValueError, TypeError):
                pass
        scalars[key] = value
    npz_path = path_base.with_suffix(".npz")
    npz_path.parent.mkdir(parents=True, exist_ok=True)
    if scalars:
        arrays["_scalars_json"] = np.frombuffer(json.dumps(scalars, default=str).encode("utf-8"), dtype=np.uint8)
    with npz_path.open("wb") as handle:
        np.savez_compressed(handle, **arrays)
    return npz_path


def collect_results(cascor_url: str, config: Dict[str, Any], results_dir: Path, run_label: str) -> Tuple[List[Path], List[Dict[str, str]], Dict[str, Any]]:
    """Fetch the SS6.3 step-5 result payloads. Essential failures are flagged; the rest degrade."""
    outputs = config["outputs"]
    artifacts: List[Path] = []
    errors: List[Dict[str, str]] = []
    extras: Dict[str, Any] = {}

    def _fetch(label: str, url: str, essential: bool) -> Optional[Any]:
        try:
            code, payload = _http_json("GET", url, timeout=60.0)
        except ServiceUnreachable as exc:
            errors.append({"artifact": label, "essential": str(essential).lower(), "error": str(exc)})
            return None
        if code != 200:
            errors.append({"artifact": label, "essential": str(essential).lower(), "error": f"HTTP {code}: {_detail(payload)}"})
            return None
        return _unwrap(payload)

    metrics_final = _fetch("metrics_final", f"{cascor_url}/v1/metrics", essential=True)
    if metrics_final is not None:
        path = results_dir / "metrics_final.json"
        _write_json(path, metrics_final)
        artifacts.append(path)
        extras["metrics_final"] = metrics_final

    history = _fetch("metrics_history", f"{cascor_url}/v1/metrics/history?count={outputs['metrics_history_count']}", essential=True)
    if history is not None:
        path = results_dir / "metrics_history.json"
        _write_json(path, history)
        artifacts.append(path)
        extras["metrics_history"] = history

    topology = _fetch("topology", f"{cascor_url}/v1/network/topology", essential=False)
    if topology is not None:
        path = results_dir / "topology.json"
        _write_json(path, topology)
        artifacts.append(path)

    network_info = _fetch("network_info", f"{cascor_url}/v1/network", essential=False)
    if isinstance(network_info, dict):
        extras["network_info"] = network_info
        if network_info.get("input_size") == 2:
            resolution = outputs.get("decision_boundary_resolution")
            query = f"?resolution={resolution}" if resolution else ""
            boundary = _fetch("decision_boundary", f"{cascor_url}/v1/decision-boundary{query}", essential=False)
            if isinstance(boundary, dict):
                artifacts.append(_write_boundary(results_dir / "decision_boundary", boundary))
                extras["decision_boundary"] = boundary

    if outputs.get("snapshot_at_end"):
        try:
            code, payload = _http_json("POST", f"{cascor_url}/v1/snapshots", body={"description": f"experiment {run_label}"}, timeout=SNAPSHOT_AT_END_TIMEOUT_SECONDS)
            if code == 200:
                extras["snapshot"] = _unwrap(payload)
            else:
                errors.append({"artifact": "snapshot", "essential": "false", "error": f"HTTP {code}: {_detail(payload)}"})
        except ServiceUnreachable as exc:
            errors.append({"artifact": "snapshot", "essential": "false", "error": str(exc)})

    return artifacts, errors, extras


def _load_sibling(filename: str):
    """Load a sibling helper module by file path -- deterministic under both the package
    import (tests: ``util/`` on sys.path) and path-invocation (``python util/experiments/run_experiment.py``)."""
    spec = importlib.util.spec_from_file_location(f"juniper_experiments_{Path(filename).stem}", Path(__file__).with_name(filename))
    if spec is None or spec.loader is None:  # pragma: no cover - the modules ship beside this file
        raise ImportError(f"cannot locate {filename}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _load_plots_module(filename: str = "plots_cascor.py"):
    """Plot-module loader -- kept as its OWN seam (not folded into ``_load_sibling`` call
    sites) so tests can stub matplotlib-absence here without affecting the stdlib-only
    SS8.3 stats loader; an ImportError unambiguously means matplotlib (or numpy) is
    unavailable."""
    return _load_sibling(filename)


def _read_series_rows(series_path: Path) -> List[Dict[str, str]]:
    """Parse the driver's own metrics_series.csv into DictReader rows (missing/unreadable -> [])."""
    try:
        with series_path.open("r", encoding="utf-8", newline="") as handle:
            return list(csv.DictReader(handle))
    except OSError:
        return []


#: W5.5: the artifact keys that carry a regression target, one per split (``y_reg_train`` ...).
TARGET_KEY_PREFIX = "y_reg_"


def _regression_target_summary(data_url: str, dataset_response: Mapping[str, Any]) -> Dict[str, Any]:
    """W5.5 (F-D8): the two ``build_stats`` inputs for the per-split regression target summary.

    Fetches the run's dataset artifact (``GET /v1/datasets/<id>/artifact``, the same body the plot
    set reads) and summarises every ``y_reg_<split>`` array through the stdlib
    ``stats_summary.regression_target_summary``. numpy is imported lazily, so the driver stays
    importable without it. Returns ``{"target_summary": <dict | None>, "target_summary_error": <str | None>}``:

    * no ``dataset_id`` (the create phase did not run, or failed): ``None`` / ``None`` -- there is no
      dataset to describe, and the failed phase is already on the manifest;
    * an artifact without ``y_reg_*`` keys (every classification generator): ``None`` / ``None``;
    * numpy missing, the fetch failing, or an unreadable body: ``None`` plus the reason, which
      ``build_stats`` surfaces as a degraded-mode note.

    The summary is evidence about the data; losing it must never cost the run, so nothing here raises.
    """
    dataset_id = dataset_response.get("dataset_id") if isinstance(dataset_response, Mapping) else None
    if not dataset_id:
        return {"target_summary": None, "target_summary_error": None}
    try:
        import io

        import numpy as np
    except ImportError as exc:
        return {"target_summary": None, "target_summary_error": f"numpy unavailable: {exc}"}
    try:
        raw = _http_bytes(f"{data_url}/v1/datasets/{dataset_id}/artifact")
        with np.load(io.BytesIO(raw), allow_pickle=False) as bundle:
            targets = {key[len(TARGET_KEY_PREFIX) :]: np.asarray(bundle[key], dtype=float).ravel().tolist() for key in bundle.files if key.startswith(TARGET_KEY_PREFIX)}
    except Exception as exc:  # noqa: BLE001 - evidence about the data, never a run failure
        return {"target_summary": None, "target_summary_error": f"{type(exc).__name__}: {exc}"}
    if not targets:
        return {"target_summary": None, "target_summary_error": None}
    return {"target_summary": _load_sibling("stats_summary.py").regression_target_summary(targets), "target_summary_error": None}


def _emit_stats(manifest: Dict[str, Any], results_dir: Path, run_dir: Path, artifacts: List[Path], kind: str, **stats_inputs: Any) -> None:
    """SS8.3 (Wave 2.6): build + write ``stats.json`` / ``summary.md`` beside the results and
    fold them into the manifest's artifact list. Stats are stdlib-only and deterministic, so
    a failure here is a code bug -- it is recorded on the manifest (``stats_error``) and
    logged loudly, but never costs the manifest write itself."""
    try:
        stats_mod = _load_sibling("stats_summary.py")
        stats = stats_mod.build_stats(manifest, kind=kind, **stats_inputs)
        stats_path = results_dir / "stats.json"
        _write_json(stats_path, stats)
        artifacts.append(stats_path)
        summary_path = results_dir / "summary.md"
        summary_path.parent.mkdir(parents=True, exist_ok=True)
        summary_path.write_text(stats_mod.render_summary_md(stats), encoding="utf-8")
        artifacts.append(summary_path)
        manifest["stats_error"] = None
    except Exception as exc:  # noqa: BLE001 - stats must never cost the manifest
        log.error("stats/summary rendering failed: %s", exc)
        manifest["stats_error"] = str(exc)
    manifest["artifacts"] = _relative_artifacts(run_dir, artifacts)


def _render_cascor_plots(
    config: Dict[str, Any],
    plots_dir: Path,
    series_path: Path,
    extras: Dict[str, Any],
    dataset_response: Dict[str, Any],
    data_url: str,
    title: str,
) -> Tuple[Dict[str, Any], List[str], List[Path]]:
    """Render the requested SS8.1 plots client-side from already-collected payloads.

    Returns ``(record, acceptance_errors, written_paths)``. A plot whose data is
    structurally unavailable (non-2-D input, eval metrics disabled, degraded sampling)
    is a recorded SKIP, not a failure; a render exception, a failed payload fetch, or
    missing matplotlib on a REQUESTED plot is an acceptance error.
    """
    requested = [str(name) for name in config["outputs"]["plots"]]
    record: Dict[str, Any] = {"requested": requested, "rendered": [], "skipped": []}
    errors: List[str] = []
    written: List[Path] = []
    if not requested:
        return record, errors, written
    try:
        plots = _load_plots_module()
    except ImportError as exc:
        record["skipped"] = [{"name": name, "reason": "matplotlib unavailable"} for name in requested]
        errors.append(f"plots requested but matplotlib is unavailable: {exc}")
        return record, errors, written

    meta = dataset_response.get("meta") if isinstance(dataset_response.get("meta"), dict) else {}
    npz_data: Optional[Dict[str, Any]] = None

    def _skip(name: str, reason: str) -> None:
        record["skipped"].append({"name": name, "reason": reason})
        log.warning("plot %s skipped: %s", name, reason)

    def _done(name: str, path: Path) -> None:
        record["rendered"].append(name)
        written.append(path)
        log.info("plot rendered: %s", path.name)

    def _fetch_npz() -> Optional[Dict[str, Any]]:
        raw = _http_bytes(f"{data_url}/v1/datasets/{dataset_response.get('dataset_id')}/artifact")
        return plots.load_npz_bytes(raw)

    for name in requested:
        try:
            if name == "dataset":
                if meta.get("n_features") != 2:
                    _skip(name, f"not applicable: n_features={meta.get('n_features')} (2-feature generators only)")
                    continue
                if npz_data is None:
                    npz_data = _fetch_npz()
                _done(name, plots.render_dataset(npz_data, title, plots_dir / "dataset.png"))
            elif name == "decision_boundary":
                boundary = extras.get("decision_boundary")
                if not isinstance(boundary, dict):
                    _skip(name, "decision-boundary payload unavailable (non-2-D input, or collection failed)")
                    continue
                if npz_data is None and meta.get("n_features") == 2:
                    try:
                        npz_data = _fetch_npz()
                    except (ServiceUnreachable, RunFailed) as exc:
                        log.warning("boundary overlay dataset fetch failed (%s) -- plotting the grid only", exc)
                _done(name, plots.render_decision_boundary(boundary, npz_data, title, plots_dir / "decision_boundary.png"))
            elif name == "training_history":
                rows = extras.get("metrics_history")
                if not isinstance(rows, list) or not rows:
                    _skip(name, "metrics history unavailable or empty")
                    continue
                _done(name, plots.render_training_history(rows, title, plots_dir / "training_history.png"))
            elif name == "candidate_correlation":
                if not series_path.is_file():
                    _skip(name, "metrics_series.csv missing")
                    continue
                with series_path.open("r", encoding="utf-8", newline="") as handle:
                    series_rows = list(csv.DictReader(handle))
                _done(name, plots.render_candidate_correlation(series_rows, title, plots_dir / "candidate_correlation.png"))
            elif name == "eval_metrics":
                metrics_final = extras.get("metrics_final")
                if not isinstance(metrics_final, dict):
                    _skip(name, "metrics_final unavailable")
                    continue
                # juniper-ml#2064: the labelled blocks stats.json carries, from the one derivation in stats_summary.
                eval_blocks = _load_sibling("stats_summary.py").cascor_eval_blocks(metrics_final)
                _done(name, plots.render_eval_metrics(eval_blocks, title, plots_dir / "eval_metrics.png"))
            else:  # pragma: no cover - load_config validates plot-name membership
                _skip(name, "unknown plot name")
        except ValueError as exc:
            # The renderer's no-renderable-data contract: an applicability skip, never a run failure.
            _skip(name, str(exc))
        except (ServiceUnreachable, RunFailed) as exc:
            _skip(name, f"payload fetch failed: {exc}")
            errors.append(f"plot {name}: {exc}")
        except Exception as exc:  # noqa: BLE001 - a render bug must not kill the run's evidence
            _skip(name, f"render error: {exc}")
            errors.append(f"plot {name} render error: {exc}")
    return record, errors, written


def _render_recurrence_plots(
    config: Dict[str, Any],
    plots_dir: Path,
    dataset_response: Dict[str, Any],
    data_url: str,
    train_summary: Optional[Dict[str, Any]],
    predict_payload: Optional[Dict[str, Any]],
    crossval_payload: Optional[Dict[str, Any]],
    title: str,
) -> Tuple[Dict[str, Any], List[str], List[Path]]:
    """Render the requested SS8.2 recurrence plots (Wave 2.5, closes G-5).

    Same contract as :func:`_render_cascor_plots`: structurally-unavailable data (a
    disabled/failed predict or crossval phase, a non-Delta-t artifact) is a recorded
    SKIP; a render exception, failed artifact fetch, or missing matplotlib on a
    REQUESTED plot is an acceptance error.
    """
    requested = [str(name) for name in config["outputs"]["plots"]]
    record: Dict[str, Any] = {"requested": requested, "rendered": [], "skipped": []}
    errors: List[str] = []
    written: List[Path] = []
    if not requested:
        return record, errors, written
    try:
        plots = _load_plots_module("plots_recurrence.py")
    except ImportError as exc:
        record["skipped"] = [{"name": name, "reason": "matplotlib unavailable"} for name in requested]
        errors.append(f"plots requested but matplotlib is unavailable: {exc}")
        return record, errors, written

    dataset_split = config["dataset"]["split"]
    predict_split = config["predict"]["from_dataset_split"]
    npz_data: Optional[Dict[str, Any]] = None

    def _skip(name: str, reason: str) -> None:
        record["skipped"].append({"name": name, "reason": reason})
        log.warning("plot %s skipped: %s", name, reason)

    def _done(name: str, path: Path) -> None:
        record["rendered"].append(name)
        written.append(path)
        log.info("plot rendered: %s", path.name)

    def _npz() -> Dict[str, Any]:
        nonlocal npz_data
        if npz_data is None:
            raw = _http_bytes(f"{data_url}/v1/datasets/{dataset_response.get('dataset_id')}/artifact")
            npz_data = plots.load_npz_bytes(raw)
        return npz_data

    for name in requested:
        try:
            if name == "dataset_overview":
                _done(name, plots.render_dataset_overview(_npz(), dataset_split, title, plots_dir / "dataset_overview.png"))
            elif name == "dt_histogram":
                _done(name, plots.render_dt_histogram(_npz(), dataset_split, title, plots_dir / "dt_histogram.png"))
            elif name == "forecast_vs_truth":
                if not isinstance(predict_payload, dict):
                    _skip(name, "predict phase disabled or failed -- no predictions to plot")
                    continue
                bundle = _npz()
                y_true = bundle[plots.resolve_target_key(bundle, predict_split)]
                _done(name, plots.render_forecast_vs_truth(predict_payload.get("predictions"), y_true, title, plots_dir / "forecast_vs_truth.png"))
            elif name == "residuals":
                if not isinstance(predict_payload, dict):
                    _skip(name, "predict phase disabled or failed -- no predictions to plot")
                    continue
                bundle = _npz()
                y_true = bundle[plots.resolve_target_key(bundle, predict_split)]
                target_dt = bundle.get(f"target_dt_{predict_split}")
                _done(name, plots.render_residuals(predict_payload.get("predictions"), y_true, target_dt, title, plots_dir / "residuals.png"))
            elif name == "crossval_folds":
                if not isinstance(crossval_payload, dict):
                    _skip(name, "crossval phase disabled or failed -- no folds to plot")
                    continue
                _done(name, plots.render_crossval_folds(crossval_payload, title, plots_dir / "crossval_folds.png"))
            elif name == "metrics_table":
                if not isinstance(train_summary, dict) or not isinstance(train_summary.get("final_metrics"), dict):
                    _skip(name, "train final_metrics unavailable")
                    continue
                _done(name, plots.render_metrics_table(train_summary["final_metrics"], crossval_payload, title, plots_dir / "metrics_table.png"))
            else:  # pragma: no cover - load_config validates plot-name membership
                _skip(name, "unknown plot name")
        except ValueError as exc:
            _skip(name, str(exc))
        except (ServiceUnreachable, RunFailed) as exc:
            _skip(name, f"payload fetch failed: {exc}")
            errors.append(f"plot {name}: {exc}")
        except Exception as exc:  # noqa: BLE001 - a render bug must not kill the run's evidence
            _skip(name, f"render error: {exc}")
            errors.append(f"plot {name} render error: {exc}")
    return record, errors, written


def check_g6_shape(dataset_meta: Dict[str, Any], network_info: Optional[Dict[str, Any]], status_data: Dict[str, Any]) -> Dict[str, Any]:
    """G-6 anti-silence assert for staged runs (every cascor generator since F-P4-1): the loaded input width must match the generated dataset."""
    expected = dataset_meta.get("n_features")
    actual = None
    if isinstance(network_info, dict):
        actual = network_info.get("input_size")
    if actual is None:
        actual = _mapping(status_data.get("training_state")).get("input_size")
    ok = expected is not None and actual is not None and int(expected) == int(actual)
    return {
        "expected_input_size": expected,
        "actual_input_size": actual,
        "ok": bool(ok),
        "note": None if ok else "loaded network input width does not match the requested dataset -- the routes/training.py:75 stale-data class (G-6)",
    }


# --------------------------------------------------------------------------- #
# manifest (SS13.4)
# --------------------------------------------------------------------------- #


def _git_probe(repo_dir: Path) -> Dict[str, Any]:
    def _run(*args: str) -> Optional[str]:
        try:
            proc = subprocess.run(["git", "-C", str(repo_dir), *args], capture_output=True, text=True, timeout=10, check=False)
        except (OSError, subprocess.TimeoutExpired):
            return None
        return proc.stdout.strip() if proc.returncode == 0 else None

    head = _run("rev-parse", "HEAD")
    if head is None:
        return {"path": str(repo_dir), "error": "not a readable git checkout"}
    porcelain = _run("status", "--porcelain")
    return {"path": str(repo_dir), "head_sha": head, "dirty": bool(porcelain)}


def probe_git_repos(ecosystem_root: Path) -> Dict[str, Any]:
    """Best-effort SS13.4 git provenance for every participating repo found on disk."""
    out: Dict[str, Any] = {}
    for repo in MANIFEST_GIT_REPOS:
        repo_dir = ecosystem_root / repo
        if repo_dir.is_dir():
            out[repo] = _git_probe(repo_dir)
    return out


def probe_packages() -> Dict[str, Any]:
    """SS13.4 package provenance: every importable ``juniper-*`` distribution (+ editable source path)."""
    packages: Dict[str, Any] = {}
    try:
        from importlib import metadata
    except ImportError:  # pragma: no cover - importlib.metadata is stdlib on >=3.8
        return packages
    try:
        distributions = list(metadata.distributions())
    except Exception:  # noqa: BLE001 - a broken dist-info must not kill the manifest
        return packages
    for dist in distributions:
        dist_name = (dist.metadata.get("Name") or "").strip()
        if not dist_name.lower().startswith("juniper"):
            continue
        entry: Dict[str, Any] = {"version": dist.version}
        try:
            direct = dist.read_text("direct_url.json")
            if direct:
                parsed = json.loads(direct)
                url = parsed.get("url", "")
                if _mapping(parsed.get("dir_info")).get("editable") and url.startswith("file://"):
                    entry["editable_source"] = url[len("file://"):]
        except Exception:  # noqa: BLE001 - provenance is best-effort
            pass
        packages[dist_name] = entry
    return packages


def _environment_probe() -> Dict[str, Any]:
    nproc = None
    if hasattr(os, "sched_getaffinity"):
        try:
            nproc = len(os.sched_getaffinity(0))
        except OSError:
            nproc = None
    return {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "nproc": nproc if nproc is not None else os.cpu_count(),
        "thread_env": {var: os.environ.get(var) for var in THREAD_ENV_VARS},
    }


# --------------------------------------------------------------------------- #
# run orchestration
# --------------------------------------------------------------------------- #


def _setup_logging(run_dir: Optional[Path], verbose: bool) -> List[logging.Handler]:
    log.setLevel(logging.DEBUG)
    handlers: List[logging.Handler] = []
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    stream = logging.StreamHandler(sys.stderr)
    stream.setLevel(logging.DEBUG if verbose else logging.INFO)
    stream.setFormatter(fmt)
    handlers.append(stream)
    if run_dir is not None:
        logs_dir = run_dir / "logs"
        try:
            logs_dir.mkdir(parents=True, exist_ok=True)
            file_handler = logging.FileHandler(logs_dir / "run_experiment.log", encoding="utf-8")
            file_handler.setLevel(logging.DEBUG)
            file_handler.setFormatter(fmt)
            handlers.append(file_handler)
        except OSError as exc:
            stream.handle(logging.LogRecord(LOGGER_NAME, logging.WARNING, __file__, 0, f"cannot open run log: {exc}", None, None))
    for handler in handlers:
        log.addHandler(handler)
    return handlers


def _teardown_logging(handlers: List[logging.Handler]) -> None:
    for handler in handlers:
        log.removeHandler(handler)
        try:
            handler.close()
        except OSError:
            pass


def _relative_artifacts(run_dir: Path, paths: List[Path]) -> List[str]:
    rel: List[str] = []
    for path in paths:
        try:
            rel.append(str(path.relative_to(run_dir)))
        except ValueError:
            rel.append(str(path))
    return sorted(rel)


def run(args: argparse.Namespace) -> int:
    config_path = Path(args.config).expanduser()
    run_dir = Path(args.run_dir).expanduser()
    config = load_config(config_path)

    if not run_dir.is_dir():
        raise ConfigError(f"--run-dir {run_dir} does not exist (create the run with util/experiment_stack.bash --up first)")

    if config["kind"] == "recurrence":
        return _run_recurrence(args, config, config_path, run_dir)
    return _run_cascor(args, config, config_path, run_dir)


def _stall_window_is_inert(stall_seconds: float, max_wall_seconds: float) -> bool:
    """True when the wall budget ends the run before the stall window can elapse.

    Both Q-2 knobs are resolved here and nowhere else, which makes this the only place
    their INTERACTION is visible: a suite sets `stall_seconds`, the budget arrives from
    `outputs.max_wall_seconds` (possibly inherited from a base config), and neither
    layer can see the other. `pf3-cascor-pool-scaling` shipped `stall_seconds: 1200`
    against a 600 s inherited budget for exactly that reason — its stall guard could
    never fire, and a healthy long candidate phase was labelled `timed_out` instead of
    `stalled`: a different wrong label, not protection.

    Reported, never fatal. The run is still valid — only its stall guard is weaker than
    declared — and refusing to start would destroy a legitimate experiment over a
    configuration smell. The manifest carries the finding so the evidence says so too.
    """
    return stall_seconds >= max_wall_seconds


def _run_cascor(args: argparse.Namespace, config: Dict[str, Any], config_path: Path, run_dir: Path) -> int:
    data_url, cascor_url, ports = resolve_endpoints(run_dir, args.data_url, args.cascor_url, kind="cascor")
    max_wall = float(args.max_wall_seconds) if args.max_wall_seconds is not None else config["outputs"]["max_wall_seconds"]
    dataset_budget = _dataset_create_timeout(args, config)
    stall_inert = _stall_window_is_inert(float(args.stall_seconds), float(max_wall))
    if stall_inert:
        log.warning(
            "stall window %.0fs >= wall budget %.0fs -- the Q-2 stall detector can NEVER fire; a healthy long candidate phase will be recorded 'timed_out' rather than 'stalled'. Raise outputs.max_wall_seconds (or execution.max_wall_seconds in a suite) above the stall window.",
            float(args.stall_seconds),
            float(max_wall),
        )

    results_dir = run_dir / "artifacts" / "results"
    plots_dir = run_dir / "artifacts" / "plots"
    config_dir = run_dir / "config"
    for directory in (results_dir, plots_dir, config_dir):
        directory.mkdir(parents=True, exist_ok=True)

    config_copy = config_dir / "experiment.yaml"
    if config_path.resolve() != config_copy.resolve():
        shutil.copyfile(config_path, config_copy)
    config_sha = hashlib.sha256(config_path.read_bytes()).hexdigest()

    run_id = ports.get("run_id") or run_dir.name
    experiment_name = config["experiment"]["name"]
    generator = config["dataset"]["generator"]
    # F-P4-1: spiral joins the staged G-6 path — the inline dataset source made
    # cascor substitute its degenerate in-process fallback for the configured
    # juniper-data dataset. Every cascor-path generator now stages.
    log.info("run %s: experiment '%s' (cascor, generator=%s, staged G-6 path) data=%s cascor=%s", run_id, experiment_name, generator, data_url, cascor_url)

    timings: Dict[str, float] = {}
    outcome = "torn_down_early"
    acceptance_reasons: List[str] = []
    artifacts: List[Path] = [config_copy]
    collect_errors: List[Dict[str, str]] = []
    dataset_response: Dict[str, Any] = {}
    generator_entry: Dict[str, Any] = {}
    status_data: Dict[str, Any] = {}
    loop_stats: Dict[str, Any] = {}
    extras: Dict[str, Any] = {}
    g6: Optional[Dict[str, Any]] = None
    teardown_preempt: Dict[str, Any] = {"attempted": False, "settled": None}
    plots_record: Dict[str, Any] = {"requested": list(config["outputs"]["plots"]), "rendered": [], "skipped": []}
    # W5.5: filled after the dataset phase; stays None / None when that phase never completes.
    target_inputs: Dict[str, Any] = {"target_summary": None, "target_summary_error": None}
    exit_code = EXIT_ACCEPTANCE
    series_path = results_dir / "metrics_series.csv"

    def _phase(name: str, t0: float) -> None:
        timings[name] = round(time.monotonic() - t0, 3)

    total_t0 = time.monotonic()
    try:
        t0 = time.monotonic()
        wait_for_health(data_url, "/v1/health", args.health_timeout)
        wait_for_health(cascor_url, "/v1/health", args.health_timeout)
        _phase("health_wait", t0)

        t0 = time.monotonic()
        generator_entry = preflight_generator(data_url, generator)
        try:
            dataset_response = create_dataset(data_url, config["dataset"], timeout=dataset_budget)
        except DatasetCreateTimeout:
            _phase("dataset_create", t0)
            raise
        _phase("dataset_create", t0)
        log.info("dataset ready: dataset_id=%s (generator %s v%s)", dataset_response.get("dataset_id"), generator, generator_entry.get("version"))
        target_inputs = _regression_target_summary(data_url, dataset_response)

        t0 = time.monotonic()
        stage_dataset(cascor_url, config["dataset"])
        _phase("stage", t0)

        t0 = time.monotonic()
        start_training(cascor_url, config)
        _phase("start", t0)

        t0 = time.monotonic()
        outcome, status_data, loop_stats = drive_training(
            cascor_url,
            series_path,
            poll_interval=args.poll_interval,
            stall_seconds=args.stall_seconds,
            max_wall_seconds=max_wall,
        )
        _phase("drive", t0)
        if series_path.is_file():
            artifacts.append(series_path)

        # A `stalled` / `timed_out` cell leaves the service TRAINING -- the driver gave up on
        # the run, the run did not give up on itself. Two costs follow, and both are the
        # driver's to pay. `collect_results` below samples /v1/metrics, /v1/network and
        # /v1/network/topology off a network that is still recruiting units, so the "final"
        # evidence is a smear across an unknown interval rather than a final state; and the
        # only stop left is experiment_stack.bash's teardown SIGTERM on a 10s grace, which
        # cascor#589 made safe but which no campaign has exercised (T6's 23 inter-cell stops
        # all landed 2-7s AFTER `Training ended`, so only the idle path was proven -- see
        # reports/stop-during-training-2026-08-25/). A graceful stop first settles both.
        #
        # Best-effort by construction: `preempt_training` never raises, and a refused or slow
        # stop degrades to exactly the behaviour that shipped before this block. Only the
        # cascor path gets this -- the recurrence path's `POST /v1/train` is synchronous
        # against a service with no /v1/training/stop lifecycle to call.
        if outcome in TERMINAL_UNSETTLED:
            t0 = time.monotonic()
            settled = preempt_training(cascor_url, timeout=TEARDOWN_PREEMPT_TIMEOUT_SECONDS, label="settling before collect")
            _phase("teardown_preempt", t0)
            teardown_preempt = {"attempted": True, "settled": settled}
            if not settled:
                log.warning(
                    "outcome %s: the service did not settle within %.0fs -- collect samples a live network and teardown falls back to SIGTERM",
                    outcome,
                    TEARDOWN_PREEMPT_TIMEOUT_SECONDS,
                )

        t0 = time.monotonic()
        collected, collect_errors, extras = collect_results(cascor_url, config, results_dir, f"{experiment_name} {run_id}")
        artifacts.extend(collected)
        _phase("collect", t0)

        meta = dataset_response.get("meta") if isinstance(dataset_response.get("meta"), dict) else {}
        g6 = check_g6_shape(meta, extras.get("network_info"), status_data)
        if not g6["ok"]:
            acceptance_reasons.append("G-6 shape check failed: " + str(g6["note"]))

        if config["outputs"]["plots"]:
            t0 = time.monotonic()
            plots_record, plot_errors, plot_paths = _render_cascor_plots(config, plots_dir, series_path, extras, dataset_response, data_url, f"{experiment_name} {run_id}")
            artifacts.extend(plot_paths)
            _phase("plots", t0)
            acceptance_reasons.extend(plot_errors)

        if outcome == "succeeded":
            essential_failures = [err for err in collect_errors if err.get("essential") == "true"]
            for err in essential_failures:
                acceptance_reasons.append(f"essential artifact '{err['artifact']}' not collected: {err['error']}")
            if not acceptance_reasons:
                exit_code = EXIT_SUCCESS
            else:
                exit_code = EXIT_ACCEPTANCE
        elif outcome == "failed":
            acceptance_reasons.append("training reached FAILED")
            exit_code = EXIT_RUN_FAILED
        else:  # stalled / timed_out
            acceptance_reasons.append(f"outcome: {outcome}")
            exit_code = EXIT_ACCEPTANCE
    except KeyboardInterrupt:
        outcome = "torn_down_early"
        acceptance_reasons.append("interrupted")
        exit_code = EXIT_ACCEPTANCE
        log.error("interrupted -- writing manifest with outcome torn_down_early")
    except DatasetCreateTimeout as exc:
        # W1.5 (F-D5): an expired dataset budget, not an unreachable service -- so ahead of the
        # ServiceUnreachable arm it subclasses. Nothing was staged or started.
        outcome = "timed_out"
        acceptance_reasons.append(f"outcome: timed_out -- {exc}")
        exit_code = EXIT_ACCEPTANCE
        log.error("%s -- outcome: timed_out", exc)
    except ServiceUnreachable as exc:
        if timings.get("start") is not None and "drive" not in timings:
            # The service vanished mid-drive: record the evidence rather than dying bare.
            outcome = "torn_down_early"
            acceptance_reasons.append(f"service became unreachable mid-run: {exc}")
            exit_code = EXIT_UNREACHABLE
            log.error("%s", exc)
        else:
            acceptance_reasons.append(f"service unreachable during bring-up: {exc}")
            raise
    finally:
        if series_path.is_file() and series_path not in artifacts:
            artifacts.append(series_path)
        timings["total"] = round(time.monotonic() - total_t0, 3)
        manifest = {
            "schema": MANIFEST_SCHEMA,
            "run_id": run_id,
            "suite_id": None,
            "cell_id": None,
            "experiment": {"name": experiment_name, "description": config["experiment"]["description"]},
            "config_sha256": config_sha,
            "config_path": str(config_path),
            "config_copy_path": str(config_copy),
            # Non-fatal config findings (e.g. the max_epochs/output_epochs budget split) travel
            # with the run's evidence rather than living only in a log nobody re-reads.
            "validation_warnings": config.get("validation_warnings", []),
            "dataset": {
                "dataset_id": dataset_response.get("dataset_id"),
                "generator": generator,
                "version": generator_entry.get("version") or _mapping(dataset_response.get("meta")).get("generator_version"),
                "params": config["dataset"]["params"],
                "meta": dataset_response.get("meta"),
            },
            "git": probe_git_repos(Path(args.ecosystem_root).expanduser() if args.ecosystem_root else Path(__file__).resolve().parents[2].parent),
            "packages": probe_packages(),
            "environment": _environment_probe(),
            "seeds": {"experiment": config["experiment"]["seed"], "dataset": config["dataset"]["params"].get("seed")},
            "ports": ports,
            "service_urls": {"data": data_url, "cascor": cascor_url},
            "timings": timings,
            "outcome": outcome,
            "acceptance": {"ok": exit_code == EXIT_SUCCESS, "reasons": acceptance_reasons},
            "completion_reason": status_data.get("completion_reason"),
            "drive_loop": loop_stats,
            # Whether the driver stopped a still-training service before collecting. `attempted`
            # false means the outcome was already terminal service-side; `settled` false means
            # collect below sampled a live network -- read the run's numbers accordingly.
            "teardown_preempt": teardown_preempt,
            "metrics_scraped": _metrics_scraped(run_dir, run_id, bool(ports.get("grafana_bridge", False))),
            "g6_shape_check": g6,
            "collect_errors": collect_errors,
            "snapshot": extras.get("snapshot"),
            "artifacts": _relative_artifacts(run_dir, artifacts),
            "driver": {
                "wave": DRIVER_WAVE,
                "poll_interval": args.poll_interval,
                "stall_seconds": args.stall_seconds,
                "max_wall_seconds": max_wall,
                "dataset_create_timeout_seconds": dataset_budget,
                "stall_window_inert": stall_inert,
                "metric_families": list(METRIC_FAMILIES),
                "plots": plots_record,
            },
        }
        _emit_stats(manifest, results_dir, run_dir, artifacts, "cascor", series_rows=_read_series_rows(series_path) if series_path.is_file() else [], metrics_final=extras.get("metrics_final"), **target_inputs)
        # Q-1: the resolved-config artifact, written unconditionally alongside the manifest.
        resolved_path = write_resolved_config(config_dir, config, run_id, "cascor", cascor_url)
        if resolved_path is not None:
            manifest["config_resolved_path"] = str(resolved_path)
        manifest_path = run_dir / "manifest.json"
        try:
            _write_json(manifest_path, manifest)
        except OSError as exc:
            log.error("cannot write %s: %s", manifest_path, exc)

    _print_summary(run_id, experiment_name, generator, dataset_response, outcome, exit_code, acceptance_reasons, timings, loop_stats, run_dir, kind="cascor")
    return exit_code


RESOLVED_CONFIG_SCHEMA = "juniper-experiment-resolved/v1"

#: What Q-1 asked for, what this file actually is, and why those differ. Carried IN the
#: artifact rather than only in the plan, because the gap is the thing a reader must not
#: mistake: an ``experiment.resolved.yaml`` that silently omitted the app's own Settings
#: would look authoritative while being partial, which is the hand-reconstruction error
#: class Q-1 was written to kill.
RESOLVED_CONFIG_SCOPE = """Q-1 asked for a fully-resolved config 'dumped from the live Settings object'.
The driver is an HTTP client and never constructs the app's Settings: cascor exposes no
settings endpoint (GET /v1/training/params covers TrainingParams only) and the recurrence
service exposes no equivalent at all. This file therefore records only what can be
VERIFIED, each half tagged with its source, rather than reconstructing anything:

  driver_resolved         - the input YAML after run_experiment's own defaulting. True by
                            construction; this is what the driver acted on.
  service_training_params - the service's own echo of its training parameters, where such
                            an endpoint exists. Authoritative for those fields.

NOT COVERED: app-level Settings (environment, .env, process defaults) are not represented
here. Reading this file as a complete picture of the run's configuration would be wrong."""


def _service_training_params(app_url: Optional[str], app: str) -> Dict[str, Any]:
    """The service's own training-parameter echo, or a stated reason there is none.

    Never raises: this is provenance, and a run must not fail because an optional echo was
    unavailable. A failure is RECORDED, because "we could not read it" and "it was empty"
    must not look the same to a reader.
    """
    if app != "cascor":
        return {"available": False, "reason": f"the {app} service exposes no training-parameters endpoint", "source": None, "params": None}
    if not app_url:
        return {"available": False, "reason": "no service URL was resolved for this run", "source": None, "params": None}
    source = f"{app_url}/v1/training/params"
    try:
        code, payload = _http_json("GET", source, timeout=15.0)
    except Exception as exc:  # noqa: BLE001 - provenance must not break a run
        return {"available": False, "reason": f"GET failed: {exc}", "source": source, "params": None}
    if code == 404:
        # The documented 404: the endpoint requires a live network. A run that failed
        # before network creation legitimately has nothing to report here.
        return {"available": False, "reason": "HTTP 404 - no network existed when the echo was requested", "source": source, "params": None}
    if code != 200 or not isinstance(payload, dict):
        return {"available": False, "reason": f"HTTP {code}", "source": source, "params": None}
    # success_response() wraps the payload in {"data": ...}; keep the inner object when present.
    params = payload.get("data") if isinstance(payload.get("data"), dict) else payload
    return {"available": True, "reason": None, "source": source, "params": params}


def write_resolved_config(config_dir: Path, config: Dict[str, Any], run_id: str, app: str, app_url: Optional[str]) -> Optional[Path]:
    """Write ``config/experiment.resolved.yaml`` beside the verbatim copy (Q-1).

    Written from the same ``finally`` that writes the manifest, so every run has one --
    succeeded, failed, stalled or timed_out -- for the same reason the manifest is
    unconditional: a run's provenance is most valuable exactly when the run went wrong.

    Returns the path, or None when it could not be written (logged, never fatal).
    """
    resolved = {
        "_meta": {
            "schema": RESOLVED_CONFIG_SCHEMA,
            "generated_by": "util/experiments/run_experiment.py",
            "run_id": run_id,
            "app": app,
            "scope": RESOLVED_CONFIG_SCOPE,
        },
        "driver_resolved": config,
        "service_training_params": _service_training_params(app_url, app),
    }
    out = config_dir / "experiment.resolved.yaml"
    try:
        out.write_text(yaml.safe_dump(resolved, sort_keys=False), encoding="utf-8")
    except (OSError, yaml.YAMLError) as exc:
        log.error("cannot write %s: %s", out, exc)
        return None
    return out


def _lmu_hyperparams(train_block: Dict[str, Any]) -> Dict[str, Any]:
    """The LMU hyperparameters actually set in the YAML ``train:`` block (unset/None omitted)."""
    return {key: value for key, value in train_block.items() if value is not None}


_SAVE_MODEL_FLAG_MAP = {
    "d": "--d",
    "theta": "--theta",
    "ridge": "--ridge",
    "readout": "--readout",
    "rff_features": "--rff-features",
    "rff_gamma": "--rff-gamma",
    "mlp_hidden": "--mlp-hidden",
    "mlp_weight_decay": "--mlp-weight-decay",
    "mlp_lr": "--mlp-lr",
    "mlp_max_epochs": "--mlp-max-epochs",
    "mlp_patience": "--mlp-patience",
    "alignment": "--alignment",
}


def _train_alignment_mismatch(hyper: Mapping[str, Any], train_summary: Mapping[str, Any]) -> Optional[str]:
    """Why the served app did not fit the ``train.alignment`` the config asks for, or ``None`` when it did.

    juniper-recurrence's ``TrainRequest`` ignores a key it does not model (pydantic's default), so a
    service older than app 0.9.0 drops ``alignment`` and answers 200 for a fit that held the previous
    observation, the only drive it had. From 0.9.0 the response's ``diagnostics`` block reports the
    alignment the fit used (juniper-recurrence#247); a block without it is an older service's, so it
    reads as ``previous``. A run whose fit is not the one its config names stops with exit 2, as a 422
    does, instead of being recorded as that config's result.
    """
    requested = hyper.get("alignment")
    if requested is None:
        return None
    served = _mapping(train_summary.get("diagnostics")).get("alignment", "previous")
    if served == requested:
        return None
    return f"POST /v1/train fitted alignment {served!r}, not the train.alignment {requested!r} this config asks for: the served juniper-recurrence predates the field (app 0.9.0, juniper-recurrence#247) and ignored it"


def console_script_python(script: str, fallback: str) -> str:
    """The interpreter a console script runs under: the driver's copy of the launcher's helper.

    Mirrors ``console_script_python`` in ``util/experiment_stack.bash`` (a test runs both on the same
    inputs): the script's first line, less one trailing CR, when it is ``#!/`` followed by a path
    whose basename starts with ``python``; otherwise ``fallback``. pip writes that plain absolute
    shebang unless the path is too long or holds a space, when it writes a ``/bin/sh`` trampoline --
    which, like an unreadable script, resolves to the fallback.
    """
    try:
        with open(script, "rb") as handle:
            first = handle.readline()
    except OSError:
        return fallback
    line = first.decode("utf-8", "surrogateescape")
    if line.endswith("\n"):
        line = line[:-1]
    if line.endswith("\r"):
        line = line[:-1]
    if line.startswith("#!/"):
        interpreter = re.split(r"[ \t\n\v\f\r]", line[2:], maxsplit=1)[0]
        if os.path.basename(interpreter).startswith("python"):
            return interpreter
    return fallback


def _probe_model_version(python: str, env: Mapping[str, str]) -> Tuple[Optional[str], Optional[str]]:
    """``(version, None)`` from :data:`RECURRENCE_MODEL_VERSION_PROBE` under ``python``, else ``(None, why)``.

    Run as the launcher runs it -- no ``-s``, from ``/`` -- in the environment the re-run gets, and
    held to the launcher's acceptance rule: the whole answer must be one version-shaped token.
    """
    try:
        proc = subprocess.run([python, "-c", RECURRENCE_MODEL_VERSION_PROBE], capture_output=True, text=True, timeout=MODEL_VERSION_PROBE_TIMEOUT_SECONDS, env=dict(env), cwd="/", check=False)  # nosec B603 - fixed argv
    except (OSError, subprocess.TimeoutExpired) as exc:
        return None, f"the probe could not run: {exc}"
    answer = proc.stdout.rstrip("\n")
    if proc.returncode != 0:
        return None, f"the probe exited {proc.returncode}: {proc.stderr.strip()[-300:]}"
    if not _MODEL_VERSION_RE.fullmatch(answer):
        return None, f"the probe printed no version: {answer[-300:]!r}"
    return answer, None


def _recorded_text(record: Mapping[str, Any], key: str) -> Optional[str]:
    """A non-empty string field of a launcher record, else None (absent, null, or not a string)."""
    value = record.get(key)
    return value if isinstance(value, str) and value else None


def _rerun_parity(cli: str, launch: Mapping[str, Any], env: Mapping[str, str]) -> Dict[str, Any]:
    """W1.9 (F-D4): does the save_model re-run resolve what the served process ran?

    The interpreter ``cli`` resolves to (:func:`console_script_python`, exactly as the launcher
    resolved the served one) must be the launcher's ``recurrence_launch.python``; compared as
    resolved paths, so ``bin/python`` and the ``bin/python3.14`` it links to are one interpreter.
    When they agree and the launcher read a model version, the juniper-recurrence-model version that
    interpreter resolves NOW must be ``recurrence_launch.model_version`` -- an env reinstalled
    between ``--up`` and the re-run keeps the interpreter and changes the model.

    ``ok`` is False only on a definite mismatch, and then ``error`` names both sides. Evidence missing
    on either side is reported as ``unverified`` with the ``reason``, never guessed.
    """
    rerun_python = console_script_python(cli, str(Path(cli).with_name("python")))
    served_python = _recorded_text(launch, "python")
    served_model = _recorded_text(launch, "model_version")
    parity: Dict[str, Any] = {"ok": True, "interpreter": "unverified", "rerun_python": rerun_python, "served_python": served_python, "model_version": "unverified", "rerun_model_version": None, "served_model_version": served_model}
    if served_python is None:
        parity["reason"] = "ports.json records no recurrence_launch.python for the served process"
        return parity
    if os.path.realpath(rerun_python) != os.path.realpath(served_python):
        parity.update(ok=False, interpreter="mismatch", error=f"save_model re-run parity: {cli} runs under {rerun_python}, but the served process ran under {served_python} (ports.json recurrence_launch.python); not re-running under a different interpreter")
        return parity
    parity["interpreter"] = "match"
    if served_model is None:
        parity["reason"] = "the launcher could not read the served model version (recurrence_launch.model_version is null)"
        return parity
    rerun_model, why = _probe_model_version(rerun_python, env)
    parity["rerun_model_version"] = rerun_model
    if rerun_model is None:
        parity["reason"] = f"cannot read the re-run's model version under {rerun_python}: {why}"
        return parity
    if rerun_model != served_model:
        parity.update(ok=False, model_version="mismatch", error=f"save_model re-run parity: {rerun_python} now resolves juniper-recurrence-model {rerun_model}, but the served process ran {served_model} under {served_python} (ports.json recurrence_launch.model_version); the env changed since --up")
        return parity
    parity["model_version"] = "match"
    return parity


def _recurrence_launch_record(ports: Mapping[str, Any], app_url: str) -> Tuple[Dict[str, Any], Optional[str]]:
    """W1.9: ports.json's ``recurrence_launch`` when it describes the service this run drives.

    ``--recurrence-url`` can aim the driver at a service ports.json did not launch. The record then
    describes another process, and neither its CLI nor its interpreter may stand in for the served
    one, so it is set aside -- with a note for the manifest -- and the re-run falls back to PATH.
    Returns ``(record, note)``; ``record`` is empty when there is none to use.
    """
    record = _mapping(ports.get(RECURRENCE_LAUNCH_KEY))
    if not record:
        return {}, None
    recorded_url = f"http://127.0.0.1:{ports['recurrence']}" if ports.get("recurrence") else None
    if recorded_url is None or app_url.rstrip("/") != recorded_url:
        return {}, f"ports.json recurrence_launch describes the service at {recorded_url or '(no recorded port)'}, not the one this run drives ({app_url}); set aside, so the re-run uses PATH and parity is unverified"
    return record, None


def _save_model_rerun(train_block: Dict[str, Any], dataset_id: str, split: str, data_url: str, out_path: Path, launch: Optional[Mapping[str, Any]] = None, launch_note: Optional[str] = None) -> Dict[str, Any]:
    """G-18: service mode leaves no model artifact, so ``outputs.save_model: true`` re-runs the
    ``juniper-recurrence train`` CLI with ``--dataset <dataset_id>`` (the exact content-addressed
    artifact -- the pre-0.6.0 CLI this fallback serves has no ``--params`` flag, which arrived with
    juniper-recurrence#190 in 0.6.0, so a generator re-ref would silently use default params), the
    identical hyperparameter flags, and ``--out`` into the run's results dir.

    W1.9 (F-D4): the CLI is the one the launcher recorded for the served process (``launch["cli"]``,
    ports.json ``recurrence_launch``). ``shutil.which`` on the DRIVER's PATH is the fallback only when
    none is recorded; a recorded CLI that has gone missing fails the phase rather than falling back.
    :func:`_rerun_parity` runs first, and a mismatch fails the phase with both sides named, without
    running the CLI. ``launch_note`` says why a record was set aside, when one was.
    """
    record = _mapping(launch)
    recorded_cli = _recorded_text(record, "cli")
    result: Dict[str, Any] = {"ok": False, "cli_source": "launcher" if recorded_cli else "path"}
    if launch_note:
        result["launch_record"] = launch_note
    if recorded_cli is not None:
        if not (os.path.isfile(recorded_cli) and os.access(recorded_cli, os.X_OK)):
            result["error"] = f"the launcher-recorded juniper-recurrence CLI {recorded_cli} (ports.json recurrence_launch.cli) is missing or not executable; the env changed since --up, and the re-run does not fall back to PATH"
            return result
        cli = recorded_cli
    else:
        found = shutil.which("juniper-recurrence")
        if found is None:
            result["error"] = "juniper-recurrence CLI not found on PATH (outputs.save_model needs the app env active)"
            return result
        cli = found
    cmd = [cli, "train", "--dataset", str(dataset_id), "--split", str(split), "--out", str(out_path)]
    for key, value in _lmu_hyperparams(train_block).items():
        cmd.extend([_SAVE_MODEL_FLAG_MAP[key], str(value)])
    env = dict(os.environ)
    env["JUNIPER_DATA_URL"] = data_url  # the run's data instance holds the artifact
    env["LD_LIBRARY_PATH"] = ""  # same hygiene the launcher applies to service launches
    result["cmd"] = cmd
    result["parity"] = parity = _rerun_parity(cli, record, env)
    if not parity["ok"]:
        result["error"] = parity["error"]
        return result
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=SAVE_MODEL_REFIT_TIMEOUT_SECONDS, env=env, check=False)  # nosec B603 - cmd built from validated config
    except (OSError, subprocess.TimeoutExpired) as exc:
        result["error"] = str(exc)
        return result
    result["ok"] = proc.returncode == 0
    result["returncode"] = proc.returncode
    if proc.returncode != 0:
        result["stderr_tail"] = proc.stderr[-500:]
    return result


def _snapshots_dir(launch: Mapping[str, Any], run_dir: Path) -> Path:
    """Where the served process writes snapshots, as far as this run can tell (juniper-ml#2211).

    ``recurrence_launch.snapshots_dir`` when the launcher recorded one for the service this run
    drives, else the launcher's own choice, ``<run_dir>/snapshots`` (W1.10, F-D9). The record holds
    the env value, and a ``service:`` ``snapshots_dir`` in the staged config outranks it
    (``util/experiment_stack.bash``), so the snapshot can still be elsewhere; the caller says so
    rather than searching.
    """
    recorded = _recorded_text(launch, "snapshots_dir")
    return Path(recorded) if recorded is not None else run_dir / "snapshots"


def _save_model_snapshot(app_url: str, operation_id: str, run_id: str, snapshots_dir: Path, out_path: Path, timeout: float, launch_note: Optional[str] = None) -> Dict[str, Any]:
    """juniper-ml#2211: persist the model this run trained and scored, instead of fitting a second one.

    ``POST /v1/model/snapshots`` carries the train response's ``operation_id`` as
    ``expect_operation_id``, so the service proves whose model it writes. When its in-memory model
    came from another operation (another caller trained or restored since this run's train), or it
    holds none, it answers 409 and writes nothing (juniper-recurrence#192,
    ``require_expected_operation``). The phase then fails; a re-fit would not be the model the run
    scored.

    On 201 the service has written ``<snapshots_dir>/<id>.npz``. It is copied to ``out_path``, where
    the CLI re-fit writes, and the copy's size must equal the service's ``size_bytes``. A snapshot
    this run cannot see -- the service is not the one ports.json launched, or a staged ``service:``
    ``snapshots_dir`` moved it -- is still the scored model, saved: ``ok`` with no ``model_path`` and
    a ``note`` saying where to look.
    """
    result: Dict[str, Any] = {"ok": False, "source": "snapshot", EXPECT_OPERATION_ID_KEY: operation_id, "snapshot": None, "model_path": None}
    if launch_note:
        result["launch_record"] = launch_note
    body = {"description": f"run_experiment {run_id}", EXPECT_OPERATION_ID_KEY: operation_id}
    try:
        code, payload = _http_json("POST", f"{app_url}{SNAPSHOT_ROUTE}", body=body, timeout=timeout)
    except ServiceUnreachable as exc:
        result["error"] = str(exc)
        return result
    if code != 201:
        result["error"] = f"HTTP {code}: {_detail(payload)}"
        if code == 409:
            result["note"] = "the service refused to save: the model it holds is not this run's (another caller trained or restored after this run's train), or it holds none. Nothing was written, and no re-fit stands in for the model the run scored."
        return result
    snapshot = _mapping(payload)
    result["snapshot"] = snapshot
    snapshot_id = snapshot.get("id")
    if not isinstance(snapshot_id, str) or not _SNAPSHOT_ID_RE.fullmatch(snapshot_id):
        result["error"] = f"POST {SNAPSHOT_ROUTE} answered 201 without a usable snapshot id: {str(payload)[:300]}"
        return result
    source = snapshots_dir / f"{snapshot_id}.npz"
    result["service_path"] = str(source)
    if not source.is_file():
        result["ok"] = True
        result["note"] = f"the service saved snapshot {snapshot_id}, but {source} does not exist here: the service is not the one ports.json launched, or a `service:` snapshots_dir in the staged config outranks the recorded one. No local copy was made."
        return result
    try:
        shutil.copyfile(source, out_path)
        size = out_path.stat().st_size
    except OSError as exc:
        result["error"] = f"cannot copy snapshot {snapshot_id} from {source}: {exc}"
    else:
        if size != snapshot.get("size_bytes"):
            result["error"] = f"copied {size} bytes from {source}, but the service reported size_bytes {snapshot.get('size_bytes')!r} for snapshot {snapshot_id}"
    if "error" in result:
        # Whatever is at out_path now -- a partial or mismatched copy, or a file an earlier invocation
        # left -- is not a model this run can vouch for, so it is not left looking like one.
        with contextlib.suppress(OSError):
            out_path.unlink(missing_ok=True)
        return result
    result.update(ok=True, model_path=str(out_path), sha256=hashlib.sha256(out_path.read_bytes()).hexdigest())
    return result


def _incomplete_aux_phases(phases: Mapping[str, Any]) -> List[str]:
    """The post-train phases that were neither ``ok`` nor ``skipped``, in run order."""
    return [name for name in RECURRENCE_AUX_PHASES if _mapping(phases.get(name)).get("status") not in ("ok", "skipped")]


def derive_recurrence_outcome(phases: Mapping[str, Any]) -> str:
    """``degraded`` or ``succeeded`` for a recurrence run whose train phase succeeded (W0.3, F-D1).

    ``degraded`` means a phase the config ENABLED -- predict, crossval or save_model -- did not
    end ``ok``: it failed, which is the case the driver produces, or it was never reached, which
    fails closed. ``succeeded`` needs positive evidence for every enabled phase. A phase that was
    not enabled is ``skipped`` and cannot degrade anything.

    Derived from the per-phase records and from nothing else -- in particular NOT from
    ``acceptance.ok``. Acceptance also collects plot-render errors and, once W5.4 lands,
    metric-band failures; neither says that a phase failed to run. Read from acceptance, a bad
    metric would turn into ``degraded`` instead of the ``failed`` / ``flagged`` W5.4 rules on,
    and "the science is bad" would become indistinguishable from "the suite did not do what it
    was asked".

    Before this the outcome came from the train phase alone, so a cell whose ``/v1/crossval``
    422'd was recorded ``succeeded`` (exit 1, ``acceptance.ok`` false), and ``run_suite.py``
    copied that, counted a success and exited 0.
    """
    return "degraded" if _incomplete_aux_phases(phases) else "succeeded"


def _train_request_id(run_id: str) -> str:
    """The ``X-Request-ID`` this run's ``POST /v1/train`` sends (W1.5): who is asking, unique per call.

    The service stores it verbatim as the fit's ``requested_by``, reports it in
    ``GET /v1/training/status`` and shows it to every caller its lock refuses, so it names this
    driver and this run. The random tail keeps a second driver invocation against the same run dir
    distinct. Run-id characters outside ``[A-Za-z0-9._-]`` become ``_`` (:data:`_REQUEST_ID_UNSAFE`),
    and the run id is cut at 96 characters.
    """
    safe_run = _REQUEST_ID_UNSAFE.sub("_", str(run_id))[:96] or "run"
    return f"run_experiment:{safe_run}:{uuid.uuid4().hex[:12]}"


def _train_operation_id(payload: Any) -> Optional[str]:
    """``TrainResponse.operation_id`` when it is a non-blank string, else None (W1.5).

    juniper-recurrence 0.5.0, the published release, sends none. Any other shape is treated the
    same way rather than echoed back: the service refuses an empty ``expect_operation_id`` with 422
    (``min_length=1``), and a coerced number would name no operation.
    """
    value = _mapping(payload).get("operation_id")
    return value if isinstance(value, str) and value.strip() else None


def _run_recurrence(args: argparse.Namespace, config: Dict[str, Any], config_path: Path, run_dir: Path) -> int:
    data_url, app_url, ports = resolve_endpoints(run_dir, args.data_url, args.recurrence_url, kind="recurrence")
    max_wall = float(args.max_wall_seconds) if args.max_wall_seconds is not None else config["outputs"]["max_wall_seconds"]
    dataset_budget = _dataset_create_timeout(args, config)

    results_dir = run_dir / "artifacts" / "results"
    plots_dir = run_dir / "artifacts" / "plots"
    config_dir = run_dir / "config"
    for directory in (results_dir, plots_dir, config_dir):
        directory.mkdir(parents=True, exist_ok=True)
    config_copy = config_dir / "experiment.yaml"
    if config_path.resolve() != config_copy.resolve():
        shutil.copyfile(config_path, config_copy)
    config_sha = hashlib.sha256(config_path.read_bytes()).hexdigest()

    run_id = ports.get("run_id") or run_dir.name
    experiment_name = config["experiment"]["name"]
    dataset_cfg = config["dataset"]
    generator = dataset_cfg["generator"]
    log.info("run %s: experiment '%s' (recurrence, generator=%s split=%s) data=%s recurrence=%s", run_id, experiment_name, generator, dataset_cfg["split"], data_url, app_url)

    timings: Dict[str, float] = {}
    outcome = "torn_down_early"
    acceptance_reasons: List[str] = []
    artifacts: List[Path] = [config_copy]
    collect_errors: List[Dict[str, str]] = []
    dataset_response: Dict[str, Any] = {}
    generator_entry: Dict[str, Any] = {}
    train_summary: Optional[Dict[str, Any]] = None
    predict_shape: Optional[List[int]] = None
    predict_full: Optional[Dict[str, Any]] = None
    crossval_summary: Optional[Dict[str, Any]] = None
    crossval_full: Optional[Dict[str, Any]] = None
    # juniper-ml#2211: which path produced model.npz -- "snapshot" (the scored model, saved by the
    # service) or "refit" (a second fit by the CLI, whose details stay in save_model_rerun).
    save_model_record: Optional[Dict[str, Any]] = None
    save_model_rerun: Optional[Dict[str, Any]] = None
    plots_record: Dict[str, Any] = {"requested": list(config["outputs"]["plots"]), "rendered": [], "skipped": []}
    # W5.5: filled after the dataset phase; stays None / None when that phase never completes.
    target_inputs: Dict[str, Any] = {"target_summary": None, "target_summary_error": None}
    exit_code = EXIT_ACCEPTANCE
    # W0.3 (F-D1): one record per phase, carried on the manifest as `phases`. The outcome is
    # derived from these records (derive_recurrence_outcome), never from `acceptance_reasons`.
    phases: Dict[str, Dict[str, Any]] = {
        "train": {"status": "not_reached"},
        "predict": {"status": "not_reached" if config["predict"]["enabled"] else "skipped"},
        "crossval": {"status": "not_reached" if config["crossval"]["enabled"] else "skipped"},
        "save_model": {"status": "not_reached" if config["outputs"]["save_model"] else "skipped"},
    }
    # W1.5 (F-S6 / F-CON1 / F-CON2): this run's identity on the service, carried on the manifest as
    # `operation`. `expect_operation_id_sent` stays None unless a predict was posted; `note` says
    # why the identity is incomplete or what happened to it.
    operation: Dict[str, Any] = {"request_id": _train_request_id(run_id), "operation_id": None, "expect_operation_id_sent": None, "note": None}

    def _phase(name: str, t0: float) -> None:
        timings[name] = round(time.monotonic() - t0, 3)

    def _record_phase(name: str, status: str, error: Optional[str] = None) -> None:
        phases[name] = {"status": status} if error is None else {"status": status, "error": error}

    def _aux_phase(label: str, method_url: Tuple[str, str], body: Dict[str, Any], out_name: Optional[str]) -> Optional[Any]:
        """Drive an optional post-train phase; failures are recorded, never fatal (the train
        evidence already exists -- dying here would lose the manifest, the G-18 class). The
        phase's record says which it was: ``ok``, or ``failed`` with the error (W0.3)."""
        t0 = time.monotonic()
        _record_phase(label, "failed", PHASE_CUT_SHORT)
        try:
            code, payload = _http_json(method_url[0], method_url[1], body=body, timeout=max_wall)
        except ServiceUnreachable as exc:
            _phase(label, t0)
            collect_errors.append({"artifact": label, "essential": "true", "error": str(exc)})
            acceptance_reasons.append(f"{label} failed: {exc}")
            _record_phase(label, "failed", str(exc))
            return None
        _phase(label, t0)
        if code != 200:
            detail = f"HTTP {code}: {_detail(payload)}"
            collect_errors.append({"artifact": label, "essential": "true", "error": detail})
            acceptance_reasons.append(f"{label} failed: {detail}")
            _record_phase(label, "failed", detail)
            return None
        if out_name is not None:
            path = results_dir / out_name
            _write_json(path, payload)
            artifacts.append(path)
        _record_phase(label, "ok")
        return payload

    total_t0 = time.monotonic()
    try:
        t0 = time.monotonic()
        wait_for_health(data_url, "/v1/health", args.health_timeout)
        wait_for_health(app_url, "/v1/health/ready", args.health_timeout)
        _phase("health_wait", t0)

        t0 = time.monotonic()
        generator_entry = preflight_generator(data_url, generator)
        try:
            dataset_response = create_dataset(data_url, dataset_cfg, timeout=dataset_budget)
        except DatasetCreateTimeout:
            _phase("dataset_create", t0)
            raise
        _phase("dataset_create", t0)
        dataset_id = dataset_response.get("dataset_id")
        log.info("dataset ready: dataset_id=%s (generator %s v%s)", dataset_id, generator, generator_entry.get("version"))
        target_inputs = _regression_target_summary(data_url, dataset_response)

        hyper = _lmu_hyperparams(config["train"])
        train_ok = False
        t0 = time.monotonic()
        _record_phase("train", "failed", PHASE_CUT_SHORT)
        try:
            code, payload = _http_json("POST", f"{app_url}/v1/train", body={"dataset": {"dataset_id": dataset_id, "split": dataset_cfg["split"]}, **hyper}, timeout=max_wall, headers={REQUEST_ID_HEADER: operation["request_id"]})
        except RequestTimeout as exc:
            _phase("train", t0)
            log.error("synchronous POST /v1/train exceeded the wall-clock budget %.1fs -- outcome: timed_out (Q-2): %s", max_wall, exc)
            outcome = "timed_out"
            acceptance_reasons.append("outcome: timed_out")
            _record_phase("train", "failed", f"exceeded the {max_wall:.1f}s wall-clock budget (Q-2): {exc}")
            # W1.5 (F-S6): the timeout ends this run, not the fit.
            operation["note"] = "POST /v1/train timed out client-side. The service does not cancel the fit: it runs to its end and holds the service's train_lock until then. GET /v1/training/status names it while requested_by equals this request_id."
        except ServiceUnreachable as exc:
            _record_phase("train", "failed", str(exc))
            raise
        else:
            _phase("train", t0)
            if code != 200:
                _record_phase("train", "failed", f"HTTP {code}: {_detail(payload)}")
            if code == 409:
                # W1.5 (F-CON1): since juniper-recurrence#192 the busy 409's detail names the holder.
                operation["note"] = "POST /v1/train was refused with 409: another operation holds the service's train_lock (phases.train.error carries the service's detail). One caller per service."
            if code == 422:
                raise ConfigError(f"POST /v1/train rejected (422): {_detail(payload)}")
            if code != 200:
                raise RunFailed(f"POST /v1/train -> HTTP {code}: {_detail(payload)}")
            train_summary = payload if isinstance(payload, dict) else {}
            path = results_dir / "train_response.json"
            _write_json(path, payload)
            artifacts.append(path)
            mismatch = _train_alignment_mismatch(hyper, train_summary)
            if mismatch is not None:
                _record_phase("train", "failed", mismatch)
                raise ConfigError(mismatch)
            train_ok = True
            _record_phase("train", "ok")
            log.info("train complete: n_epochs=%s stopped_reason=%s", train_summary.get("n_epochs"), train_summary.get("stopped_reason"))
            operation["operation_id"] = _train_operation_id(train_summary)
            if operation["operation_id"] is None:
                operation["note"] = "POST /v1/train returned no usable operation_id (juniper-recurrence 0.5.0, the published release, predates it), so no expect_operation_id is sent and a predict cannot prove it scored this run's model."
                log.warning("POST /v1/train returned no usable operation_id (a service older than W1.5); predict will not send expect_operation_id")

        if train_ok:
            if config["predict"]["enabled"]:
                predict_body: Dict[str, Any] = {"dataset": {"dataset_id": dataset_id, "split": config["predict"]["from_dataset_split"]}}
                # W1.5 (F-CON1 / F-CON2): score this run's model or nothing. Only an id the train
                # response actually carried is sent, so an older service is never sent the key.
                if operation["operation_id"] is not None:
                    predict_body[EXPECT_OPERATION_ID_KEY] = operation["operation_id"]
                operation["expect_operation_id_sent"] = EXPECT_OPERATION_ID_KEY in predict_body
                predict_payload = _aux_phase("predict", ("POST", f"{app_url}/v1/predict"), predict_body, "predict_response.json")
                if isinstance(predict_payload, dict):
                    predict_shape = predict_payload.get("shape")
                    predict_full = predict_payload
                elif operation["expect_operation_id_sent"] and str(phases["predict"].get("error", "")).startswith("HTTP 409"):
                    operation["note"] = "predict was refused with 409 for expect_operation_id: the service's model is no longer this run's (another caller trained or restored after this run's train). phases.predict.error carries the service's detail."
            if config["crossval"]["enabled"]:
                crossval_body: Dict[str, Any] = {
                    "dataset": {"dataset_id": dataset_id},
                    "n_folds": config["crossval"]["n_folds"],
                    "scheme": config["crossval"]["scheme"],
                    **hyper,
                }
                if config["crossval"]["embargo"] is not None:
                    crossval_body["embargo"] = config["crossval"]["embargo"]
                if config["crossval"]["min_train"] is not None:
                    crossval_body["min_train"] = config["crossval"]["min_train"]
                crossval_payload = _aux_phase("crossval", ("POST", f"{app_url}/v1/crossval"), crossval_body, "crossval_response.json")
                if isinstance(crossval_payload, dict):
                    crossval_summary = {key: crossval_payload.get(key) for key in ("task_type", "n_folds", "eval_aggregate", "eval_std")}
                    crossval_full = crossval_payload
            if config["outputs"]["save_model"]:
                t0 = time.monotonic()
                _record_phase("save_model", "failed", PHASE_CUT_SHORT)
                model_path = results_dir / "model.npz"
                recurrence_launch, launch_note = _recurrence_launch_record(ports, app_url)
                if launch_note:
                    log.warning("save_model: %s", launch_note)
                if operation["operation_id"] is not None:
                    # juniper-ml#2211: persist the model this run scored; the service refuses (409) to
                    # save one it no longer holds, and no re-fit stands in for it.
                    save_model_record = _save_model_snapshot(app_url, operation["operation_id"], run_id, _snapshots_dir(recurrence_launch, run_dir), model_path, max_wall, launch_note=launch_note)
                    log.info("save_model: POST %s with expect_operation_id -> %s", SNAPSHOT_ROUTE, _mapping(save_model_record.get("snapshot")).get("id") or save_model_record.get("error"))
                    save_ok = bool(save_model_record.get("ok"))
                    save_error = str(save_model_record.get("error") or "").strip()
                    produced = save_model_record.get("model_path") is not None
                    failure = "save_model snapshot failed"
                else:
                    # No operation_id (a service older than W1.5), so no save can prove whose model it
                    # writes: re-fit instead. W1.9 (F-D4): the CLI the launcher served from, under its interpreter.
                    log.warning("save_model: POST /v1/train returned no usable operation_id, so the model cannot be saved by identity; re-fitting it with the CLI")
                    save_model_record = {"source": "refit", "reason": "POST /v1/train returned no usable operation_id (juniper-recurrence 0.5.0 predates it), so no snapshot save could prove it wrote this run's model; the launcher-recorded CLI fits a second model instead (save_model_rerun)."}
                    save_model_rerun = _save_model_rerun(config["train"], str(dataset_id), dataset_cfg["split"], data_url, model_path, launch=recurrence_launch, launch_note=launch_note)
                    parity = _mapping(save_model_rerun.get("parity"))
                    log.info("save_model: CLI %s (from %s); parity interpreter=%s model_version=%s", (save_model_rerun.get("cmd") or ["-"])[0], save_model_rerun.get("cli_source"), parity.get("interpreter", "not checked"), parity.get("model_version", "not checked"))
                    save_ok = bool(save_model_rerun.get("ok"))
                    save_error = str(save_model_rerun.get("error") or save_model_rerun.get("stderr_tail") or save_model_rerun.get("returncode")).strip()
                    produced = model_path.is_file()
                    failure = "save_model re-run failed"
                _phase("save_model", t0)
                if save_ok:
                    _record_phase("save_model", "ok")
                    if produced:
                        artifacts.append(model_path)
                else:
                    acceptance_reasons.append(f"{failure}: {save_error}")
                    _record_phase("save_model", "failed", save_error)
            # Set only now, from the phase records. It used to be set to `succeeded` BEFORE the
            # aux phases ran, so an exception the handlers below do not catch left `succeeded` on
            # the manifest of a run that never finished them.
            outcome = derive_recurrence_outcome(phases)
            if outcome == "degraded":
                log.error("outcome: degraded -- train succeeded but an enabled phase did not: %s", "; ".join(f"{name} {phases[name].get('status')}: {phases[name].get('error')}" for name in _incomplete_aux_phases(phases)))
        if config["outputs"]["plots"]:
            t0 = time.monotonic()
            plots_record, plot_errors, plot_paths = _render_recurrence_plots(config, plots_dir, dataset_response, data_url, train_summary, predict_full, crossval_full, f"{experiment_name} {run_id}")
            artifacts.extend(plot_paths)
            _phase("plots", t0)
            acceptance_reasons.extend(plot_errors)
        if train_ok:
            # R6 -- the plan's RECOMMENDED ruling, applied pending the Overtoad's: a `degraded` run exits
            # non-zero. Keyed on the outcome as well as on the reasons, so the exit code cannot drift
            # back to 0 if an aux-phase failure ever stops appending an acceptance reason.
            exit_code = EXIT_SUCCESS if outcome == "succeeded" and not acceptance_reasons else EXIT_ACCEPTANCE
        else:
            exit_code = EXIT_ACCEPTANCE
    except KeyboardInterrupt:
        outcome = "torn_down_early"
        acceptance_reasons.append("interrupted")
        exit_code = EXIT_ACCEPTANCE
        log.error("interrupted -- writing manifest with outcome torn_down_early")
    except DatasetCreateTimeout as exc:
        # W1.5 (F-D5): the dataset budget expired before train -- `timed_out`, like the wall budget
        # on train, and ahead of the ServiceUnreachable arm it subclasses. train stays not_reached.
        outcome = "timed_out"
        acceptance_reasons.append(f"outcome: timed_out -- {exc}")
        exit_code = EXIT_ACCEPTANCE
        log.error("%s -- outcome: timed_out", exc)
    except RunFailed as exc:
        outcome = "failed"
        acceptance_reasons.append(str(exc))
        exit_code = EXIT_RUN_FAILED
        log.error("%s", exc)
    except ServiceUnreachable as exc:
        if "dataset_create" in timings:
            outcome = "torn_down_early"
            acceptance_reasons.append(f"service became unreachable mid-run: {exc}")
            exit_code = EXIT_UNREACHABLE
            log.error("%s", exc)
        else:
            acceptance_reasons.append(f"service unreachable during bring-up: {exc}")
            raise
    finally:
        timings["total"] = round(time.monotonic() - total_t0, 3)
        manifest = {
            "schema": MANIFEST_SCHEMA,
            "run_id": run_id,
            "suite_id": None,
            "cell_id": None,
            "experiment": {"name": experiment_name, "description": config["experiment"]["description"]},
            "config_sha256": config_sha,
            "config_path": str(config_path),
            "config_copy_path": str(config_copy),
            # Non-fatal config findings (e.g. the max_epochs/output_epochs budget split) travel
            # with the run's evidence rather than living only in a log nobody re-reads.
            "validation_warnings": config.get("validation_warnings", []),
            "dataset": {
                "dataset_id": dataset_response.get("dataset_id"),
                "generator": generator,
                "version": generator_entry.get("version") or _mapping(dataset_response.get("meta")).get("generator_version"),
                "params": config["dataset"]["params"],
                "split": dataset_cfg["split"],
                "meta": dataset_response.get("meta"),
            },
            "git": probe_git_repos(Path(args.ecosystem_root).expanduser() if args.ecosystem_root else Path(__file__).resolve().parents[2].parent),
            "packages": probe_packages(),
            "environment": _environment_probe(),
            "seeds": {"experiment": config["experiment"]["seed"], "dataset": config["dataset"]["params"].get("seed")},
            "ports": ports,
            "service_urls": {"data": data_url, "recurrence": app_url},
            "timings": timings,
            "outcome": outcome,
            # W0.3: what each phase did -- the record `outcome` is derived from, and what
            # run_suite prints for a degraded cell (`degraded (crossval failed: ...)`).
            "phases": phases,
            # W1.5: the X-Request-ID the train sent, the operation_id it returned, whether predict
            # carried it back as expect_operation_id, and a note when that chain is incomplete.
            "operation": operation,
            "acceptance": {"ok": exit_code == EXIT_SUCCESS, "reasons": acceptance_reasons},
            "completion_reason": None,
            "drive_loop": {},
            "metrics_scraped": _metrics_scraped(run_dir, run_id, bool(ports.get("grafana_bridge", False))),
            "g6_shape_check": None,
            "collect_errors": collect_errors,
            "snapshot": None,
            "train": None if train_summary is None else {key: train_summary.get(key) for key in ("final_metrics", "n_epochs", "stopped_reason", "dataset")},
            "predict": None if predict_shape is None else {"shape": predict_shape},
            "crossval": crossval_summary,
            "save_model": save_model_record,
            "save_model_rerun": save_model_rerun,
            "artifacts": _relative_artifacts(run_dir, artifacts),
            "driver": {
                "wave": DRIVER_WAVE,
                "poll_interval": args.poll_interval,
                "stall_seconds": args.stall_seconds,
                "max_wall_seconds": max_wall,
                "dataset_create_timeout_seconds": dataset_budget,
                "metric_families": list(METRIC_FAMILIES),
                "plots": plots_record,
            },
        }
        # The normalized config drops the YAML ``service:`` block (load_config only validates it); the
        # raw one keeps it, and stats need its ``default_theta`` to say where an unset θ came from.
        _emit_stats(manifest, results_dir, run_dir, artifacts, "recurrence", train_summary=train_summary, crossval=crossval_full, train_config=config["train"], service_config=(config.get("raw") or {}).get("service"), **target_inputs)
        # Q-1: same artifact on this path. The service half is recorded as unavailable with
        # a reason rather than omitted -- recurrence exposes no training-parameters
        # endpoint, and "there is nothing to read" must be legible as a fact, not a gap.
        resolved_path = write_resolved_config(config_dir, config, run_id, "recurrence", app_url)
        if resolved_path is not None:
            manifest["config_resolved_path"] = str(resolved_path)
        manifest_path = run_dir / "manifest.json"
        try:
            _write_json(manifest_path, manifest)
        except OSError as exc:
            log.error("cannot write %s: %s", manifest_path, exc)

    _print_summary(run_id, experiment_name, generator, dataset_response, outcome, exit_code, acceptance_reasons, timings, {}, run_dir, kind="recurrence", phases=phases)
    return exit_code


def _print_summary(
    run_id: str,
    experiment_name: str,
    generator: str,
    dataset_response: Dict[str, Any],
    outcome: str,
    exit_code: int,
    reasons: List[str],
    timings: Dict[str, float],
    loop_stats: Dict[str, Any],
    run_dir: Path,
    kind: str = "cascor",
    phases: Optional[Dict[str, Any]] = None,
) -> None:
    print("=" * 68)
    print(f"run_experiment summary -- {run_id}")
    print("=" * 68)
    print(f"experiment : {experiment_name} ({kind})")
    print(f"dataset    : {generator} dataset_id={dataset_response.get('dataset_id')}")
    print(f"outcome    : {outcome}   exit={exit_code}")
    if phases:
        rendered = " ".join(f"{name}={_mapping(record).get('status')}" for name, record in phases.items())
        print(f"phases     : {rendered}")
    if reasons:
        print(f"reasons    : {'; '.join(reasons)}")
    if loop_stats:
        print(f"drive      : polls={loop_stats.get('polls')} final_epoch={loop_stats.get('final_epoch')} wall={loop_stats.get('wall_seconds')}s sampling_errors={loop_stats.get('metrics_sampling_errors')}")
    print(f"timings    : {json.dumps(timings, sort_keys=True)}")
    print(f"manifest   : {run_dir / 'manifest.json'}")
    print(f"artifacts  : {run_dir / 'artifacts'}")
    print("=" * 68)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="run_experiment.py",
        description="Drive a single experiment run against a per-run stack from util/experiment_stack.bash (cascor + recurrence service paths).",
    )
    parser.add_argument("--config", required=True, help="experiment YAML (SS5.4 cascor / SS5.5 recurrence schema)")
    parser.add_argument("--run-dir", required=True, help="the launcher's RUN_DIR (SS6.4; must exist)")
    parser.add_argument("--data-url", default=None, help="juniper-data base URL (default: RUN_DIR/ports.json)")
    parser.add_argument("--cascor-url", default=None, help="cascor base URL (default: RUN_DIR/ports.json)")
    parser.add_argument("--recurrence-url", default=None, help="recurrence base URL (default: RUN_DIR/ports.json)")
    parser.add_argument("--poll-interval", type=float, default=DEFAULT_POLL_INTERVAL, help=f"status/metrics poll interval seconds (default {DEFAULT_POLL_INTERVAL})")
    parser.add_argument("--stall-seconds", type=float, default=DEFAULT_STALL_SECONDS, help=f"Q-2 stall threshold: no current_epoch progress for this long -> outcome stalled (default {DEFAULT_STALL_SECONDS})")
    parser.add_argument("--max-wall-seconds", type=float, default=None, help=f"Q-2 wall-clock budget override (CLI > YAML outputs.max_wall_seconds > {DEFAULT_MAX_WALL_SECONDS})")
    parser.add_argument(
        "--dataset-create-timeout-seconds",
        type=_positive_seconds_arg,
        default=None,
        help=f"W1.5 budget for POST /v1/datasets, separate from the wall budget (CLI > YAML outputs.dataset_create_timeout_seconds > {DEFAULT_DATASET_CREATE_TIMEOUT_SECONDS})",
    )
    parser.add_argument("--health-timeout", type=float, default=DEFAULT_HEALTH_TIMEOUT, help=f"health-wait bound per service in seconds (default {DEFAULT_HEALTH_TIMEOUT})")
    parser.add_argument("--ecosystem-root", default=None, help="override the ecosystem root for SS13.4 git provenance probing")
    parser.add_argument("--verbose", action="store_true", help="debug logging on stderr")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:  # argparse exits 2 on usage errors already
        return int(exc.code or 0)
    run_dir = Path(args.run_dir).expanduser()
    handlers = _setup_logging(run_dir if run_dir.is_dir() else None, args.verbose)
    try:
        return run(args)
    except ConfigError as exc:
        log.error("%s", exc)
        return EXIT_MISUSE
    except ServiceUnreachable as exc:
        log.error("%s", exc)
        return EXIT_UNREACHABLE
    except RunFailed as exc:
        log.error("%s", exc)
        return EXIT_RUN_FAILED
    finally:
        _teardown_logging(handlers)


if __name__ == "__main__":
    sys.exit(main())
