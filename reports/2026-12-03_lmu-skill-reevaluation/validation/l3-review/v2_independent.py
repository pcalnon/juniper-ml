"""L3 result review: an independent check of V2, written from the LMU paper (Voelker et al. 2019) equations (2) and (3),
not from the L3 script. Paths:

* basis: equation (3) implemented here in mpmath, cross-checked against mpmath.legendre(i, 2r - 1), against the pinned
  model's decode_weights on the grid k/1000 (d 12, the paper's Figure 1);
* (A, B): equation (2) in integers against the model's lmu_matrices;
* impulse response: the model's own rollout_batch (u[0] = 1 held one step) against an mpmath ZOH recursion
  (Abar = mp.expm(A h), Bbar = A^-1 (Abar - I) B) at 30 digits; DC gain and centroid by direct mpmath sums, by mpmath
  resolvents, and the DC gain by exact rationals (-A^-1 B = e_0 would make it exactly 1);
* the continuous-time first moment of c(r) (theta s I - A)^-1 B in exact rationals (= r theta?), so the ideal centroid
  of a held pulse is theta' + dt/2 and any discrete offset is sampling;
* the r = 0 centroid offset against the sampling step (is it "too narrow for 1-day sampling"?);
* transfer function: my own numpy scan of |c(r) (jxI - A)^-1 B - exp(-j x r)| on logspace(-2, 3, 2001), the first
  grid point above 0.1 confirmed at that point and the one before in mpmath (30 digits), and the crossing refined by
  bisection in mpmath; the periods 2 pi theta / x at theta 44 and 91.
Writes tmp/reeval-l3-review/v2_independent.json.
"""

import importlib.util
import json
import math
import sys
import time
from fractions import Fraction
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
OUT = REPO / "tmp" / "reeval-l3-review" / "v2_independent.json"
COMMITTED = REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "l3" / "v2_basis_and_delay.json"
HELPER = REPO / "util" / "ad-hoc" / "2026-12-03_lmu_reeval_pinned_env.py"

t0 = time.time()
spec = importlib.util.spec_from_file_location("lmu_reeval_pinned_env", HELPER)
pinned = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = pinned
spec.loader.exec_module(pinned)
record = pinned.activate(blas_threads="1")

import mpmath as mp  # noqa: E402
import numpy as np  # noqa: E402
from juniper_recurrence_model.units.lmu_varstep import VariableStepLMUMemory, lmu_matrices  # noqa: E402

mp.mp.dps = 30
RATIOS = (Fraction(0), Fraction(1, 4), Fraction(1, 2), Fraction(3, 4), Fraction(1))


# ---- the paper, written here ----
def eq2(d):
    """Equation (2): a_ij = (2i+1) * (-1 if i < j else (-1)^(i-j+1)); b_i = (2i+1) (-1)^i."""
    a = [[(2 * i + 1) * ((-1) if i < j else (-1) ** (i - j + 1)) for j in range(d)] for i in range(d)]
    b = [(2 * i + 1) * (-1) ** i for i in range(d)]
    return a, b


def eq3_mp(i, r):
    """Equation (3): P_i(r) = (-1)^i sum_{j=0}^{i} binom(i, j) binom(i+j, j) (-r)^j, in mpmath."""
    total = mp.mpf(0)
    for j in range(i + 1):
        total += mp.binomial(i, j) * mp.binomial(i + j, j) * (-r) ** j
    return total if i % 2 == 0 else -total


def eq3_frac(i, r):
    total = Fraction(0)
    for j in range(i + 1):
        total += math.comb(i, j) * math.comb(i + j, j) * (-r) ** j
    return total if i % 2 == 0 else -total


def frac_solve(a, b):
    """Exact Gaussian elimination: a (list of lists of Fraction), b (list of Fraction) -> x with a x = b."""
    n = len(a)
    m = [[Fraction(v) for v in row] + [Fraction(b[i])] for i, row in enumerate(a)]
    for col in range(n):
        piv = next(r for r in range(col, n) if m[r][col] != 0)
        m[col], m[piv] = m[piv], m[col]
        for r in range(n):
            if r != col and m[r][col] != 0:
                f = m[r][col] / m[col][col]
                m[r] = [x - f * y for x, y in zip(m[r], m[col])]
    return [m[i][n] / m[i][i] for i in range(n)]


