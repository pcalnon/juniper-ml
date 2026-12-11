#!/usr/bin/env python3
"""
Line L4, comparison C6: the operational table (reading only) -- what trains, normalization, theta's units,
initialization, optimizer and epochs, regularization, typical d and theta, drive timing, layers and readout timing, for
the model and for references K0 to K4 (K5 pending), every cell citing its implementation's code or documentation.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-07
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L4: comparison C6 of plan Part 9)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: reports/2026-12-03_lmu-skill-reevaluation/l4/comparisons/decision_rules.md ("C6");
         util/ad-hoc/2026-12-07_lmu_reeval_l4_compare_common.py;
         notes/JUNIPER_2026-12-07_JUNIPER-RECURRENCE_LMU-KNOWN-GOOD-IMPLEMENTATION-COMPARISON.md

Each cell carries locators (file and line; a notebook by cell and source line, counted from 0) and a short quotation;
the script verifies that every quotation occurs at its locator, records every cited file's sha256, and writes
``c6_operational.json`` and ``c6_operational.md`` under the comparisons directory. A locator with no line marks a file
that was read in full and does not state the row's item. K0's and K1's code is cited by short locator quotations only
(the ABR license): nothing of it is copied.

Usage: ``/opt/miniforge3/envs/JuniperCascor1/bin/python -I -B`` with PYTHONDONTWRITEBYTECODE=1, no arguments.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

_COMMON_PATH = Path(__file__).resolve().parent / "2026-12-07_lmu_reeval_l4_compare_common.py"
_SPEC = importlib.util.spec_from_file_location("lmu_reeval_l4_compare_common", _COMMON_PATH)
if _SPEC is None or _SPEC.loader is None:
    raise SystemExit(f"cannot load {_COMMON_PATH}")
common = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = common
_SPEC.loader.exec_module(common)

REPO = common.REPO
OUT_JSON = common.OUT / "c6_operational.json"
OUT_MD = common.OUT / "c6_operational.md"

IMPLEMENTATIONS = {
    "model": "the model: juniper-recurrence-model 0.6.0 (pinned) with the juniper-recurrence 0.8.1 app files",
    "K0": "K0: the paper's code, abr/keras-lmu branch paper at 16ff3d40 (and 9e28b7f6, the Mackey-Glass fix); read, not run",
    "K1": "K1: keras-lmu 0.9.0 (installed, tmp/reeval/venvs/l4-k1)",
    "K2": "K2: state-spaces/s4 at e757cef5, src/models/hippo/hippo.py and transition.py",
    "K3": "K3: nengolib 0.5.2 (installed, tmp/reeval/venvs/l4-k3)",
    "K4": "K4: scipy.signal.cont2discrete (ZOH) and scipy.linalg.expm (JuniperCascor1)",
    "K5": "K5: the paper-alone reference (another agent)",
}

ROWS = (
    ("what_trains", "What trains"),
    ("normalization", "Input and state normalization"),
    ("theta_units", "Theta's units"),
    ("initialization", "Initialization"),
    ("optimizer", "Optimizer and epochs"),
    ("regularization", "Regularization"),
    ("typical_d_theta", "Typical d and theta"),
    ("drive_timing", "Drive timing"),
    ("layers", "Layers"),
    ("readout_timing", "Readout timing"),
)


def file_map() -> dict[str, Path]:
    """Every cited file, by key (the app's and scipy's from where the pinned interpreter installs them)."""
    manifest = common.read_json(REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "infra" / "pins_manifest.json")
    app_root = Path(manifest["app"]["root"]) / "juniper_recurrence"
    pins = REPO / manifest["model"]["pin_root"] / "juniper_recurrence_model"
    k0 = REPO / "tmp" / "reeval" / "l4" / "sources" / "abr_keras-lmu"
    k0_paper = k0 / "16ff3d403afda4e857f99136a4a2b832d61eff87"
    k0_fix = k0 / "9e28b7f6834a691d3ca6b5c7ed0653f36fe27503"
    k1 = common.VENVS / "l4-k1" / "lib" / "python3.12" / "site-packages"
    k2 = REPO / "tmp" / "reeval" / "l4" / "sources" / "state-spaces_s4" / "e757cef57d89e448c413de7325ed5601aceaac13" / "src" / "models" / "hippo"
    k3 = common.VENVS / "l4-k3" / "lib" / "python3.8" / "site-packages" / "nengolib"
    scipy_root = Path(importlib.util.find_spec("scipy").origin).parent
    return {
        "m_model": pins / "model.py",
        "m_lmu": pins / "units" / "lmu_varstep.py",
        "m_readouts": pins / "readouts.py",
        "m_mlp": pins / "_readout_mlp.py",
        "app_settings": app_root / "settings.py",
        "harness": REPO / "util" / "ad-hoc" / "2026-12-01_lmu_equities_harness.py",
        "k0_lmu": k0_paper / "lmu" / "lmu.py",
        "k0_cap": k0_paper / "experiments" / "capacity.ipynb",
        "k0_mg": k0_paper / "experiments" / "mackey-glass.ipynb",
        "k0_mg_fix": k0_fix / "experiments" / "mackey-glass.ipynb",
        "k0_ps": REPO / "tmp" / "reeval" / "l0p" / "ext" / "k0" / "experiments_psMNIST-standard.ipynb",
        "k1_layers": k1 / "keras_lmu" / "layers.py",
        "k1_rnn": k1 / "keras" / "src" / "layers" / "rnn" / "rnn.py",
        "k2_hippo": k2 / "hippo.py",
        "k2_transition": k2 / "transition.py",
        "k3_analog": k3 / "synapses" / "analog.py",
        "k3_system": k3 / "signal" / "system.py",
        "k4_c2d": scipy_root / "signal" / "_lti_conversion.py",
        "k5_statement": REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "l4" / "k5" / "k5_statement.md",
        "k5_module": REPO / "util" / "ad-hoc" / "2026-12-07_lmu_reeval_l4_k5_reference.py",
    }


def c(key: str, line: int | None, quote: str | None = None, cell: int | None = None) -> dict[str, Any]:
    """A citation: a file key, a line (1-based in a .py file; 0-based within a notebook cell), a quotation."""
    return {"file_key": key, "cell": cell, "line": line, "quote": quote}


NOT_STATED = "not stated in the sources read"

# ---------------------------------------------------------------------------------------------------------------------
# the table: (row, implementation) -> (text, citations)
# ---------------------------------------------------------------------------------------------------------------------

TABLE: dict[tuple[str, str], tuple[str, list[dict[str, Any]]]] = {
    # what trains
    ("what_trains", "model"): ("Only the readout (linear or random-Fourier-feature in closed form; the optional MLP by Adam). A, B and theta are fixed and the read-in is an identity per feature.", [c("m_model", 14, "Only the readout is trained."), c("m_lmu", 65, "they are not learned and not data-dependent")]),
    ("what_trains", "K0"): ("By default the encoders and kernels (trainable_* = True); A and B fixed (trainable_A, trainable_B False); theta enters only at construction, though the docstring says window lengths are trained. Capacity task (LMU-0): only the memory kernel is trainable, and it is not trained (epochs 0).", [c("k0_lmu", 59, "trainable_input_encoders=True,"), c("k0_lmu", 65, "trainable_A=False,"), c("k0_lmu", 66, "trainable_B=False,"), c("k0_lmu", 36, "By default the window lengths are trained via backpropagation,"), c("k0_lmu", 108, "factory(theta=theta, order=self.order))"), c("k0_cap", 73, "trainable_memory_kernel=True,", cell=2), c("k0_cap", 4, "epochs=0", cell=4)]),
    ("what_trains", "K1"): ("The input kernel (none when kernel_initializer=None), the optional memory-to-memory kernel and the hidden cell; theta only with trainable_theta=True. A and B are fixed (computed in _gen_AB).", [c("k1_layers", 71, "If True, theta is learnt over the course of training."), c("k1_layers", 90, "no weights will be used, and the input size must match the memory/hidden size."), c("k1_layers", 239, "self._base_A = tf.constant(A.T, dtype=self.dtype)")]),
    ("what_trains", "K2"): ("transition() returns fixed numpy A and B; the transition classes can register them as trainable parameters.", [c("k2_hippo", 21, "def transition(measure, N, **measure_args):"), c("k2_transition", 30, "def __init__(self, N, params, trainable=False, lr=1.0, batch=()):"), c("k2_transition", 43, "self.register_parameter(name, nn.Parameter(p))")]),
    ("what_trains", "K3"): ("Nothing: PadeDelay and LegendreDelay return fixed linear systems.", [c("k3_analog", 295, "return LinearSystem((A, B, C, D), analog=True)"), c("k3_analog", 541, "return LinearSystem((A, B, C, D), analog=True)")]),
    ("what_trains", "K4"): ("Nothing: a discretization routine.", [c("k4_c2d", 356, 'def cont2discrete(system, dt, method="zoh", alpha=None):')]),
    # normalization
    ("normalization", "model"): ("Raw input levels drive the memory (no input scaling). The readout standardizes the memory block on the training fold for any non-zero ridge; the MLP standardizes it too.", [c("m_model", 150, "trajectory = self._memory.rollout_batch(X, dt)"), c("m_model", 83, "standardises the memory block with the train-fold statistics"), c("m_mlp", 35, "GELU trunk over standardized ``M``")]),
    ("normalization", "K0"): ("Capacity task: each sequence divided by its own max |x|. No state normalization in the cell.", [c("k0_cap", 29, "x[...] /= np.max(np.abs(x))", cell=2), c("k0_lmu", 197, "m = m + K.dot(m, self.AT) + K.dot(u, self.BT)")]),
    ("normalization", "K1"): ("None in the layer: the input enters through the kernel, or directly with no kernel.", [c("k1_layers", 378, "else inputs"), c("k1_layers", 383, "u = tf.matmul(u, self.kernel")]),
    ("normalization", "K2"): ("The 'legt' basis is scaled by sqrt(2i + 1) (orthonormal Legendre); the 'lmu' measure is not (the same operator up to that scaling).", [c("k2_hippo", 55, "R = (2*Q + 1) ** .5"), c("k2_hippo", 64, "# LMU: equivalent to LegT up to normalization")]),
    ("normalization", "K3"): ("Not applicable: an LTI system; no input or state scaling.", [c("k3_analog", 295, "return LinearSystem((A, B, C, D), analog=True)")]),
    ("normalization", "K4"): ("Not applicable.", [c("k4_c2d", 356, "def cont2discrete")]),
    # theta's units
    ("theta_units", "model"): ("The same real-time units as dt (calendar days for equities); the declared time_unit defaults to 'steps'.", [c("m_model", 67, "in the same real-time units as ``dt`` (e.g. calendar days)"), c("m_model", 93, 'time_unit: str = "steps"')]),
    ("theta_units", "K0"): ("Steps (relative to dt = 1). Capacity task: theta = T - 0.5 steps, with dt = 1/T s.", [c("k0_lmu", 55, "theta,  # relative to dt=1"), c("k0_cap", 60, "theta=sequence_length / self.data_length_factor - 0.5", cell=2)]),
    ("theta_units", "K1"): ("Time steps.", [c("k1_layers", 60, "The number of timesteps in the sliding window")]),
    ("theta_units", "K2"): ("Steps of the transition's dt; 'legt' carries a factor 1/2, so it is the LMU at theta = 2 in those units.", [c("k2_hippo", 61, "# Halve again for timescale correctness"), c("k2_hippo", 67, "# / theta")]),
    ("theta_units", "K3"): ("Seconds (nengo's time).", [c("k3_analog", 401, "Length of time-delay in seconds.")]),
    ("theta_units", "K4"): ("The continuous system's own time units, discretized at a step dt.", [c("k4_c2d", 509, "ms = linalg.expm(dt * em)")]),
    # initialization
    ("initialization", "model"): ("Zero initial memory state; no trained weight needs initializing in the closed-form readouts; the RFF projection is seeded by random_seed.", [c("m_lmu", 155, "m = np.zeros((self.d, 1))"), c("m_lmu", 223, "p = np.zeros((n, self.d, n_channels), dtype=np.complex128)"), c("m_model", 93, "random_seed: int | None = 0")]),
    ("initialization", "K0"): ("Defaults: encoders lecun_uniform, kernels glorot_normal, memory encoders 0. Capacity task: input encoder 1, memory kernel the Legendre decoder. The state's start is the Keras RNN default (Keras 2 not read).", [c("k0_lmu", 67, "input_encoders_initializer='lecun_uniform',"), c("k0_lmu", 70, "input_kernel_initializer='glorot_normal',"), c("k0_cap", 62, "input_encoders_initializer=Constant(1),", cell=2), c("k0_cap", 70, "memory_kernel_initializer=Legendre(),", cell=2)]),
    ("initialization", "K1"): ("Kernel glorot_uniform, recurrent kernel orthogonal, bias zeros; the RNN starts from a zero state.", [c("k1_layers", 133, 'kernel_initializer="glorot_uniform",'), c("k1_layers", 134, 'recurrent_initializer="orthogonal",'), c("k1_layers", 138, 'bias_initializer="zeros",'), c("k1_rnn", 311, "ops.zeros((batch_size, d), dtype=self.cell.compute_dtype)")]),
    ("initialization", "K2"): (NOT_STATED + " (two files fetched).", [c("k2_hippo", None), c("k2_transition", None)]),
    ("initialization", "K3"): ("Not applicable; nengolib's stepper starts from a zero state.", [c("k3_system", 172, "self._x = np.zeros((len(self._a),) + output.shape, dtype=dtype)")]),
    ("initialization", "K4"): ("Not applicable.", [c("k4_c2d", 356, "def cont2discrete")]),
    # optimizer and epochs
    ("optimizer", "model"): ("Closed form for the linear and RFF readouts (least squares, ridge, GCV over a fixed grid); the optional MLP: Adam, lr 1e-3, weight decay 1e-4, up to 200 epochs, patience 20.", [c("m_readouts", 62, "_GCV_GRID: np.ndarray = np.logspace(-6.0, 3.0, 60)"), c("m_mlp", 71, "weight_decay: float = 1e-4, lr: float = 1e-3, max_epochs: int = 200, patience: int = 20"), c("m_mlp", 139, "opt = torch.optim.Adam(")]),
    ("optimizer", "K0"): ("Adam throughout. Capacity LMU-0: 0 epochs (untrained). Mackey-Glass: 500 epochs, batch 32, validation split 0.5. psMNIST: 10 epochs.", [c("k0_cap", 94, 'model.compile(loss="mse", optimizer="adam")', cell=2), c("k0_cap", 4, "epochs=0", cell=4), c("k0_mg", 11, "epochs = 500", cell=6), c("k0_mg", 13, "batch_size=32", cell=6), c("k0_mg", 14, "validation_split=0.5", cell=6), c("k0_ps", 25, "optimizer='adam'", cell=6), c("k0_ps", 2, "epochs = 10", cell=7)]),
    ("optimizer", "K1"): ("Not part of the layer: a Keras layer trained by its caller's compile and fit.", [c("k1_layers", 49, "``LMU()`` is equivalent to doing ``RNN(LMUCell())``.")]),
    ("optimizer", "K2"): (NOT_STATED + " (two files fetched).", [c("k2_hippo", None), c("k2_transition", None)]),
    ("optimizer", "K3"): ("Not applicable (nothing trains).", [c("k3_analog", 295, "return LinearSystem((A, B, C, D), analog=True)")]),
    ("optimizer", "K4"): ("Not applicable.", [c("k4_c2d", 356, "def cont2discrete")]),
    # regularization
    ("regularization", "model"): ("A ridge (L2) penalty with the bias never penalized; GCV selects it over logspace(-6, 3, 60); the MLP uses weight decay and early stopping.", [c("m_model", 77, "the bias column is never"), c("m_readouts", 62, "np.logspace(-6.0, 3.0, 60)"), c("m_mlp", 71, "patience: int = 20")]),
    ("regularization", "K0"): ("None in the cell ('TODO: add regularizers'); the best-validation checkpoint (Mackey-Glass, psMNIST; early stopping commented out).", [c("k0_lmu", 138, "# TODO: add regularizers"), c("k0_mg", 8, "save_best_only=True", cell=6), c("k0_ps", 8, "save_best_only=True", cell=7)]),
    ("regularization", "K1"): ("Kernel, recurrent and bias regularizers and dropout, all off by default.", [c("k1_layers", 135, "kernel_regularizer=None,"), c("k1_layers", 140, "dropout=0,"), c("k1_layers", 141, "recurrent_dropout=0,")]),
    ("regularization", "K2"): (NOT_STATED + " (two files fetched).", [c("k2_hippo", None), c("k2_transition", None)]),
    ("regularization", "K3"): ("Not applicable.", [c("k3_analog", 295, "return LinearSystem((A, B, C, D), analog=True)")]),
    ("regularization", "K4"): ("Not applicable.", [c("k4_c2d", 356, "def cont2discrete")]),
    # typical d and theta
    ("typical_d_theta", "model"): ("d 16 by default (documented practical range ~4..64); theta data-driven, the median per-window elapsed time; the app's defaults d 16, theta None (data-driven), ridge 'gcv'.", [c("m_model", 93, "d: int = 16"), c("m_model", 65, "Practical range ~4..64."), c("m_model", 180, "theta = float(np.median(np.sum("), c("app_settings", 203, "default_d: int = 16"), c("app_settings", 213, 'default_ridge: float | Literal["gcv"] = "gcv"')]),
    ("typical_d_theta", "K0"): ("Capacity: d 100, theta T - 0.5 steps. psMNIST: d 256, theta 784 (the pixels), 212 hidden units. Mackey-Glass: d 4, theta 4, 49 units per layer.", [c("k0_cap", 80, "units=100", cell=2), c("k0_ps", 5, "order=256,", cell=6), c("k0_ps", 6, "theta=n_pixels,", cell=6), c("k0_ps", 4, "units=212", cell=6), c("k0_mg", 15, "order=4,", cell=5), c("k0_mg", 16, "theta=4,", cell=5), c("k0_mg", 50, "make_lmu(units=49, layers=layers)", cell=5)]),
    ("typical_d_theta", "K1"): (NOT_STATED + " (the layer's code and docstrings).", [c("k1_layers", None)]),
    ("typical_d_theta", "K2"): (NOT_STATED + " (two files fetched).", [c("k2_hippo", None), c("k2_transition", None)]),
    ("typical_d_theta", "K3"): ("Not applicable: any theta and order (the docstring's example delays 0.1 s at orders 4 to 8).", [c("k3_analog", 401, "Length of time-delay in seconds.")]),
    ("typical_d_theta", "K4"): ("Not applicable.", [c("k4_c2d", 356, "def cont2discrete")]),
    # drive timing
    ("drive_timing", "model"): ("u[k-1] is held over (t[k-1], t[k]] and drives the step into t[k], so the state read at step k excludes u[k] (the study harness's alignment 'current' shifts the window to drive with u[k]).", [c("m_lmu", 132, "Zero-order-hold convention: ``u[k-1]`` is held constant"), c("m_lmu", 161, "m = Abar @ m + Bbar * u[k - 1]"), c("m_lmu", 232, "u[:, k - 1, :]"), c("harness", 27, "``alignment: current`` -- the memory read at the window's last step includes the last observation")]),
    ("drive_timing", "K0"): ("Equation (4): the input at step t enters m_t before the hidden state reads m_t.", [c("k0_lmu", 193, "u = (K.dot(inputs, self.input_encoders) +"), c("k0_lmu", 197, "m = m + K.dot(m, self.AT) + K.dot(u, self.BT)"), c("k0_lmu", 202, "K.dot(m, self.memory_kernel))")]),
    ("drive_timing", "K1"): ("Equation (4): the cell's input at step t enters m_t.", [c("k1_layers", 378, "else inputs"), c("k1_layers", 412, "_m = tf.matmul(m, A) + tf.matmul(u, B)")]),
    ("drive_timing", "K2"): ("The transition classes discretize by the bilinear rule; their ZOH raises NotImplementedError. The drive's timing is not stated in the two files.", [c("k2_transition", 129, "def bilinear(self, dt, u, v, alpha=.5):"), c("k2_transition", 146, "def zoh(self, dt, u, v):"), c("k2_transition", 147, "raise NotImplementedError")]),
    ("drive_timing", "K3"): ("Within one call of nengolib's step function, equation (4)'s: the stepper writes y = C x + D u before it updates x, and for a system without passthrough (PadeDelay, LegendreDelay) make_step first multiplies by z, so a call's output includes that call's input. The comment says this makes the system behave as it does in Nengo; when Nengo's simulator delivers an input to the step function was not read. K0's capacity notebook cites nengolib issue 169 for its theta - 0.5 (the issue itself was not read).", [c("k3_system", 176, "self.output[...] = np.dot(self._c, self._x) + self._d*u"), c("k3_system", 208, "if not sys.has_passthrough:"), c("k3_system", 209, "# This makes our system behave like it does in Nengo"), c("k3_system", 210, "sys *= z  # discrete shift of the system to remove delay"), c("k0_cap", 60, "# nengolib/issues/169", cell=2)]),
    ("drive_timing", "K4"): ("Not applicable: the zero-order hold holds the input over each step; the pairing of an input with a step is the caller's.", [c("k4_c2d", 404, "The Zero-Order Hold (zoh) method is based on")]),
    # layers
    ("layers", "model"): ("One fixed memory per feature and a single readout; no hidden layer, no stacking; standalone (no cascade head).", [c("m_model", 12, "Each of the ``F`` input features drives"), c("m_model", 18, "D-WS4-3 — standalone.")]),
    ("layers", "K0"): ("Capacity: one LMU-0 cell (a linear hidden layer of 5 units). Mackey-Glass: 4 stacked LMU layers of 49 units and a linear Dense output. psMNIST: one LMU layer of 212 units and a softmax Dense output.", [c("k0_cap", 61, "hidden_activation='linear',", cell=2), c("k0_mg", 48, "layers = 4", cell=5), c("k0_mg", 28, "activation='linear'", cell=5), c("k0_ps", 4, "return RNN(LMUCell(units=212,", cell=6), c("k0_ps", 21, "model.add(Dense(10, activation='softmax'))", cell=6)]),
    ("layers", "K1"): ("A cell (LMUCell) in an RNN (the LMU layer), with an optional hidden cell; LMUFeedforward, the convolutional variant without memory recurrence.", [c("k1_layers", 49, "``LMU()`` is equivalent to doing ``RNN(LMUCell())``."), c("k1_layers", 183, "if self.hidden_cell is None:"), c("k1_layers", 863, 'conv_mode="fft",')]),
    ("layers", "K2"): (NOT_STATED + " (two files fetched).", [c("k2_hippo", None), c("k2_transition", None)]),
    ("layers", "K3"): ("Not applicable: a synapse (an LTI system).", [c("k3_analog", 295, "return LinearSystem((A, B, C, D), analog=True)")]),
    ("layers", "K4"): ("Not applicable.", [c("k4_c2d", 356, "def cont2discrete")]),
    # readout timing
    ("readout_timing", "model"): ("Many-to-one: the memory at each window's last valid step; a dense many-to-many readout is not implemented.", [c("m_model", 128, "the last valid step, many-to-one"), c("m_model", 168, "dense many-to-many readout is a deferred WS-4 increment")]),
    ("readout_timing", "K0"): ("Capacity: every step (return_sequences=True), scored from step T on. psMNIST: the last step (return_sequences=False).", [c("k0_cap", 76, "return_sequences=True,", cell=2), c("k0_cap", 112, "test_Y[:, T:, :] - hat_Y[:, T:, :]", cell=2), c("k0_ps", 14, "return_sequences=False,", cell=6)]),
    ("readout_timing", "K1"): ("The caller's choice: return_sequences=False (the default) returns the last step's output, True the whole sequence.", [c("k1_layers", 620, "return_sequences=False,"), c("k1_layers", 587, "If True, return the full output sequence. Otherwise, return just the last")]),
    ("readout_timing", "K2"): (NOT_STATED + " (two files fetched).", [c("k2_hippo", None), c("k2_transition", None)]),
    ("readout_timing", "K3"): ("Every step (a filter's output).", [c("k3_system", 176, "self.output[...] = np.dot(self._c, self._x) + self._d*u")]),
    ("readout_timing", "K4"): ("Not applicable.", [c("k4_c2d", 356, "def cont2discrete")]),
    # K5 (decision_rules.md, addendum 2: added after K5 landed, before any K5 output was compared)
    ("what_trains", "K5"): ("Nothing: a reference for the memory alone (equation (2) in integers, the exact ZOH, the trajectory).", [c("k5_statement", 1, "an independent reference for the Legendre Memory Unit memory"), c("k5_statement", 31, "writes eq. (2) literally in integers")]),
    ("normalization", "K5"): ("None: the input drives the memory as given.", [c("k5_statement", 175, "in float64, m ← Ā m + B̄ · drive.")]),
    ("theta_units", "K5"): ("The gaps' own units (the step enters as a fraction of the window).", [c("k5_statement", 9, "τ = Δ/θ is the step as a fraction of the window length;"), c("k5_module", 274, "for the step delta (same units as theta)")]),
    ("initialization", "K5"): ("A zero initial state by default.", [c("k5_module", 285, "The state at t_0 is m0 (zeros by default)")]),
    ("optimizer", "K5"): ("Not applicable (nothing trains).", [c("k5_statement", 1, "an independent reference for the Legendre Memory Unit memory")]),
    ("regularization", "K5"): ("Not applicable.", [c("k5_statement", 1, "an independent reference for the Legendre Memory Unit memory")]),
    ("typical_d_theta", "K5"): ("None stated; its self-tests span d 1 to 64.", [c("k5_statement", 206, "### T04 float64 rounding, d = 1..64")]),
    ("drive_timing", "K5"): ("Both, by choice: 'a' (end: u_k over the gap ending at t_k, which it identifies as equation (4)'s) and 'b' (start: u_(k-1) held over that gap, the model's).", [c("k5_statement", 118, '**(a) "end"**'), c("k5_statement", 119, '**(b) "start"** (a hold of the last observed value)'), c("k5_statement", 125, "**Convention (a).**"), c("k5_module", 286, 'convention "a" ("end")'), c("k5_module", 287, 'convention "b" ("start")')]),
    ("layers", "K5"): ("The memory only.", [c("k5_statement", 1, "an independent reference for the Legendre Memory Unit memory")]),
    ("readout_timing", "K5"): ("Every sample: the whole trajectory m_1 to m_K.", [c("k5_module", 283, "Every state m_1 .. m_K for samples")]),
}


def source_lines(path: Path, cell: int | None) -> list[str]:
    """A .py file's lines, or one notebook cell's source lines."""
    if cell is None:
        with open(path, encoding="utf-8") as fh:
            return fh.read().splitlines()
    with open(path, encoding="utf-8") as fh:
        notebook = json.load(fh)
    return "".join(notebook["cells"][cell]["source"]).splitlines()


def verify_citation(cite: dict[str, Any], files: dict[str, Path]) -> dict[str, Any]:
    path = files[cite["file_key"]]
    out = {**cite, "file": common.rel(path), "exists": path.is_file()}
    if not path.is_file():
        out["verified"] = False
        out["problem"] = "file missing"
        return out
    if cite["line"] is None:
        out["verified"] = True
        out["kind"] = "file read in full; it does not state the item"
        return out
    lines = source_lines(path, cite["cell"])
    index = cite["line"] if cite["cell"] is not None else cite["line"] - 1
    text = lines[index] if 0 <= index < len(lines) else ""
    out["line_text"] = text.strip()[:200]
    out["verified"] = bool(cite["quote"]) and cite["quote"] in text
    if not out["verified"]:
        out["problem"] = "quotation not at the locator"
    return out


def markdown_table(rows: list[dict[str, Any]]) -> str:
    columns = ["model", "K0", "K1", "K2", "K3", "K4", "K5"]
    head = "| Row | " + " | ".join(columns) + " |"
    rule = "| --- | " + " | ".join("---" for _ in columns) + " |"
    body = []
    for row in rows:
        cells = []
        for impl in columns:
            entry = row["cells"][impl]
            locators = "; ".join(cite_label(ci) for ci in entry["citations"])
            text = entry["text"].replace("|", "/")
            cells.append(f"{text}" + (f" ({locators})" if locators else ""))
        body.append(f"| {row['label']} | " + " | ".join(cells) + " |")
    legend = "\n".join(f"- {k}: {v}" for k, v in IMPLEMENTATIONS.items())
    return f"# C6 -- the operational table (line L4)\n\nGenerated by `util/ad-hoc/2026-12-07_lmu_reeval_l4_c6_operational.py`; every locator is verified by that script (`c6_operational.json` holds each quotation and each cited file's sha256). A notebook locator is cell:line, both counted from 0.\n\n{legend}\n\n{head}\n{rule}\n" + "\n".join(body) + "\n"


def cite_label(cite: dict[str, Any]) -> str:
    name = Path(cite["file"]).name
    if cite["line"] is None:
        return f"{name}, read in full"
    if cite["cell"] is not None:
        return f"{name} cell {cite['cell']}:{cite['line']}"
    return f"{name}:{cite['line']}"


def main() -> int:
    started = common.cpu_seconds()
    record = common.activate_pinned()
    files = file_map()
    k5 = common.k5_status()
    rows = []
    problems = []
    for row_key, label in ROWS:
        cells = {}
        for impl in IMPLEMENTATIONS:
            if impl == "K5" and not k5["usable"]:
                cells[impl] = {"text": "pending: K5 had not landed when this table was generated", "citations": [], "pending": True}
                continue
            text, cites = TABLE[(row_key, impl)]
            verified = [verify_citation(ci, files) for ci in cites]
            problems += [f"{row_key}/{impl}: {v['file']}:{v.get('cell')}:{v['line']} {v.get('problem')}" for v in verified if not v["verified"]]
            cells[impl] = {"text": text, "citations": verified}
        rows.append({"row": row_key, "label": label, "cells": cells})
    cited_files = sorted({ci["file_key"] for (_, impl), (_, cites) in TABLE.items() for ci in cites if impl != "K5" or k5["usable"]})
    file_hashes = {key: {"path": common.rel(files[key]), "sha256": common.sha256_file(files[key])} for key in cited_files}
    n_cells = sum(1 for r in rows for cell in r["cells"].values() if not cell.get("pending"))
    n_cites = sum(len(cell["citations"]) for r in rows for cell in r["cells"].values() if not cell.get("pending"))
    out = {
        "comparison": "C6",
        "what": "the operational table: every cell cites its implementation's code or documentation (plan Part 9, C6)",
        "provenance": common.provenance(__file__, record, []),
        "implementations": IMPLEMENTATIONS,
        "rows": rows,
        "cited_files": file_hashes,
        "k5_status": k5,
        "counts": {"cells": n_cells, "citations": n_cites, "unverified": len(problems)},
        "pass_rule": "every cell cites its source and every locator verifies (decision_rules.md, C6)",
        "outcome": "PASS" if not problems else "FAIL",
        "problems": problems,
        "pr_6_4": "not read for E1 (C6 is descriptive; PR-6.4 reads C1 to C3)",
    }
    md = markdown_table(rows)
    with open(OUT_MD, "w", encoding="utf-8") as fh:
        fh.write(md)
    out["outputs"] = {OUT_MD.name: common.sha256_file(OUT_MD)}
    out["cpu_seconds"] = {k: v - started[k] for k, v in common.cpu_seconds().items()}
    digest = common.write_json(OUT_JSON, out)
    common.log_step(f"C6: {out['outcome']} ({n_cells} cells, {n_cites} citations, {len(problems)} unverified); {common.rel(OUT_JSON)} sha256 {digest[:12]}; K5 usable={k5['usable']}")
    print(json.dumps({"outcome": out["outcome"], "counts": out["counts"], "problems": problems}, indent=1))
    return 0 if not problems else 1


if __name__ == "__main__":
    raise SystemExit(main())
