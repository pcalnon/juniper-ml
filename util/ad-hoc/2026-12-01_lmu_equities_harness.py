#!/usr/bin/env python3
"""
In-process LMU x equities cross-validation harness: a replica of juniper-recurrence's POST /v1/crossval with richer
out-of-sample metrics and opt-in (harness-only) architecture prototypes.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-01
Status: ad-hoc -- investigation (LMU equities skill study)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md

WHAT IS REPLICATED (and checked by the `parity` subcommand against stored service responses):

* the pool: ``sequence_data_from_arrays(arrays, "trainval")`` after ``validate_npz_contract`` -- what
  ``juniper_recurrence.data.load_sequence_data`` does with ``split=POOL_SPLIT``;
* the folds: ``juniper_recurrence._folds.build_folds`` (the route's own function);
* the model: ``juniper_recurrence._readout.build_lmu_regressor`` (the route's own factory);
* the loop: the same slicing and calls as ``juniper_model_core.crossval.cross_validate`` (fit on the train slice
  with the sliced aux arrays, predict on the eval slice with the sliced aux arrays), and the per-fold metrics
  of ``juniper_recurrence_model.model._regression_metrics``. The loop is re-implemented (not called) only so the
  per-row predictions can be kept; `parity` proves the fold metrics are identical to the service's.

WHAT IS NOT THE SERVICE (every key under ``proto`` in a config; absent or default = service behaviour):

* ``alignment: current`` -- the memory read at the window's last step includes the last observation. The service
  integrates ``u[k-1]`` over ``(t[k-1], t[k]]`` (``VariableStepLMUMemory.rollout_batch``), so the state it reads at
  step ``L-1`` holds ``u[0..L-2]`` and never the final row. ``current`` integrates ``u[k]`` over the same interval
  (a daily bar summarises the interval that ends at its date); the first row then drops out instead.
* ``features`` -- per-window feature transforms computed from the window alone (no cross-window statistic, so no
  look-ahead): ``raw`` (service), ``window_z``, ``logrel``, ``returns``, ``returns_min``, ``ret_range``, ``absret``,
  ``absret_range`` (see ``transform_features``).
* ``feature_subset`` -- column indices kept after the transform.
* ``theta_multipliers`` -- several memories, each at ``m * theta`` (theta as the service resolves it), concatenated.
* ``gamma_scale`` -- the RFF bandwidth is ``scale * median-heuristic gamma`` (the service offers the median or a
  fixed float only).
* ``target`` -- ``y`` (service), ``abs`` (|next-day log return|, a volatility positive control), ``sq``.

Usage (run with the recurrence env's interpreter; the script pins BLAS to one thread per process unless told):

    PY=/opt/miniforge3/envs/JuniperCascor1/bin/python
    $PY util/ad-hoc/2026-12-01_lmu_equities_harness.py registry --harcot-study DIR --out reports/.../datasets.json
    $PY util/ad-hoc/2026-12-01_lmu_equities_harness.py parity --harcot-study DIR --out reports/.../parity.jsonl
    $PY util/ad-hoc/2026-12-01_lmu_equities_harness.py sweep --registry R.json --grid G.json --out results.jsonl --workers 12

Exit codes: 0 ok; 1 parity mismatch or a task error; 2 misuse.
"""

from __future__ import annotations

import os
import sys


def _early_blas_threads(argv: list[str]) -> None:
    """Pin BLAS threads BEFORE numpy is imported (``--blas-threads N``, default 1)."""
    n = "1"
    for i, token in enumerate(argv):
        if token == "--blas-threads" and i + 1 < len(argv):
            n = argv[i + 1]
        elif token.startswith("--blas-threads="):
            n = token.split("=", 1)[1]
    if n != "native":
        for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
            os.environ[var] = n


_early_blas_threads(sys.argv)

import argparse  # noqa: E402
import glob  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import platform  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from dataclasses import dataclass  # noqa: E402
from typing import Any  # noqa: E402

import numpy as np  # noqa: E402
import yaml  # noqa: E402
from juniper_data_client import validate_npz_contract  # noqa: E402
from juniper_recurrence._folds import build_folds  # noqa: E402
from juniper_recurrence._readout import build_lmu_regressor, readout_diagnostics  # noqa: E402
from juniper_recurrence_model import LMURegressor, sequence_data_from_arrays  # noqa: E402
from juniper_recurrence_model import readouts as model_readouts  # noqa: E402
from juniper_recurrence_model.units.lmu_varstep import VariableStepLMUMemory  # noqa: E402

HARNESS_VERSION = "0.1.0"

#: EQUITIES_FEATURE_COLUMNS of juniper-data (juniper_data/generators/equities/defaults.py), in order.
FEATURE_NAMES = (
    "open",
    "high",
    "low",
    "close",
    "volume",
    "week52_high",
    "week52_low",
    "total_shares",
    "market_cap",
    "cost_basis",
    "dividend",
    "split_ratio",
    "days_since_week52_high",
    "days_since_week52_low",
    "days_since_report",
)
_O, _H, _L, _C, _V, _W52H, _W52L, _SH, _MC, _CB, _DIV, _SPLIT, _DSH, _DSL, _DSR = range(15)

#: Universe names of the study (note sections A.4): development D and the pre-registered confirmation universes.
UNIVERSE_NAMES = {
    frozenset({"AAPL"}): "aapl",
    frozenset({"AAPL", "MSFT", "GOOGL", "AMZN", "NVDA"}): "megacap5",
    frozenset({"JPM", "XOM", "JNJ", "PG", "CAT"}): "sector5",
    frozenset({"KO", "HD", "UNH", "NEE", "ORCL"}): "c1",
    frozenset({"WMT", "CSCO", "MRK", "HON", "PEP"}): "c2",
}

#: The service's /v1/crossval request defaults for the protocol keys (schemas.CrossValRequest).
PROTOCOL_DEFAULTS = {"n_folds": 5, "scheme": "expanding", "embargo": None, "min_train": None, "embargo_days": None}
MODEL_KEYS = ("readout", "ridge", "d", "theta", "rff_features", "rff_gamma", "mlp_hidden", "mlp_weight_decay", "mlp_lr", "mlp_max_epochs", "mlp_patience")
PROTO_DEFAULTS = {"alignment": "previous", "features": "raw", "feature_subset": None, "theta_multipliers": None, "gamma_scale": None, "target": "y", "std_guard": None, "null_abstain": False, "const_guard": None, "clamp": False}
#: The harcot base config's service default_ridge (conf/base/recurrence-equities.yaml); only reached by a
#: linear request that omits ``ridge``, which no grid here does.
DEFAULT_RIDGE = "gcv"