out = {"what": "independent V2 check for the L3 result review", "activate_pins": record["pins_verified"]["model"], "blas": record["blas"]["requested_threads"]}

# ---- (1) basis at d 12 ----
d12 = 12
mem12 = VariableStepLMUMemory(d12, 1.0)
grid = [Fraction(k, 1000) for k in range(1001)]
max_model_vs_eq3 = mp.mpf(0)
max_eq3_vs_mplegendre = mp.mpf(0)
max_abs_on_unit = mp.mpf(0)
for r in grid:
    rm = mp.mpf(r.numerator) / r.denominator
    w = mem12.decode_weights(float(r))
    for i in range(d12):
        p = eq3_mp(i, rm)
        max_model_vs_eq3 = max(max_model_vs_eq3, abs(mp.mpf(float(w[i])) - p))
        max_eq3_vs_mplegendre = max(max_eq3_vs_mplegendre, abs(p - mp.legendre(i, 2 * rm - 1)))
        max_abs_on_unit = max(max_abs_on_unit, abs(p))
out["basis_d12"] = {
    "max_abs_model_decode_weights_minus_eq3_mpmath30": float(max_model_vs_eq3),
    "max_abs_eq3_minus_mpmath_legendre_2r_minus_1": float(max_eq3_vs_mplegendre),
    "eq3_endpoints_P_i_0": [int(eq3_frac(i, Fraction(0))) for i in range(d12)],
    "eq3_endpoints_P_i_1": [int(eq3_frac(i, Fraction(1))) for i in range(d12)],
    "max_abs_P_i_on_0_1": float(max_abs_on_unit),
}

# ---- (2) A, B ----
ab = {}
for d in (12, 16):
    a_p, b_p = eq2(d)
    a_m, b_m = lmu_matrices(d)
    ab[str(d)] = bool(np.array_equal(a_m, np.array(a_p, dtype=float)) and np.array_equal(b_m[:, 0], np.array(b_p, dtype=float)))
out["A_B_equal_eq2"] = ab

# ---- (3) DC gain theory and continuous-time first moment, exact rationals ----
theory = {}
for d in (12, 16):
    a_p, b_p = eq2(d)
    x1 = frac_solve(a_p, b_p)  # A^-1 B
    neg_ainv_b = [-v for v in x1]
    x2 = frac_solve(a_p, x1)  # A^-2 B
    rows = []
    for r in RATIOS:
        c = [eq3_frac(i, r) for i in range(d)]
        dc = sum(ci * v for ci, v in zip(c, neg_ainv_b))
        first = sum(ci * v for ci, v in zip(c, x2))  # theta * c A^-2 B / theta: moment / theta
        tau_over_theta = first / dc  # continuous impulse-response centroid / theta
        rows.append({"r": str(r), "dc_gain_exact": str(dc), "centroid_over_theta_exact": str(tau_over_theta), "centroid_equals_r_exactly": tau_over_theta == r})
    theory[str(d)] = {"minus_Ainv_B_is_e0": neg_ainv_b == [1] + [0] * (d - 1), "per_r": rows}
out["continuous_time_exact"] = theory


# ---- (4) impulse responses: the model's rollout against an mpmath ZOH recursion ----
def mp_zoh(d, h):
    a_p, b_p = eq2(d)
    am = mp.matrix(a_p)
    bm = mp.matrix(b_p)
    abar = mp.expm(am * h)
    bbar = mp.lu_solve(am, (abar - mp.eye(d)) * bm)
    return am, bm, abar, bbar


def impulse_case(d, theta, gap, n_steps):
    mem = VariableStepLMUMemory(d, theta)
    u = np.zeros((1, n_steps, 1))
    u[0, 0, 0] = 1.0
    dt = np.zeros((1, n_steps))
    dt[0, 1:] = gap
    states = mem.rollout_batch(u, dt)[0, :, 0, :]  # (n_steps, d)
    h = mp.mpf(gap) / mp.mpf(theta)
    _am, _bm, abar, bbar = mp_zoh(d, h)
    eye = mp.eye(d)
    # mpmath states: m_0 = 0, m_1 = Bbar, m_k = Abar m_{k-1}
    ref = np.zeros((n_steps, d))
    ref_mp = [None] * n_steps
    m = bbar
    for k in range(1, n_steps):
        if k > 1:
            m = abar * m
        ref_mp[k] = m
        ref[k] = [float(m[i]) for i in range(d)]
    state_rel_err = float(np.linalg.norm(states - ref) / np.linalg.norm(ref))
    res1 = mp.lu_solve(eye - abar, bbar)
    res2 = mp.lu_solve(eye - abar, res1)
    rows = []
    for r in RATIOS:
        rm = mp.mpf(r.numerator) / r.denominator
        c_mp = [eq3_mp(i, rm) for i in range(d)]
        c_np = np.array([float(v) for v in c_mp])
        g = states @ c_np  # the model's decoded response
        k = np.arange(n_steps, dtype=float)
        dc_model = float(np.sum(g))
        cen_model = float(np.sum(k * g) / dc_model)
        s0_direct = mp.fsum(mp.fsum(c_mp[i] * ref_mp[kk][i] for i in range(d)) for kk in range(1, n_steps))
        s1_direct = mp.fsum(kk * mp.fsum(c_mp[i] * ref_mp[kk][i] for i in range(d)) for kk in range(1, n_steps))
        s0_res = mp.fsum(c_mp[i] * res1[i] for i in range(d))
        s1_res = mp.fsum(c_mp[i] * res2[i] for i in range(d))
        ideal = float(rm) * theta / gap + 0.5
        rows.append({
            "r": float(rm),
            "dc_model_minus_1": dc_model - 1.0,
            "dc_mp_resolvent_minus_1": float(s0_res - 1),
            "dc_mp_direct_sum_minus_1": float(s0_direct - 1),
            "centroid_model_steps": cen_model,
            "centroid_mp_resolvent_steps": float(s1_res / s0_res),
            "centroid_mp_direct_steps": float(s1_direct / s0_direct),
            "ideal_steps": ideal,
            "centroid_model_minus_ideal_steps": cen_model - ideal,
            "centroid_mp_resolvent_minus_ideal_steps": float(s1_res / s0_res) - ideal,
            "centroid_model_minus_mp_resolvent_steps": cen_model - float(s1_res / s0_res),
        })
    return {"d": d, "theta": theta, "gap": gap, "n_steps": n_steps, "state_rel_err_model_vs_mpmath_zoh": state_rel_err, "per_r": rows}


committed = json.loads(COMMITTED.read_text(encoding="utf-8"))
n_paper = committed["impulse_paper_point"]["n_steps"]
n_study = committed["impulse_study_point"]["n_steps"]
out["impulse_paper_point"] = impulse_case(12, 1.0, 1e-3, n_paper)
out["impulse_study_point"] = impulse_case(16, 91.0, 1.0, n_study)

# ---- (5) the r = 0 offset against the sampling step (closed-form mpmath resolvents) ----
sampling = []
for gap in (1.0, 0.5, 0.25, 0.1, 0.01):
    h = mp.mpf(gap) / 91
    _am, _bm, abar, bbar = mp_zoh(16, h)
    eye = mp.eye(16)
    res1 = mp.lu_solve(eye - abar, bbar)
    res2 = mp.lu_solve(eye - abar, res1)
    c0 = [eq3_mp(i, mp.mpf(0)) for i in range(16)]
    s0 = mp.fsum(c0[i] * res1[i] for i in range(16))
    s1 = mp.fsum(c0[i] * res2[i] for i in range(16))
    cen_steps = s1 / s0
    sampling.append({"gap_days": gap, "centroid_minus_ideal_steps": float(cen_steps - mp.mpf("0.5")), "centroid_minus_ideal_days": float((cen_steps - mp.mpf("0.5")) * gap)})
out["r0_offset_vs_sampling_step_d16_theta91"] = sampling

# ---- (6) transfer function crossings ----
x_grid = np.logspace(-2, 3, 2001)