# --------------------------------------------------------------------------------------------------------------------
# provenance
# --------------------------------------------------------------------------------------------------------------------


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _git_head(path: str) -> dict[str, Any] | None:
    """The commit and branch of the checkout holding ``path`` (an editable install), or None outside a checkout."""
    import subprocess

    try:
        head = subprocess.run(["git", "-C", path, "rev-parse", "HEAD"], capture_output=True, text=True, check=True, timeout=20).stdout.strip()
        branch = subprocess.run(["git", "-C", path, "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True, text=True, check=True, timeout=20).stdout.strip()
        # --no-optional-locks: a plain `git status` refreshes and REWRITES the other checkout's index under index.lock,
        # which can fail a concurrent session's commit there (git-status(1), "BACKGROUND REFRESH"; round-2 lane b)
        dirty = bool(subprocess.run(["git", "--no-optional-locks", "-C", path, "status", "--porcelain", "--", "."], capture_output=True, text=True, check=True, timeout=20).stdout.strip())
    except (OSError, subprocess.SubprocessError):
        return None
    return {"commit": head, "branch": branch, "dirty": dirty}


def _dist_version(name: str) -> str | None:
    from importlib.metadata import PackageNotFoundError, version

    try:
        return version(name)
    except PackageNotFoundError:
        return None


def code_fingerprint() -> dict[str, Any]:
    """Where the model / app code came from, and a hash of the source files that decide every number."""
    import juniper_model_core
    import juniper_recurrence
    import juniper_recurrence_model

    files = []
    portable = hashlib.sha256()  # module-relative paths (round-1 lane D #6): recomputable on another host
    git = {}
    for mod in (juniper_recurrence_model, juniper_recurrence, juniper_model_core):
        root = os.path.dirname(mod.__file__)
        mod_files = sorted(glob.glob(os.path.join(root, "**", "*.py"), recursive=True))
        files += mod_files
        for path in mod_files:
            portable.update(f"{mod.__name__}/{os.path.relpath(path, root)}".encode())
            portable.update(sha256_file(path).encode())
        git[mod.__name__] = _git_head(root)
    h = hashlib.sha256()
    for path in files:
        h.update(path.encode())
        h.update(sha256_file(path).encode())
    from importlib.metadata import version

    return {
        "harness_version": HARNESS_VERSION,
        "harness_sha256": sha256_file(os.path.abspath(__file__)),
        "juniper_recurrence_model": {"version": version("juniper-recurrence-model"), "path": os.path.dirname(juniper_recurrence_model.__file__)},
        "juniper_recurrence": {"version": version("juniper-recurrence"), "path": os.path.dirname(juniper_recurrence.__file__)},
        "juniper_model_core": {"version": version("juniper-model-core"), "path": os.path.dirname(juniper_model_core.__file__)},
        "numpy": np.__version__,
        "python": platform.python_version(),
        "source_tree_sha256": h.hexdigest(),
        "source_tree_sha256_portable": portable.hexdigest(),
        "juniper_data_client": _dist_version("juniper-data-client"),
        "git": git,
        "blas_threads": os.environ.get("OPENBLAS_NUM_THREADS", "native"),
    }


# --------------------------------------------------------------------------------------------------------------------
# data
# --------------------------------------------------------------------------------------------------------------------


def load_arrays(npz_path: str) -> dict[str, np.ndarray]:
    with np.load(npz_path, allow_pickle=False) as z:
        arrays = {k: z[k] for k in z.files}
    validate_npz_contract(arrays)
    return arrays


def _safe_log_ratio(num: np.ndarray, den: np.ndarray) -> np.ndarray:
    ok = (num > 0) & (den > 0)
    out = np.zeros(np.broadcast(num, den).shape, dtype=float)
    np.log(np.where(ok, num, 1.0) / np.where(ok, den, 1.0), out=out, where=ok)
    return out


def transform_features(X: np.ndarray, mode: str) -> np.ndarray:
    """Per-window feature transforms (each uses only the window's own rows: no look-ahead, no cross-window statistic)."""
    X = np.asarray(X, dtype=float)
    if mode == "raw":
        return X
    if mode == "window_z":
        mean = X.mean(axis=1, keepdims=True)
        std = X.std(axis=1, keepdims=True)
        return (X - mean) / np.where(std > 0, std, 1.0)
    close = X[:, :, _C]
    close_last = close[:, -1:]
    if mode == "logrel":
        out = np.empty_like(X)
        for col in (_O, _H, _L, _C, _W52H, _W52L, _CB):
            out[:, :, col] = _safe_log_ratio(X[:, :, col], close_last)
        vol = X[:, :, _V]
        out[:, :, _V] = _safe_log_ratio(vol, vol.mean(axis=1, keepdims=True))
        for col in (_SH, _MC):
            out[:, :, col] = _safe_log_ratio(X[:, :, col], X[:, -1:, col])
        out[:, :, _DIV] = X[:, :, _DIV] / np.where(close_last > 0, close_last, 1.0)
        out[:, :, _SPLIT] = X[:, :, _SPLIT]
        for col in (_DSH, _DSL, _DSR):
            out[:, :, col] = X[:, :, col] / 252.0
        return out
    prev_close = np.concatenate([X[:, :1, _O], close[:, :-1]], axis=1)  # the first row's "previous close" is its open
    ret = _safe_log_ratio(close, prev_close)
    if mode == "returns_min":
        return ret[:, :, None]
    rng = _safe_log_ratio(X[:, :, _H], X[:, :, _L])
    if mode == "ret_range":
        return np.stack([ret, rng], axis=2)
    if mode == "absret":  # the volatility benchmark's input: |close-to-close log return| per step
        return np.abs(ret)[:, :, None]
    if mode == "absret_range":
        return np.stack([np.abs(ret), rng], axis=2)
    if mode == "returns":
        body = _safe_log_ratio(close, X[:, :, _O])
        vol = X[:, :, _V]
        lvol = _safe_log_ratio(vol, vol.mean(axis=1, keepdims=True))
        to_hi = _safe_log_ratio(close, X[:, :, _W52H])
        to_lo = _safe_log_ratio(close, X[:, :, _W52L])
        return np.stack([ret, rng, body, lvol, to_hi, to_lo, X[:, :, _DSH] / 252.0, X[:, :, _DSL] / 252.0], axis=2)
    raise ValueError(f"unknown features mode {mode!r}")


def transform_target(y: np.ndarray, mode: str) -> np.ndarray:
    if mode == "y":
        return y
    if mode == "abs":
        return np.abs(y)
    if mode == "sq":
        return y**2
    raise ValueError(f"unknown target mode {mode!r}")


# --------------------------------------------------------------------------------------------------------------------
# prototype model pieces (harness-only)
# --------------------------------------------------------------------------------------------------------------------


def standardize_fit_guarded(M: np.ndarray, rel_tol: float | None) -> tuple[np.ndarray, np.ndarray]:
    """``readouts._standardize_fit`` with an optional RELATIVE zero-variance guard (prototype ``std_guard``).

    The service treats a column as constant only when its train-fold std is exactly 0. A feature that is constant over
    a training fold (e.g. a 52-week low that set no new low) gives LMU memory columns whose std is rounding noise
    (~1e-12), which that guard misses; standardising by it puts eval rows ~1e10 sigma out of support. With
    ``rel_tol`` set, a column whose std is at most ``rel_tol`` times its largest magnitude is treated as constant
    (std := 1, so it centres to ~0 and carries no weight). ``rel_tol=None`` is the service's guard, exactly.
    """
    mean, std = model_readouts._standardize_fit(M)
    if rel_tol is None:
        return mean, std
    raw_std = M.std(axis=0)
    magnitude = np.max(np.abs(M), axis=0)
    near_constant = raw_std <= rel_tol * np.where(magnitude > 0, magnitude, 1.0)
    return mean, np.where(near_constant, 1.0, std)


def _abstain(coef: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Intercept-only coefficients in the ``[block | extra | 1]`` layout: every weight 0, the bias the train mean."""
    out = np.zeros_like(coef)
    out[-1, :] = np.asarray(y, dtype=float).mean(axis=0)
    return out


class GuardedLinearReadout(model_readouts.LinearReadout):
    """``LinearReadout`` with the prototypes ``std_guard``, ``null_abstain`` and ``clamp`` (all off = the service's fit
    exactly). ``clamp`` holds every column of the (standardised) block to its training-fold range at predict time,
    so an out-of-support eval row is predicted at the edge of the training data instead of extrapolated."""

    def __init__(self, ridge: Any = 0.0, *, rel_tol: float | None = None, null_abstain: bool = False, clamp: bool = False) -> None:
        super().__init__(ridge=ridge)
        self.rel_tol = rel_tol
        self.null_abstain = bool(null_abstain)
        self.clamp = bool(clamp)
        self._lo: np.ndarray | None = None
        self._hi: np.ndarray | None = None

    def _block(self, M):
        block = super()._block(M)
        if self.clamp and self._lo is not None:
            block = np.clip(block, self._lo, self._hi)
        return block

    def _set_range(self, M) -> None:
        self._lo = self._hi = None
        if self.clamp:
            train_block = super()._block(M)
            self._lo, self._hi = train_block.min(axis=0), train_block.max(axis=0)

    def fit(self, M, extra, y, *, M_val=None, extra_val=None, y_val=None, random_seed=None):  # noqa: D401 - mirrors LinearReadout.fit
        self._mean = self._std = None
        self._lo = self._hi = None
        self.gcv_at_edge_ = self.null_model_ = None
        if isinstance(self.ridge, str):
            if self.ridge != "gcv":
                raise ValueError(f"unknown ridge mode {self.ridge!r}")
            self._mean, self._std = standardize_fit_guarded(M, self.rel_tol)
            self._set_range(M)
            features = np.concatenate([self._block(M), extra], axis=1)
            selection = model_readouts._gcv_select(features, y)
            self._coef, self.ridge = selection.coef, selection.ridge
            self.gcv_at_edge_, self.null_model_ = selection.at_edge, selection.null_model
            if self.null_abstain and selection.null_model:
                self._coef = _abstain(self._coef, y)
            return
        if self.ridge > 0.0:
            self._mean, self._std = standardize_fit_guarded(M, self.rel_tol)
            self._set_range(M)
            self._coef = model_readouts._ridge_solve(self._design(M, extra), y, float(self.ridge))
        else:
            self._set_range(M)
            self._coef, *_ = np.linalg.lstsq(self._design(M, extra), y, rcond=None)


@dataclass(frozen=True)
class GuardedLinearSpec:
    ridge: Any
    rel_tol: float | None
    null_abstain: bool
    clamp: bool = False
    kind = "linear"

    def make(self) -> GuardedLinearReadout:
        return GuardedLinearReadout(ridge=self.ridge, rel_tol=self.rel_tol, null_abstain=self.null_abstain, clamp=self.clamp)


class ScaledGammaRFFReadout(model_readouts.RFFReadout):
    """``RFFReadout`` with ``gamma = scale * (median-heuristic or fixed) gamma`` and the prototype ``std_guard`` /
    ``null_abstain``; ``scale=1.0``, no guard and no abstention is the service's fit exactly (``fast-check``)."""

    def __init__(self, *, gamma_scale: float = 1.0, rel_tol: float | None = None, null_abstain: bool = False, clamp: bool = False, **kw: Any) -> None:
        super().__init__(**kw)
        self.gamma_scale = float(gamma_scale)
        self.rel_tol = rel_tol
        self.null_abstain = bool(null_abstain)
        self.clamp = bool(clamp)
        self._lo: np.ndarray | None = None
        self._hi: np.ndarray | None = None

    def _phi(self, M):
        mz = (M - self._mean) / self._std
        if self.clamp and self._lo is not None:
            mz = np.clip(mz, self._lo, self._hi)
        d_out = self._W.shape[1]
        return np.sqrt(2.0 / d_out) * np.cos(mz @ self._W + self._b)

    def fit(self, M, extra, y, *, M_val=None, extra_val=None, y_val=None, random_seed=None):  # noqa: D401 - mirrors RFFReadout.fit
        rng = np.random.default_rng(random_seed)
        n, p = M.shape
        self._mean, self._std = standardize_fit_guarded(M, self.rel_tol)
        mz = (M - self._mean) / self._std
        self._lo, self._hi = (mz.min(axis=0), mz.max(axis=0)) if self.clamp else (None, None)
        base_gamma = model_readouts._median_gamma(mz, rng) if self.gamma == "median" else float(self.gamma)
        gamma = base_gamma * self.gamma_scale
        self.gamma = gamma
        d_out = min(self.n_features_out, n)
        self._W = rng.normal(0.0, gamma, size=(p, d_out))
        self._b = rng.uniform(0.0, 2.0 * np.pi, size=d_out)
        phi = np.sqrt(2.0 / d_out) * np.cos(mz @ self._W + self._b)
        self.gcv_at_edge_ = self.null_model_ = None
        if isinstance(self.ridge, str):
            selection = model_readouts._gcv_select(np.concatenate([phi, extra], axis=1), y)
            self._beta, self.ridge = selection.coef, selection.ridge
            self.gcv_at_edge_, self.null_model_ = selection.at_edge, selection.null_model
            if self.null_abstain and selection.null_model:
                self._beta = _abstain(self._beta, y)
        elif self.ridge > 0.0:
            self._beta = model_readouts._ridge_solve(model_readouts._assemble_design(phi, extra), y, float(self.ridge))
        else:
            self._beta, *_ = np.linalg.lstsq(model_readouts._assemble_design(phi, extra), y, rcond=None)


@dataclass(frozen=True)
class ScaledGammaRFFSpec:
    n_features_out: int
    ridge: Any
    gamma_scale: float = 1.0
    gamma: Any = "median"
    rel_tol: float | None = None
    null_abstain: bool = False
    clamp: bool = False
    kind = "rff"

    def make(self) -> ScaledGammaRFFReadout:
        return ScaledGammaRFFReadout(n_features_out=self.n_features_out, gamma=self.gamma, ridge=self.ridge, gamma_scale=self.gamma_scale, rel_tol=self.rel_tol, null_abstain=self.null_abstain, clamp=self.clamp)


def aligned_input(X: np.ndarray, alignment: str) -> np.ndarray:
    """The drive the memory integrates: the window itself (``previous``, the service) or shifted one row (``current``)."""
    X = np.asarray(X, dtype=float)
    if alignment == "current":
        return np.concatenate([X[:, 1:, :], X[:, -1:, :]], axis=1)  # u[k] drives (t[k-1], t[k]]; the last slot is never read
    return X


def const_columns(block_train: np.ndarray, x_train: np.ndarray, d: int, tol: float) -> tuple[np.ndarray, np.ndarray]:
    """Memory columns that are constant on the training fold to within rounding, judged against their FEATURE's scale.

    A feature that does not move during a training fold (a 52-week low with no new low) gives memory columns whose
    train std is rounding noise (1e-11 .. 1e-9 measured) -- noise relative to the input, but O(1) relative to the
    column's own magnitude, so no per-column test can see it. Column (feature f, order k) is constant when its train
    std is at most ``tol * max|x_train[..., f]|``. Returns (mask, train-fold column means).
    """
    n_features = x_train.shape[2]
    scale = np.max(np.abs(x_train), axis=(0, 1))
    col_feature = (np.arange(block_train.shape[1]) % (n_features * d)) // d
    mask = block_train.std(axis=0) <= tol * scale[col_feature]
    return mask, block_train.mean(axis=0)


class ProtoLMU(LMURegressor):
    """``LMURegressor`` with the harness-only ``alignment``, ``theta_multipliers`` and ``const_guard`` options (defaults = the service)."""

    def __init__(self, *, alignment: str = "previous", theta_multipliers: tuple[float, ...] | None = None, const_guard: float | None = None, **kw: Any) -> None:
        super().__init__(**kw)
        if alignment not in ("previous", "current"):
            raise ValueError(f"alignment must be 'previous' or 'current'; got {alignment!r}")
        self.alignment = alignment
        self.theta_multipliers = None if theta_multipliers is None else tuple(float(m) for m in theta_multipliers)
        self.const_guard = const_guard
        self._memories: list[VariableStepLMUMemory] | None = None
        self._const_mask: np.ndarray | None = None
        self._const_fill: np.ndarray | None = None
        self._fitting_block = False

    def fit(self, X, y, **kw):
        # The first _memory_block call inside fit is the TRAINING block; the const mask is learned there, once.
        self._const_mask = self._const_fill = None
        self._fitting_block = self.const_guard is not None
        try:
            return super().fit(X, y, **kw)
        finally:
            self._fitting_block = False

    def _raw_block(self, U, dt, readout_mask, seq_lengths):
        if self.theta_multipliers is None:
            return super()._memory_block(U, dt, readout_mask, seq_lengths)
        if self._memories is None:
            self._memories = [VariableStepLMUMemory(self.d, self.theta * m) for m in self.theta_multipliers]
        n, n_steps, n_features = U.shape
        if dt is None:
            dt = np.zeros((n, n_steps))
            dt[:, 1:] = 1.0
        idx = self._readout_index(n, n_steps, readout_mask, seq_lengths)
        blocks = []
        for memory in self._memories:
            trajectory = memory.rollout_batch(U, dt)
            blocks.append(trajectory[np.arange(n), idx].reshape(n, n_features * self.d))
        return np.concatenate(blocks, axis=1)

    def _memory_block(self, X, dt, readout_mask, seq_lengths):
        U = aligned_input(X, self.alignment)
        block = self._raw_block(U, dt, readout_mask, seq_lengths)
        if self.const_guard is None:
            return block
        if self._fitting_block and self._const_mask is None:
            self._const_mask, self._const_fill = const_columns(block, U, self.d, float(self.const_guard))
        if self._const_mask is not None and self._const_mask.any():
            block = block.copy()
            block[:, self._const_mask] = self._const_fill[self._const_mask]
        return block


def make_model(cfg: dict[str, Any]) -> LMURegressor:
    """The route's factory for a service config; the prototype classes when any ``proto`` key differs from its default."""
    model_kw = {k: cfg.get(k) for k in MODEL_KEYS}
    proto = {**PROTO_DEFAULTS, **(cfg.get("proto") or {})}
    service = build_lmu_regressor(**model_kw, default_ridge=DEFAULT_RIDGE)
    guard_or_abstain = proto["std_guard"] is not None or bool(proto["null_abstain"]) or bool(proto["clamp"])
    needs_proto_model = proto["alignment"] != "previous" or proto["theta_multipliers"] is not None or proto["gamma_scale"] is not None or guard_or_abstain or proto["const_guard"] is not None
    if not needs_proto_model:
        return service
    readout_spec = service._readout_spec
    if proto["gamma_scale"] is not None or (guard_or_abstain and readout_spec.kind == "rff"):
        if readout_spec.kind != "rff":
            raise ValueError("gamma_scale needs readout=rff")
        if proto["gamma_scale"] is not None and readout_spec.gamma != "median":
            raise ValueError("gamma_scale needs rff_gamma=median")
        readout_spec = ScaledGammaRFFSpec(n_features_out=readout_spec.n_features_out, ridge=readout_spec.ridge, gamma_scale=proto["gamma_scale"] if proto["gamma_scale"] is not None else 1.0, gamma=readout_spec.gamma, rel_tol=proto["std_guard"], null_abstain=bool(proto["null_abstain"]), clamp=bool(proto["clamp"]))
    elif guard_or_abstain and readout_spec.kind == "linear":
        readout_spec = GuardedLinearSpec(ridge=readout_spec.ridge, rel_tol=proto["std_guard"], null_abstain=bool(proto["null_abstain"]), clamp=bool(proto["clamp"]))
    elif guard_or_abstain:
        raise ValueError(f"std_guard / null_abstain are prototyped for the linear and rff readouts, not {readout_spec.kind!r}")
    if readout_spec.kind == "linear" and not isinstance(readout_spec, GuardedLinearSpec):
        return ProtoLMU(d=service.d, theta=service.theta, ridge=readout_spec.ridge, alignment=proto["alignment"], theta_multipliers=proto["theta_multipliers"], const_guard=proto["const_guard"])
    return ProtoLMU(d=service.d, theta=service.theta, readout=readout_spec, alignment=proto["alignment"], theta_multipliers=proto["theta_multipliers"], const_guard=proto["const_guard"])


# --------------------------------------------------------------------------------------------------------------------
# metrics
# --------------------------------------------------------------------------------------------------------------------


def regression_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    """Exactly ``juniper_recurrence_model.model._regression_metrics`` (r2 against the EVAL slice's own mean)."""
    err = y_pred - y_true
    mse = float(np.mean(err**2))
    mae = float(np.mean(np.abs(err)))
    ss_res = float(np.sum(err**2))
    ss_tot = float(np.sum((y_true - y_true.mean(axis=0)) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    return {"mse": mse, "rmse": mse**0.5, "mae": mae, "r2": r2, "loss": mse}


def _rankdata(a: np.ndarray) -> np.ndarray:
    order = np.argsort(a, kind="stable")
    ranks = np.empty(len(a), dtype=float)
    ranks[order] = np.arange(len(a), dtype=float)
    # average ties
    sorted_a = a[order]
    i = 0
    while i < len(a):
        j = i
        while j + 1 < len(a) and sorted_a[j + 1] == sorted_a[i]:
            j += 1
        if j > i:
            ranks[order[i : j + 1]] = (i + j) / 2.0
        i = j + 1
    return ranks


def _corr(a: np.ndarray, b: np.ndarray) -> float | None:
    if len(a) < 3 or np.std(a) == 0 or np.std(b) == 0:
        return None
    return float(np.corrcoef(a, b)[0, 1])


def newey_west_t(series: np.ndarray, lag: int | None = None) -> tuple[float | None, int]:
    """t-statistic of the mean of ``series`` with a Newey-West (Bartlett) HAC variance; lag = floor(4 (T/100)^(2/9))
    unless given (the ``dm-lags`` subcommand's sensitivity check)."""
    x = np.asarray(series, dtype=float)
    t_len = len(x)
    if t_len < 10:
        return None, 0
    if lag is None:
        lag = int(math.floor(4.0 * (t_len / 100.0) ** (2.0 / 9.0)))
    xc = x - x.mean()
    var = float(np.dot(xc, xc)) / t_len
    for k in range(1, lag + 1):
        w = 1.0 - k / (lag + 1.0)
        var += 2.0 * w * float(np.dot(xc[k:], xc[:-k])) / t_len
    if var <= 0:
        return None, lag
    return float(x.mean() / math.sqrt(var / t_len)), lag


def pooled_metrics(rows: dict[str, np.ndarray]) -> dict[str, Any]:
    y, p, m = rows["y"], rows["pred"], rows["train_mean"]
    sse = float(np.sum((y - p) ** 2))
    sse_mean = float(np.sum((y - m) ** 2))
    sse_zero = float(np.sum(y**2))
    sst = float(np.sum((y - y.mean()) ** 2))
    nz = y != 0
    out: dict[str, Any] = {
        "n": int(len(y)),
        "r2_pooled": 1.0 - sse / sst if sst > 0 else None,
        "r2_os_vs_trainmean": 1.0 - sse / sse_mean if sse_mean > 0 else None,
        "r2_os_vs_zero": 1.0 - sse / sse_zero if sse_zero > 0 else None,
        "ic_pearson": _corr(p, y),
        "ic_spearman": _corr(_rankdata(p), _rankdata(y)),
        "hit_rate": float(np.mean(np.sign(p[nz]) == np.sign(y[nz]))) if nz.any() else None,
        "hit_rate_trainmean": float(np.mean(np.sign(m[nz]) == np.sign(y[nz]))) if nz.any() else None,
        "pred_std_over_y_std": float(np.std(p) / np.std(y)) if np.std(y) > 0 else None,
        "pred_mean": float(np.mean(p)),
        "y_mean": float(np.mean(y)),
    }
    # Diebold-Mariano style: squared-error loss differential vs the fold's train mean, summed per DATE (panel rows of
    # one date are cross-sectionally correlated), Newey-West t on the date series. t > 0 favours the model.
    dates = rows["date"]
    diff = (y - m) ** 2 - (y - p) ** 2
    order = np.argsort(dates, kind="stable")
    d_sorted, diff_sorted = dates[order], diff[order]
    uniq, starts = np.unique(d_sorted, return_index=True)
    per_date = np.add.reduceat(diff_sorted, starts) if len(starts) else np.zeros(0)
    t_stat, lag = newey_west_t(per_date)
    out["dm_t_vs_trainmean"] = t_stat
    out["dm_nw_lag"] = lag
    out["n_dates"] = int(len(uniq))
    # Per-fold IC, to see whether a pooled IC is carried by one fold.
    ics = []
    for f in np.unique(rows["fold"]):
        sel = rows["fold"] == f
        ics.append(_corr(p[sel], y[sel]))
    out["ic_per_fold"] = ics
    return out


# --------------------------------------------------------------------------------------------------------------------
# the cross-validation run
# --------------------------------------------------------------------------------------------------------------------


def prepare_pool(arrays: dict[str, np.ndarray], proto: dict[str, Any], split: str = "trainval"):
    seq = sequence_data_from_arrays(arrays, split)
    X = transform_features(seq.X, proto["features"])
    if proto["feature_subset"] is not None:
        X = X[:, :, list(proto["feature_subset"])]
    y = transform_target(np.asarray(seq.y, dtype=float), proto["target"])
    return seq, X, y


def final_memory_block(X: np.ndarray, dt: np.ndarray, d: int, theta: float) -> np.ndarray:
    """The readout-step memory ``M`` (n, F*d) for every window, computed as ``VariableStepLMUMemory.rollout_batch`` does.

    Same recursion, same operation order, but only the final step is projected out of the eigenbasis (the service
    projects every step and keeps the last). Rows are independent, so a block computed over the whole pool and
    sliced equals one computed on the slice; ``fast-check`` asserts both facts against the slow path, exactly.
    """
    memory = VariableStepLMUMemory(d, theta)
    u = np.asarray(X, dtype=float)
    dt = np.asarray(dt, dtype=float)
    n, n_steps, n_channels = u.shape
    lam = memory.lam[None, :]
    vinv_b = memory.VinvB[:, 0]
    p = np.zeros((n, memory.d, n_channels), dtype=np.complex128)
    for k in range(1, n_steps):
        z = lam * (dt[:, k][:, None] / memory.theta)
        ez = np.exp(z)
        with np.errstate(divide="ignore", invalid="ignore"):
            fac = np.expm1(z) / lam
        fac = np.where(np.abs(memory.lam)[None, :] < 1e-12, dt[:, k][:, None] / memory.theta, fac)
        gain = fac * vinv_b[None, :]
        p = ez[:, :, None] * p + gain[:, :, None] * u[:, k - 1, :][:, None, :]
    last = np.einsum("ij,njf->nif", memory.V, p).real.transpose(0, 2, 1)  # (n, F, d) -- the service's out[:, k] layout
    return last.reshape(n, n_channels * memory.d)


class _BlockCache:
    """Memory blocks of one pool, keyed by (theta, d, alignment, multipliers); per process."""

    def __init__(self, X: np.ndarray, dt: np.ndarray) -> None:
        self.X = X
        self.dt = dt
        self._cache: dict[tuple, np.ndarray] = {}

    def block(self, d: int, theta: float, alignment: str, multipliers: tuple[float, ...] | None) -> np.ndarray:
        key = (float(theta), int(d), alignment, multipliers)
        if key not in self._cache:
            X = self.X
            if alignment == "current":
                X = np.concatenate([X[:, 1:, :], X[:, -1:, :]], axis=1)
            if multipliers is None:
                self._cache[key] = final_memory_block(X, self.dt, d, theta)
            else:
                self._cache[key] = np.concatenate([final_memory_block(X, self.dt, d, theta * m) for m in multipliers], axis=1)
        return self._cache[key]


def _fast_fit_predict(cfg: dict[str, Any], proto: dict[str, Any], cache: _BlockCache, aux: dict[str, np.ndarray], y2: np.ndarray, train_idx: np.ndarray, eval_idx: np.ndarray):
    """``LMURegressor.fit`` + ``predict`` on cached memory blocks -- the same readout calls in the same order."""
    model = make_model(cfg)
    dt_train = aux["dt"][train_idx]
    theta = model.theta
    if theta is None:  # LMURegressor.fit's data-driven resolution, verbatim
        theta = float(np.median(np.sum(np.asarray(dt_train, dtype=float), axis=1)))
        theta = theta if theta > 0 else float(cache.X.shape[1])
    multipliers = getattr(model, "theta_multipliers", None)
    alignment = getattr(model, "alignment", "previous")
    block = cache.block(model.d, theta, alignment, multipliers)
    m_train, m_eval = block[train_idx], block[eval_idx]
    const_guard = getattr(model, "const_guard", None)
    if const_guard is not None:  # ProtoLMU._memory_block's const guard, on the cached block (same rows, same mask)
        mask, fill = const_columns(m_train, aligned_input(cache.X[train_idx], alignment), model.d, float(const_guard))
        if mask.any():
            m_train = m_train.copy()
            m_eval = m_eval.copy()
            m_train[:, mask] = fill[mask]
            m_eval[:, mask] = fill[mask]
        model._const_mask, model._const_fill = mask, fill
    uses_target_dt = "target_dt" in aux
    side_train = aux["target_dt"][train_idx].astype(float).reshape(-1, 1) if uses_target_dt else np.empty((len(train_idx), 0))
    side_eval = aux["target_dt"][eval_idx].astype(float).reshape(-1, 1) if uses_target_dt else np.empty((len(eval_idx), 0))
    model.theta = theta
    model._readout = model._readout_spec.make()
    model._readout.fit(m_train, side_train, y2[train_idx], M_val=None, extra_val=None, y_val=None, random_seed=model.random_seed)
    if model._readout.kind == "linear":
        model.ridge = model._readout.ridge
    train_metrics = regression_metrics(y2[train_idx], model._readout.predict(m_train, side_train))
    pred = model._readout.predict(m_eval, side_eval)
    return model, train_metrics, pred


def run_crossval(arrays: dict[str, np.ndarray], cfg: dict[str, Any], *, keep_predictions: bool = False, fast: bool = False, cache: _BlockCache | None = None) -> dict[str, Any]:
    proto = {**PROTO_DEFAULTS, **(cfg.get("proto") or {})}
    protocol = {**PROTOCOL_DEFAULTS, **{k: cfg[k] for k in PROTOCOL_DEFAULTS if k in cfg}}
    seq, X, y = prepare_pool(arrays, proto)
    folds, spec = build_folds(seq, n_folds=protocol["n_folds"], scheme=protocol["scheme"], embargo=protocol["embargo"], min_train=protocol["min_train"], embargo_days=protocol["embargo_days"])
    aux = {key: np.asarray(value) for key, value in seq.fit_kwargs().items()}
    if "seq_lengths" in aux and fast:
        raise ValueError("the fast path assumes no seq_lengths (the readout step is the last one)")
    y2 = y if y.ndim > 1 else y[:, None]
    if fast and cache is None:
        cache = _BlockCache(X, aux["dt"])
    fold_records = []
    rows: dict[str, list] = {"y": [], "pred": [], "train_mean": [], "date": [], "ticker": [], "fold": []}
    t0 = time.perf_counter()
    for fold_index, fold in enumerate(folds):
        train_idx = np.asarray(fold.train_idx)
        eval_idx = np.asarray(fold.eval_idx)
        if fast:
            model, train_final, pred = _fast_fit_predict(cfg, proto, cache, aux, y2, train_idx, eval_idx)
        else:
            model = make_model(cfg)
            fit_aux = {k: a[train_idx] for k, a in aux.items()}
            eval_aux = {k: a[eval_idx] for k, a in aux.items()}
            train_result = model.fit(X[train_idx], y2[train_idx], X_val=None, y_val=None, on_event=None, **fit_aux)
            train_final = dict(train_result.final_metrics)
            pred = model.predict(X[eval_idx], **eval_aux) if eval_aux else model.predict(X[eval_idx])
        pred = np.asarray(pred, dtype=float)
        eval_metrics = regression_metrics(y2[eval_idx], pred.reshape(y2[eval_idx].shape))
        diag = readout_diagnostics(model).model_dump()
        fold_records.append({"fold": fold_index, "n_train": int(len(train_idx)), "n_eval": int(len(eval_idx)), "train_metrics": train_final, "eval_metrics": eval_metrics, "diagnostics": diag})
        train_mean = float(np.mean(y2[train_idx]))
        rows["y"].append(y2[eval_idx][:, 0])
        rows["pred"].append(pred.reshape(-1))
        rows["train_mean"].append(np.full(len(eval_idx), train_mean))
        rows["date"].append(np.asarray(seq.window_end_date)[eval_idx] if seq.window_end_date is not None else eval_idx)
        rows["ticker"].append(np.asarray(seq.ticker_code)[eval_idx] if seq.ticker_code is not None else np.zeros(len(eval_idx), dtype=int))
        rows["fold"].append(np.full(len(eval_idx), fold_index))
    elapsed = time.perf_counter() - t0
    cat = {k: np.concatenate(v) for k, v in rows.items()}
    fold_r2 = np.array([f["eval_metrics"]["r2"] for f in fold_records])
    keys = fold_records[0]["eval_metrics"].keys()
    agg = {k: float(np.mean([f["eval_metrics"][k] for f in fold_records])) for k in keys}
    std = {k: float(np.std([f["eval_metrics"][k] for f in fold_records])) for k in keys}
    result = {
        "cv_r2": agg["r2"],
        "cv_r2_std": std["r2"],
        "eval_aggregate": agg,
        "eval_std": std,
        "fold_r2": fold_r2.tolist(),
        "folds": fold_records,
        "folding": dict(spec.__dict__),
        "pooled": pooled_metrics(cat),
        "pool_shape": list(X.shape),
        "seconds": elapsed,
    }
    if keep_predictions:
        result["_rows"] = {k: v.tolist() for k, v in cat.items()}
    return result


# --------------------------------------------------------------------------------------------------------------------
# registry / parity / sweep
# --------------------------------------------------------------------------------------------------------------------


def _harcot_runs(study_dir: str) -> list[str]:
    """Run dirs of a harcot study store (cells/<cell>/<run>/) or of a run_suite suite dir (registry.jsonl -> run_dir)."""
    registry = os.path.join(study_dir, "registry.jsonl")
    if os.path.exists(registry):
        runs: dict[str, str] = {}
        with open(registry) as fh:
            for line in fh:
                row = json.loads(line)
                if row.get("run_dir") and row.get("outcome") in ("succeeded", "flagged", "degraded"):
                    runs[row["cell_id"]] = row["run_dir"]  # the last row of a cell wins (a resumed cell)
        return [runs[c] for c in sorted(runs)]
    return sorted(glob.glob(os.path.join(study_dir, "cells", "*", "*")))


def _run_npz(run: str) -> list[str]:
    return glob.glob(os.path.join(run, "binaries", "data", "*.npz")) or glob.glob(os.path.join(run, "data", "*.npz"))


def _run_dataset_npz(run: str) -> str | None:
    """The NPZ a run trained on: the one named by the manifest's dataset id -- a run dir can hold two datasets, or only
    a neighbour's (the port race, note G.3) -- or, with no manifest, its only one; None when that cannot be decided."""
    npz = sorted(_run_npz(run))
    manifest = os.path.join(run, "manifest.json")
    if os.path.exists(manifest):
        ds_id = (_read_json(manifest).get("dataset") or {}).get("dataset_id")
        if ds_id:  # the manifest decides even for ONE NPZ: a lone neighbour's NPZ gave a false parity DIFF (round-2 lane b)
            hits = [p for p in npz if os.path.basename(p) == f"{ds_id}.npz"]
            return hits[0] if len(hits) == 1 else None
    return npz[0] if len(npz) == 1 else None


def _run_cell_id(run: str) -> str:
    """The cell id of a run dir: the manifest's ``cell_id``; else the cell dir of the materialised config the manifest
    names (``<suite>/cells/<cell_id>/experiment.yaml``); else the run dir's parent's name (a harcot store's cell dir)."""
    manifest = os.path.join(run, "manifest.json")
    if os.path.exists(manifest):
        doc = _read_json(manifest)
        if doc.get("cell_id"):
            return str(doc["cell_id"])
        # run_experiment leaves cell_id null, and a run_suite run dir lives in the run root, so the parent's name was
        # "juniper-experiments" for every run of a suite and --cells matched none (round-2 lane b).
        config_path = doc.get("config_path") or ""
        if os.path.basename(os.path.dirname(os.path.dirname(config_path))) == "cells":
            return os.path.basename(os.path.dirname(config_path))
    return os.path.basename(os.path.dirname(run))


def _read_yaml(path: str) -> dict[str, Any]:
    with open(path) as fh:
        return yaml.safe_load(fh)


def _read_json(path: str) -> Any:
    with open(path) as fh:
        return json.load(fh)


def cmd_registry(args: argparse.Namespace) -> int:
    reg: dict[str, Any] = {}
    if os.path.exists(args.out):
        reg = _read_json(args.out)
    found = 0
    for run in _harcot_runs(args.harcot_study):
        # Pair each dataset's metadata with ITS NPZ by file stem: a run dir of the first C1 run holds two datasets
        # (the port race, note G.3), and unsorted globs paired meta_files[0] with npz[0] (round-1 lane D).
        npz_by_stem = {os.path.basename(p)[: -len(".npz")]: p for p in _run_npz(run)}
        for meta_path in sorted(glob.glob(os.path.join(run, "data", "*.meta.json"))):
            npz_path = npz_by_stem.get(os.path.basename(meta_path)[: -len(".meta.json")])
            if npz_path is None:
                continue
            found += 1
            meta = _read_json(meta_path)
            params = meta["params"]
            syms = params["symbols"]
            universe = UNIVERSE_NAMES.get(frozenset(syms), "-".join(sorted(s.lower() for s in syms)))
            name = f"{universe}_{params['start_date'][:4]}-{params['end_date'][:4]}_lb{params['lookback']}"
            if args.exclude and name in args.exclude:
                continue
            entry = {"path": os.path.abspath(npz_path), "dataset_id": meta["dataset_id"], "checksum": meta["checksum"], "npz_sha256": sha256_file(npz_path), "params": params, "source_run": os.path.abspath(run)}
            if name in reg and reg[name]["checksum"] != entry["checksum"]:
                print(f"WARNING {name}: checksum {entry['checksum'][:12]} differs from the registered {reg[name]['checksum'][:12]}; keeping the registered one")
                continue
            reg.setdefault(name, entry)
    if found == 0:
        print(f"ERROR: no dataset (metadata with its NPZ) under {args.harcot_study}; nothing registered", file=sys.stderr)
        return 1
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w") as fh:
        json.dump(reg, fh, indent=2, sort_keys=True)
    print(f"{len(reg)} datasets -> {args.out}")
    return 0


def cfg_from_run(run: str) -> dict[str, Any]:
    exp = _read_yaml(os.path.join(run, "config", "experiment.yaml"))
    cfg = {k: v for k, v in (exp.get("train") or {}).items() if k in MODEL_KEYS}
    cv = exp.get("crossval") or {}
    for key in PROTOCOL_DEFAULTS:
        if key in cv:
            cfg[key] = cv[key]
    return cfg


def cmd_parity(args: argparse.Namespace) -> int:
    fingerprint = code_fingerprint()
    mismatches = 0
    compared = 0
    skipped: list[str] = []  # said aloud: a silent skip (C3 c001: no NPZ of its own) printed as "11 compared" (round-2 lane b)
    with open(args.out, "a") as out:
        for run in _harcot_runs(args.harcot_study):
            cell_id = _run_cell_id(run)
            if args.cells and not any(cell_id.startswith(c) for c in args.cells):
                continue
            resp_path = os.path.join(run, "artifacts", "results", "crossval_response.json")
            npz_path = _run_dataset_npz(run)
            if not os.path.exists(resp_path) or npz_path is None:
                skipped.append(f"{cell_id} ({'no crossval response' if not os.path.exists(resp_path) else 'no NPZ of its own'}): {run}")
                continue
            compared += 1
            stored = _read_json(resp_path)
            cfg = cfg_from_run(run)
            arrays = load_arrays(npz_path)
            mine = run_crossval(arrays, cfg)
            stored_r2 = [f["eval_metrics"]["r2"] for f in stored["folds"]]
            exact = stored_r2 == mine["fold_r2"]
            max_abs = max(abs(a - b) for a, b in zip(stored_r2, mine["fold_r2"])) if len(stored_r2) == len(mine["fold_r2"]) else float("inf")
            diag_equal = [f["diagnostics"] for f in stored["folds"]] == [{k: v for k, v in f["diagnostics"].items()} for f in mine["folds"]]
            if not exact:
                mismatches += 1
            service_threads = None
            manifest = os.path.join(run, "manifest.json")
            if os.path.exists(manifest):
                service_threads = (_read_json(manifest).get("environment") or {}).get("thread_env")
            rec = {"run": run, "cell_id": cell_id, "cfg": cfg, "stored_fold_r2": stored_r2, "harness_fold_r2": mine["fold_r2"], "exact": exact, "max_abs_diff": max_abs, "diagnostics_equal": diag_equal, "stored_cv_r2": stored["eval_aggregate"]["r2"], "harness_cv_r2": mine["cv_r2"], "service_thread_env": service_threads, "fingerprint": fingerprint}
            out.write(json.dumps(rec) + "\n")
            out.flush()
            print(f"{'EXACT' if exact else 'DIFF '} max|d|={max_abs:.3e} diag={'=' if diag_equal else '!'} cv_r2 stored={stored['eval_aggregate']['r2']:+.6f} harness={mine['cv_r2']:+.6f} {cell_id} {cfg.get('readout')}/{cfg.get('ridge')} service_threads={service_threads}", flush=True)
    print(f"parity: {compared} cell(s) compared, {mismatches} mismatch(es), {len(skipped)} run(s) skipped")
    for line in skipped:
        print(f"  skipped {line}")
    if compared == 0:
        print("ERROR: nothing compared (no run dir holding both a crossval response and its NPZ)", file=sys.stderr)
        return 1
    return 1 if mismatches else 0


def task_id(dataset_checksum: str, cfg: dict[str, Any]) -> str:
    blob = json.dumps({"checksum": dataset_checksum, "cfg": cfg}, sort_keys=True)
    return hashlib.sha256(blob.encode()).hexdigest()[:16]


_POOL_CACHE: dict[tuple, tuple[dict[str, np.ndarray], _BlockCache]] = {}
_POOL_CACHE_MAX = 16


def _cached_pool(path: str, proto: dict[str, Any]) -> tuple[dict[str, np.ndarray], _BlockCache]:
    """Per-process cache of (arrays, memory-block cache) per (dataset file, feature transform, subset)."""
    subset = None if proto["feature_subset"] is None else tuple(proto["feature_subset"])
    key = (path, proto["features"], subset)
    if key not in _POOL_CACHE:
        if len(_POOL_CACHE) >= _POOL_CACHE_MAX:
            _POOL_CACHE.pop(next(iter(_POOL_CACHE)))
        arrays = load_arrays(path)
        seq, X, _ = prepare_pool(arrays, {**proto, "target": "y"})
        _POOL_CACHE[key] = (arrays, _BlockCache(X, np.asarray(seq.dt)))
    return _POOL_CACHE[key]


def _worker(task: dict[str, Any]) -> dict[str, Any]:
    t0 = time.perf_counter()
    try:
        proto = {**PROTO_DEFAULTS, **(task["cfg"].get("proto") or {})}
        if task.get("slow"):
            arrays = load_arrays(task["path"])
            res = run_crossval(arrays, task["cfg"])
        else:
            arrays, cache = _cached_pool(task["path"], proto)
            res = run_crossval(arrays, task["cfg"], fast=True, cache=cache)
        res.pop("_rows", None)
        return {**{k: task[k] for k in ("task_id", "dataset", "checksum", "cfg", "tags")}, "ok": True, "result": res, "wall": time.perf_counter() - t0, "pid": os.getpid()}
    except Exception as exc:  # recorded, the sweep continues
        return {**{k: task[k] for k in ("task_id", "dataset", "checksum", "cfg", "tags")}, "ok": False, "error": f"{type(exc).__name__}: {exc}", "traceback": traceback.format_exc(), "wall": time.perf_counter() - t0}


def expand_grid(grid: dict[str, Any]) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    """A grid is a list of blocks; each block has ``base`` (a cfg), ``axes`` ({dotted-key: [values]}, crossed) and ``tags``."""
    import itertools

    out = []
    for block in grid["blocks"]:
        axes = block.get("axes") or {}
        keys = list(axes)
        for combo in itertools.product(*[axes[k] for k in keys]) if keys else [()]:
            cfg = json.loads(json.dumps(block.get("base") or {}))
            for key, value in zip(keys, combo):
                target = cfg
                parts = key.split(".")
                for part in parts[:-1]:
                    target = target.setdefault(part, {})
                target[parts[-1]] = value
            out.append((cfg, {"block": block.get("name", ""), **(block.get("tags") or {})}))
    return out


def _resume_key(fp: dict[str, Any]) -> tuple:
    """What must match for records to share an output file: the harness file, the model / app / model-core sources
    (the portable hash when the record has one) and the BLAS threads (round-2 lane b)."""
    return (fp.get("harness_sha256"), fp.get("source_tree_sha256_portable") or fp.get("source_tree_sha256"), fp.get("blas_threads"))


def cmd_sweep(args: argparse.Namespace) -> int:
    registry = _read_json(args.registry)
    grid = _read_json(args.grid) if args.grid.endswith(".json") else _read_yaml(args.grid)
    datasets = grid.get("datasets") or sorted(registry)
    done = set()
    # A task id hashes only the dataset checksum and the config, not the code (round-1 lane C #2): resuming into a
    # file another harness version wrote would keep its records unmeasured by this code. Refuse unless told to.
    # Round-2 lane b: the harness file is not all that decides a number -- the model / app sources and the BLAS thread
    # count do too (note B.1: 6.9e-13 on a GCV cell between 1 and 2 threads) -- and --repeat appends to the same file,
    # so it is checked as well.
    fingerprint = code_fingerprint()
    this_key = _resume_key(fingerprint)
    foreign: dict[str, int] = {}
    if os.path.exists(args.out):
        with open(args.out) as fh:
            for line in fh:
                if not line.strip():
                    continue
                rec = json.loads(line)
                if rec.get("ok"):
                    if not args.repeat:
                        done.add(rec["task_id"])
                    key = _resume_key(rec.get("fingerprint") or {})
                    if key != this_key:
                        label = f"harness {str(key[0])[:8]} sources {str(key[1])[:8]} threads {key[2]}"
                        foreign[label] = foreign.get(label, 0) + 1
    if foreign and not args.allow_foreign_resume:
        listing = ", ".join(f"{k} x{v}" for k, v in sorted(foreign.items()))
        print(f"refusing to write into {args.out}: {sum(foreign.values())} record(s) come from another harness version or environment ({listing}; this run: harness {str(this_key[0])[:8]} sources {str(this_key[1])[:8]} threads {this_key[2]}); re-derive a sample with this code, then pass --allow-foreign-resume, or write to a new file", file=sys.stderr)
        return 2
    tasks = []
    for cfg, tags in expand_grid(grid):
        for ds in grid.get("block_datasets", {}).get(tags["block"], datasets):
            entry = registry[ds]
            tid = task_id(entry["checksum"], cfg)
            if tid in done:
                continue
            tasks.append({"task_id": tid, "dataset": ds, "checksum": entry["checksum"], "path": entry["path"], "cfg": cfg, "tags": tags})
    # Group tasks that share a memory block (dataset, feature transform, d, theta, alignment, multipliers) so each
    # worker's block cache is reused instead of evicted. Order does not change any result (each task is independent).
    def _block_key(t: dict[str, Any]) -> str:
        proto = {**PROTO_DEFAULTS, **(t["cfg"].get("proto") or {})}
        return json.dumps([t["dataset"], proto["features"], proto["feature_subset"], t["cfg"].get("d"), t["cfg"].get("theta"), proto["alignment"], proto["theta_multipliers"]], sort_keys=True, default=str)

    tasks.sort(key=_block_key)
    print(f"{len(tasks)} task(s) to run ({len(done)} already done) with {args.workers} worker(s)", flush=True)
    if args.dry_run:
        for t in tasks[:20]:
            print(t["dataset"], json.dumps(t["cfg"], sort_keys=True))
        return 0
    errors = 0
    with open(args.out, "a") as out, ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(_worker, t) for t in tasks]
        for i, fut in enumerate(as_completed(futures), 1):
            rec = fut.result()
            rec["fingerprint"] = fingerprint
            rec["finished_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            out.write(json.dumps(rec) + "\n")
            out.flush()
            if not rec["ok"]:
                errors += 1
                print(f"[{i}/{len(tasks)}] ERROR {rec['dataset']} {rec['cfg']}: {rec['error']}", flush=True)
            elif i % args.progress_every == 0 or i == len(tasks):
                r = rec["result"]
                print(f"[{i}/{len(tasks)}] {rec['dataset']} cv_r2={r['cv_r2']:+.5f} r2os={r['pooled']['r2_os_vs_trainmean']:+.5f} {json.dumps(rec['cfg'], sort_keys=True)}", flush=True)
    print(f"sweep: {errors} error(s)")
    return 1 if errors else 0


def run_holdout(arrays: dict[str, np.ndarray], cfg: dict[str, Any], *, keep_predictions: bool = False) -> dict[str, Any]:
    """Fit on the ``train`` partition, predict the ``test`` partition: the service's /v1/train + /v1/predict pairing
    (harcot's held-out check). The model's own fit / predict (no fast path). Metrics as ``pooled_metrics``, with the
    train-partition mean as the reference predictor, plus the r2 the service's predict would report."""
    proto = {**PROTO_DEFAULTS, **(cfg.get("proto") or {})}
    seq_tr, X_tr, y_tr = prepare_pool(arrays, proto, split="train")
    seq_te, X_te, y_te = prepare_pool(arrays, proto, split="test")
    y_tr2 = y_tr if y_tr.ndim > 1 else y_tr[:, None]
    y_te2 = y_te if y_te.ndim > 1 else y_te[:, None]
    model = make_model(cfg)
    model.fit(X_tr, y_tr2, **{k: np.asarray(v) for k, v in seq_tr.fit_kwargs().items()})
    pred = np.asarray(model.predict(X_te, **{k: np.asarray(v) for k, v in seq_te.fit_kwargs().items()}), dtype=float).reshape(y_te2.shape)
    rows = {
        "y": y_te2[:, 0],
        "pred": pred[:, 0],
        "train_mean": np.full(len(y_te2), float(np.mean(y_tr2))),
        "date": np.asarray(seq_te.window_end_date) if seq_te.window_end_date is not None else np.arange(len(y_te2)),
        "ticker": np.asarray(seq_te.ticker_code) if seq_te.ticker_code is not None else np.zeros(len(y_te2), dtype=int),
        "fold": np.zeros(len(y_te2), dtype=int),
    }
    out = {"test_metrics": regression_metrics(y_te2, pred), "pooled": pooled_metrics(rows), "n_train": int(len(y_tr2)), "n_test": int(len(y_te2)), "diagnostics": readout_diagnostics(model).model_dump(), "train_metrics": model.metrics()}
    if keep_predictions:
        out["_predictions"] = pred.tolist()
    return out


def cmd_holdout_parity(args: argparse.Namespace) -> int:
    """``run_holdout`` against stored service runs: predictions vs ``predict_response.json`` and diagnostics /
    in-sample metrics vs ``train_response.json``, exactly."""
    fingerprint = code_fingerprint()
    mismatches = 0
    compared = 0
    with open(args.out, "a") as out:
        for run in _harcot_runs(args.harcot_study):
            cell_id = _run_cell_id(run)
            if args.cells and not any(cell_id.startswith(c) for c in args.cells):
                continue
            pred_path = os.path.join(run, "artifacts", "results", "predict_response.json")
            train_path = os.path.join(run, "artifacts", "results", "train_response.json")
            npz_path = _run_dataset_npz(run)
            if not (os.path.exists(pred_path) and os.path.exists(train_path) and npz_path):
                continue
            compared += 1
            stored_pred = _read_json(pred_path)["predictions"]
            stored_train = _read_json(train_path)
            res = run_holdout(load_arrays(npz_path), cfg_from_run(run), keep_predictions=True)
            mine = res["_predictions"]
            exact = mine == stored_pred
            max_abs = max(abs(a[0] - b[0]) for a, b in zip(mine, stored_pred)) if len(mine) == len(stored_pred) else float("inf")
            diag_equal = res["diagnostics"] == stored_train.get("diagnostics")
            train_equal = res["train_metrics"] == stored_train.get("final_metrics")
            mismatches += 0 if (exact and diag_equal and train_equal) else 1
            out.write(json.dumps({"run": run, "cell_id": cell_id, "exact_predictions": exact, "max_abs_pred_diff": max_abs, "diagnostics_equal": diag_equal, "train_metrics_equal": train_equal, "n_test": len(mine), "fingerprint": fingerprint}) + "\n")
            print(f"{'EXACT' if exact else 'DIFF '} max|dp|={max_abs:.3e} diag={'=' if diag_equal else '!'} train_metrics={'=' if train_equal else '!'} n={len(mine)} {cell_id}", flush=True)
    print(f"holdout-parity: {compared} cell(s) compared, {mismatches} mismatch(es)")
    if compared == 0:
        print("ERROR: nothing compared (no run dir holding predict and train responses and its NPZ)", file=sys.stderr)
        return 1
    return 1 if mismatches else 0


def cmd_holdout(args: argparse.Namespace) -> int:
    """Held-out (test-partition) evaluation of the configurations in a grid, once each (note section A.4, C4)."""
    registry = _read_json(args.registry)
    grid = _read_json(args.grid) if args.grid.endswith(".json") else _read_yaml(args.grid)
    fingerprint = code_fingerprint()
    with open(args.out, "a") as out:
        for cfg, tags in expand_grid(grid):
            for ds in grid.get("datasets") or sorted(registry):
                res = run_holdout(load_arrays(registry[ds]["path"]), cfg)
                rec = {"dataset": ds, "checksum": registry[ds]["checksum"], "cfg": cfg, "tags": tags, "result": res, "fingerprint": fingerprint}
                out.write(json.dumps(rec) + "\n")
                out.flush()
                p = res["pooled"]
                print(f"{ds:26s} {tags.get('block', ''):16s} test r2={res['test_metrics']['r2']:+.5f} r2_vs_trainmean={p['r2_os_vs_trainmean']:+.5f} ic={p['ic_pearson'] if p['ic_pearson'] is None else round(p['ic_pearson'], 4)} dm_t={p['dm_t_vs_trainmean'] if p['dm_t_vs_trainmean'] is None else round(p['dm_t_vs_trainmean'], 2)} hit={p['hit_rate']:.4f}/{p['hit_rate_trainmean']:.4f}", flush=True)
    return 0


def cmd_dm_lags(args: argparse.Namespace) -> int:
    """Sensitivity of the Diebold-Mariano t to the Newey-West lag (round-1 validation, lane B finding 1): for each
    (configuration, dataset), the per-date loss-differential series against the fold's train mean, its lag-1 and
    lag-20 autocorrelation, and dm_t at the rule's lag and at each ``--lags`` value."""
    registry = _read_json(args.registry)
    grid = _read_json(args.grid) if args.grid.endswith(".json") else _read_yaml(args.grid)
    with open(args.out, "a") as out:
        for cfg, tags in expand_grid(grid):
            for ds in grid.get("datasets") or sorted(registry):
                res = run_crossval(load_arrays(registry[ds]["path"]), cfg, keep_predictions=True, fast=True)
                rows = {k: np.asarray(v) for k, v in res["_rows"].items()}
                diff = (rows["y"] - rows["train_mean"]) ** 2 - (rows["y"] - rows["pred"]) ** 2
                order = np.argsort(rows["date"], kind="stable")
                _, starts = np.unique(rows["date"][order], return_index=True)
                per_date = np.add.reduceat(diff[order], starts)
                xc = per_date - per_date.mean()

                def acf(k: int) -> float:
                    return float(np.dot(xc[k:], xc[:-k]) / np.dot(xc, xc))

                rule_t, rule_lag = newey_west_t(per_date)
                rec = {"dataset": ds, "cfg": cfg, "tags": tags, "n_dates": int(len(per_date)), "r2_os_vs_trainmean": res["pooled"]["r2_os_vs_trainmean"], "acf1": acf(1), "acf20": acf(20), "rule_lag": rule_lag, "dm_t_rule": rule_t, "dm_t_by_lag": {str(lag): newey_west_t(per_date, lag)[0] for lag in args.lags}}
                out.write(json.dumps(rec) + "\n")
                out.flush()
                print(f"{ds:26s} {tags.get('block', ''):14s} r2os={rec['r2_os_vs_trainmean']:+.4f} acf1={rec['acf1']:+.2f} acf20={rec['acf20']:+.2f} t(lag {rule_lag})={rule_t:+.2f} " + " ".join(f"t({lag})={rec['dm_t_by_lag'][str(lag)]:+.2f}" for lag in args.lags), flush=True)
    return 0


def cmd_null(args: argparse.Namespace) -> int:
    """The reference rows every configuration is judged against: the constant predictors, scored like the service.

    For each dataset and target: ``train_mean`` (each fold predicts its train-fold mean -- what a fully shrunk readout
    converges to) and ``zero``; fold r2 against the eval fold's own mean, as ``cv_r2`` is. Config-independent.

    ``--ticker-mean`` (added for round-1 lane C finding 6) also scores ``ticker_train_mean`` -- each eval row predicts
    its OWN ticker's train-fold mean (the pooled one for a ticker absent from the train fold), a model that knows the
    ticker and nothing else -- and adds every predictor's pooled metrics (``pooled_metrics``: R2 vs train mean, IC,
    DM t), so a panel's "skill" can be split into a cross-sectional level effect and the rest. Without the flag the
    output is exactly the original two rows.
    """
    registry = _read_json(args.registry)
    out_rows = []
    names = ("train_mean", "zero", "ticker_train_mean") if args.ticker_mean else ("train_mean", "zero")
    for ds in args.datasets or sorted(registry):
        arrays = load_arrays(registry[ds]["path"])
        for target in args.targets:
            proto = {**PROTO_DEFAULTS, "target": target}
            seq, _X, y = prepare_pool(arrays, proto)
            folds, _spec = build_folds(seq, n_folds=5, scheme="expanding", embargo=None, min_train=None, embargo_days=None)
            y2 = y if y.ndim > 1 else y[:, None]
            ticker = np.asarray(seq.ticker_code) if seq.ticker_code is not None else np.zeros(len(y2), dtype=int)
            date = np.asarray(seq.window_end_date) if seq.window_end_date is not None else np.arange(len(y2))
            rows = {}
            for name in names:
                fold_r2 = []
                pooled_rows: dict[str, list] = {"y": [], "pred": [], "train_mean": [], "date": [], "ticker": [], "fold": []}
                for fold_index, fold in enumerate(folds):
                    tr, ev = np.asarray(fold.train_idx), np.asarray(fold.eval_idx)
                    if name == "ticker_train_mean":
                        pooled_mean = float(np.mean(y2[tr]))
                        means = {int(t): float(np.mean(y2[tr][ticker[tr] == t])) for t in np.unique(ticker[tr])}
                        pred = np.array([means.get(int(t), pooled_mean) for t in ticker[ev]], dtype=float).reshape(y2[ev].shape)
                    else:
                        pred = np.full(y2[ev].shape, float(np.mean(y2[tr])) if name == "train_mean" else 0.0)
                    fold_r2.append(regression_metrics(y2[ev], pred)["r2"])
                    pooled_rows["y"].append(y2[ev][:, 0])
                    pooled_rows["pred"].append(pred.reshape(-1))
                    pooled_rows["train_mean"].append(np.full(len(ev), float(np.mean(y2[tr]))))
                    pooled_rows["date"].append(date[ev])
                    pooled_rows["ticker"].append(ticker[ev])
                    pooled_rows["fold"].append(np.full(len(ev), fold_index))
                rows[name] = {"cv_r2": float(np.mean(fold_r2)), "fold_r2": fold_r2}
                if args.ticker_mean:
                    rows[name]["pooled"] = pooled_metrics({k: np.concatenate(v) for k, v in pooled_rows.items()})
            rec = {"dataset": ds, "checksum": registry[ds]["checksum"], "target": target, **rows}
            out_rows.append(rec)
            line = f"{ds:28s} target={target:3s} train_mean cv_r2={rows['train_mean']['cv_r2']:+.5f}  zero cv_r2={rows['zero']['cv_r2']:+.5f}"
            if args.ticker_mean:
                tp = rows["ticker_train_mean"]["pooled"]
                dm = tp["dm_t_vs_trainmean"]  # None when the loss differential is identically 0 (one ticker: the two means coincide)
                dm_text = "n/a" if dm is None else f"{dm:+.2f}"
                line += f"  ticker_train_mean cv_r2={rows['ticker_train_mean']['cv_r2']:+.5f} R2_vs_train_mean={tp['r2_os_vs_trainmean']:+.4f} dm_t={dm_text}"
            print(line)
    with open(args.out, "w") as fh:
        json.dump(out_rows, fh, indent=2)
    return 0


def cmd_fast_check(args: argparse.Namespace) -> int:
    """Slow path (the model's own fit/predict) vs fast path (cached blocks): fold r2, predictions, diagnostics, exactly."""
    registry = _read_json(args.registry)
    grid = _read_json(args.grid) if args.grid.endswith(".json") else _read_yaml(args.grid)
    failures = 0
    with open(args.out, "a") as out:
        for cfg, _tags in expand_grid(grid):
            for ds in grid.get("datasets") or sorted(registry):
                arrays = load_arrays(registry[ds]["path"])
                t0 = time.perf_counter()
                slow = run_crossval(arrays, cfg, keep_predictions=True)
                t1 = time.perf_counter()
                fast = run_crossval(arrays, cfg, keep_predictions=True, fast=True)
                t2 = time.perf_counter()
                same_r2 = slow["fold_r2"] == fast["fold_r2"]
                same_pred = slow["_rows"]["pred"] == fast["_rows"]["pred"]
                same_diag = [f["diagnostics"] for f in slow["folds"]] == [f["diagnostics"] for f in fast["folds"]]
                same_train = [f["train_metrics"] for f in slow["folds"]] == [f["train_metrics"] for f in fast["folds"]]
                ok = same_r2 and same_pred and same_diag and same_train
                failures += 0 if ok else 1
                max_pred = max(abs(a - b) for a, b in zip(slow["_rows"]["pred"], fast["_rows"]["pred"]))
                rec = {"dataset": ds, "cfg": cfg, "identical": ok, "fold_r2": same_r2, "predictions": same_pred, "diagnostics": same_diag, "train_metrics": same_train, "max_abs_pred_diff": max_pred, "slow_s": t1 - t0, "fast_s": t2 - t1}
                out.write(json.dumps(rec) + "\n")
                out.flush()
                print(f"{'IDENTICAL' if ok else 'DIFFERENT'} r2={same_r2} pred={same_pred} diag={same_diag} train={same_train} max|dp|={max_pred:.1e} slow={t1 - t0:.1f}s fast={t2 - t1:.1f}s {ds} {json.dumps(cfg, sort_keys=True)}", flush=True)
    print(f"fast-check: {failures} difference(s)")
    return 1 if failures else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--blas-threads", default="1", help="BLAS threads per process (applied before numpy loads); 'native' leaves the env alone")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("registry", help="register the datasets of a harcot study store or a run_suite suite dir")
    p.add_argument("--harcot-study", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--exclude", nargs="*", default=None, help="dataset names not to register")
    p = sub.add_parser("parity", help="recompute every stored crossval of a harcot study (or a run_suite suite dir) and compare fold r2 exactly")
    p.add_argument("--harcot-study", required=True, help="a harcot study dir, or a run_suite suite dir (both hold cells/<cell>/<run>/)")
    p.add_argument("--out", required=True)
    p.add_argument("--cells", nargs="*", default=None, help="only cells whose id starts with one of these")
    p = sub.add_parser("sweep", help="run a grid over registered datasets")
    p.add_argument("--registry", required=True)
    p.add_argument("--grid", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--repeat", action="store_true", help="run tasks even when the output already holds them (a duplicate measurement)")
    p.add_argument("--allow-foreign-resume", action="store_true", help="resume into a file that holds records from another harness version (they are kept as they are)")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--progress-every", type=int, default=10)
    p = sub.add_parser("dm-lags", help="Diebold-Mariano t at the rule's Newey-West lag and at other lags, with the loss differential's autocorrelation")
    p.add_argument("--registry", required=True)
    p.add_argument("--grid", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--lags", nargs="+", type=int, default=[15, 30])
    p = sub.add_parser("holdout-parity", help="fit on train, predict test, compared exactly with the stored service train/predict responses")
    p.add_argument("--harcot-study", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--cells", nargs="*", default=None)
    p = sub.add_parser("holdout", help="fit on train, predict test (the service's train + predict pairing), once per configuration and dataset")
    p.add_argument("--registry", required=True)
    p.add_argument("--grid", required=True)
    p.add_argument("--out", required=True)
    p = sub.add_parser("null", help="the constant-predictor reference rows (train mean, zero) per dataset and target")
    p.add_argument("--registry", required=True)
    p.add_argument("--datasets", nargs="*", default=None)
    p.add_argument("--targets", nargs="*", default=["y", "abs"])
    p.add_argument("--ticker-mean", action="store_true", help="also score each row's own-ticker train-fold mean, and every predictor's pooled metrics")
    p.add_argument("--out", required=True)
    p = sub.add_parser("fast-check", help="assert the cached-block fast path equals the model's own fit/predict, exactly")
    p.add_argument("--registry", required=True)
    p.add_argument("--grid", required=True)
    p.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    return {"registry": cmd_registry, "parity": cmd_parity, "sweep": cmd_sweep, "fast-check": cmd_fast_check, "null": cmd_null, "holdout": cmd_holdout, "holdout-parity": cmd_holdout_parity, "dm-lags": cmd_dm_lags}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