def h_np(d, r, xs):
    a_p, b_p = eq2(d)
    a_f = np.array(a_p, dtype=float)
    b_f = np.array(b_p, dtype=float)
    c = np.array([float(eq3_frac(i, r)) for i in range(d)])
    return np.array([c @ np.linalg.solve(1j * x * np.eye(d) - a_f, b_f) for x in xs])


def err_mp(d, r, x):
    a_p, b_p = eq2(d)
    lhs = mp.matrix(d, d)
    for i in range(d):
        for j in range(d):
            lhs[i, j] = -a_p[i][j] + (mp.mpc(0, x) if i == j else 0)
    sol = mp.lu_solve(lhs, mp.matrix(b_p))
    rm = mp.mpf(r.numerator) / r.denominator
    hval = mp.fsum(eq3_mp(i, rm) * sol[i] for i in range(d))
    return abs(hval - mp.exp(mp.mpc(0, -x * rm)))


tf_rows = []
for d in (12, 16):
    for r in RATIOS:
        h = h_np(d, r, x_grid)
        err = np.abs(h - np.exp(-1j * x_grid * float(r)))
        above = np.nonzero(err > 0.1)[0]
        idx = int(above[0])
        x_first = float(x_grid[idx])
        e_at = err_mp(d, r, mp.mpf(x_first))
        e_before = err_mp(d, r, mp.mpf(float(x_grid[idx - 1])))
        # spot-check the numpy scan below the crossing in mpmath (every 40th grid point)
        spot = max(abs(float(err_mp(d, r, mp.mpf(float(x_grid[j])))) - float(err[j])) for j in range(0, idx, 40))
        lo, hi = mp.mpf(float(x_grid[idx - 1])), mp.mpf(x_first)
        for _ in range(60):
            mid = (lo + hi) / 2
            if err_mp(d, r, mid) > mp.mpf("0.1"):
                hi = mid
            else:
                lo = mid
        tf_rows.append({"d": d, "r": float(r), "first_grid_x_above_0_1": x_first, "over_d": x_first / d, "mp_err_at_first": float(e_at), "mp_err_at_previous": float(e_before), "crossing_bisected": float(hi), "crossing_bisected_over_d": float(hi) / d, "max_numpy_minus_mpmath_err_below_crossing_spot": spot})
out["transfer_function"] = tf_rows
out["periods_days_d16"] = [{"theta": th, "r": row["r"], "period_grid": 2 * math.pi * th / row["first_grid_x_above_0_1"], "period_bisected": 2 * math.pi * th / row["crossing_bisected"]} for th in (44.0, 91.0) for row in tf_rows if row["d"] == 16]

# ---- (7) the same numbers from the committed JSON, side by side ----
cmp = {}
for case in ("impulse_paper_point", "impulse_study_point"):
    mine = out[case]["per_r"]
    theirs = committed[case]["per_theta_prime"]
    cmp[case] = [{"r": m["r"], "dc_err_model_mine": m["dc_model_minus_1"], "dc_err_model_committed": t["dc_gain"]["error_vs_ideal_path_a"], "centroid_err_mine_model": m["centroid_model_minus_ideal_steps"], "centroid_err_committed": t["centroid_steps"]["error_vs_ideal_path_a"], "centroid_mine_mp_vs_committed_path_b": m["centroid_mp_resolvent_steps"] - t["centroid_steps"]["path_b_expm_resolvent"]} for m, t in zip(mine, theirs)]
cmp["transfer_function_first_x"] = [{"d": m["d"], "r": m["r"], "mine": m["first_grid_x_above_0_1"], "committed": t["first_theta_omega_with_error_above_level"], "equal": m["first_grid_x_above_0_1"] == t["first_theta_omega_with_error_above_level"]} for m, t in zip(tf_rows, committed["transfer_function"]["rows"])]
cmp["basis_committed_max_abs_diff"] = committed["basis"]["max_abs_diff_model_vs_exact_eq3"]
out["versus_committed"] = cmp
out["seconds"] = round(time.time() - t0, 1)
OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
print("wrote", OUT, "in", out["seconds"], "s")
