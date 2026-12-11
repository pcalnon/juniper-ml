# K5: an independent reference for the Legendre Memory Unit memory, written from the 2019 paper alone

- **Brief**: `tmp/reeval/briefs/L4_K5.md` (LMU skill reevaluation, layer L4, reference K5). Written 2026-12-07 to 2026-12-08 (UTC).
- **Module**: `util/ad-hoc/2026-12-07_lmu_reeval_l4_k5_reference.py`, sha256 `f8c5c4a36a8833848e101e87579d50074436d93d1e0195c8e7052ab957120314` (numpy and mpmath only; no scipy anywhere in the file).
- **Self-test**: `selftest.json` in this directory (10 of 10 tests passed; section 5).
- **Source, the only one consulted**: A. R. Voelker, I. Kajić, C. Eliasmith, "Legendre Memory Units: Continuous-Time Representation in Recurrent Neural Networks", NeurIPS 2019. I read the unannotated PDF `papers/NeurIPS-2019-legendre-memory-units-continuous-time-representation-in-recurrent-neural-networks-Paper.pdf` (sha256 `13e1a811ac82a8fcadf2dc1d9c43e9b9d9d5aa694869c11fea521b4b6b2ff848`, 10 pages) through my own `pdftotext -layout` extraction (poppler 26.01.0). Page numbers are PDF pages: equations (1)-(5) are on p. 2, (6)-(7) on p. 3.

Notation used below:
- τ = Δ/θ is the step as a fraction of the window length;
- r = θ'/θ ∈ [0, 1];
- C(r) = [P_0(r), …, P_{d−1}(r)];
- e0 = (1, 0, …, 0)ᵀ and e1 = (0, 1, 0, …, 0)ᵀ.

## 1. The continuous-time memory (item 1)

### 1.1 What the paper states

- **Eq. (1), p. 2**: θ ṁ(t) = A m(t) + B u(t). Here m(t) ∈ ℝ^d, and the memory holds a sliding window of length θ > 0 over the scalar input u(t).
- **Eq. (2), p. 2**:
  - A = [a]_ij ∈ ℝ^{d×d}, with a_ij = (2i+1) · (−1 if i < j; (−1)^{i−j+1} if i ≥ j).
  - B = [b]_i ∈ ℝ^{d×1}, with b_i = (2i+1)(−1)^i.
  - Indices run over i, j ∈ [0, d−1]. The matrices are "derived through the use of Padé approximants".
- **Eq. (3), p. 2**: u(t − θ') ≈ Σ_{i=0}^{d−1} P_i(θ'/θ) m_i(t) for 0 ≤ θ' ≤ θ, where P_i(r) = (−1)^i Σ_{j=0}^{i} C(i, j) C(i+j, j) (−r)^j is "the i-th shifted Legendre polynomial".
- **Supporting text**:
  - p. 3: "When d = 1, the memory is analogous to … a leaky integrator with time-constant θ".
  - p. 6: the memory is "derived from the Padé approximants of the delay line expanded about the zeroth frequency". Its phase space maps onto the shifted Legendre polynomials "up to a constant scaling factor".
  - p. 7, Figure 6 caption: "The ith state-variable continuously integrates its input with a gain of (2i + 1) θ^−1". That gain is the row factor of eq. (2) divided by the θ of eq. (1).

### 1.2 What the module does

- `lmu_matrices_int(d)` writes eq. (2) literally in integers. `lmu_matrices(d)` returns the same matrices in float64, which is exact: every entry is an integer of magnitude below 2d.
- `decoder_exact(d, r)` evaluates the explicit sum of eq. (3) in exact rational arithmetic.
- `decoder(d, θ, θ')` takes r = θ'/θ as the exact ratio of its two float64 inputs, and rounds each P_i(r) to the nearest float64.

The sum is evaluated exactly for a reason. At d = 64 its terms reach C(63, j) C(63+j, j) ≈ 10^36 with alternating signs, so a float64 evaluation of eq. (3) as written would be meaningless. numpy's Legendre recurrence at x = 2r − 1 agrees with the exact values (T02).

### 1.3 Properties derived from eq. (2) and (3)

These are used in sections 2-3 and checked in T01 and T02.

**F1. A e0 = −B.**
- In column 0, i ≥ j = 0 throughout, so a_i0 = (2i+1)(−1)^{i+1} = −b_i.
- Hence for a constant input u the equilibrium of eq. (1) is m* = u e0, and the decoder returns P_0(r) u = u.
- So the DC gain is 1 at every θ'.

**F2. A (e0 + e1) = −2 e0 for d ≥ 2.**
- Row 0: a_00 + a_01 = −1 − 1 = −2.
- Row i ≥ 1: (2i+1)[(−1)^{i+1} + (−1)^i] = 0.
- So A^{−1} e0 = −(e0 + e1)/2.

**F3. A is invertible for every d ≥ 1, with det A = (−1)^d 2^{d−1} ∏_{i<d}(2i+1).**
- Write A = D S, with D = diag(2i+1) and s_ij = −1 for i < j, (−1)^{i−j+1} for i ≥ j.
- For k = d−1 down to 1, add row k−1 of S to row k. Each step uses the original row k−1, so the determinant does not change.
- In the new row k:
  - columns j ≤ k−1 give (−1)^{k−j+1} + (−1)^{k−j} = 0;
  - column k gives (−1) + (−1) = −2;
  - columns j > k give (−1) + (−1) = −2.
- Row 0 stays all −1, so the result is upper triangular with diagonal (−1, −2, …, −2). Hence det S = (−1)^d 2^{d−1}.
- T01 checks this exactly for d = 1..64 by fraction-free elimination.

**F4. trace A = −d².** By Liouville's formula, det Ā(τ) = e^{−d²τ} (checked in T05).

**F5. The window is exact for low-degree polynomials, and the full window is a Padé approximant.**
- With θ = 1, the transfer function from u to C(r) m is H_r(s) = C(r)(sI − A)^{−1}B = Σ_n c_n(r) s^n, where c_n(r) = −C(r) A^{−(n+1)} B.
- A pure delay r has the coefficients (−r)^n/n!.
- In exact arithmetic (T02, d = 1..10), c_n(r) = (−r)^n/n! for every n ≤ d−1 at every r tested. So in steady state the memory reproduces delayed polynomials of degree ≤ d−1 exactly anywhere in the window.
- At r = 1 the match runs through n = 2d−1 and fails at n = 2d. So the full-window output is the [d−1/d] Padé approximant of e^{−θs}, as p. 2 and p. 6 say.
- F1 and F2 give the first two terms directly: c_0 = 1, and c_1 = −r for d ≥ 2.

**F6. A is stable.**
- The spectral abscissa of A is negative for every d tested (T01): −1 at d = 1, −6.49 at d = 16, −11.45 at d = 64.
- So every eigenvalue of Ā(τ) = e^{τA} lies inside the unit circle, and I − Ā(τ) is invertible.

## 2. Exact zero-order hold at an arbitrary step (item 2)

### 2.1 Derivation

Eq. (1) is ṁ = (A/θ) m + (B/θ) u. Take one step of length Δ starting at t₀, with u held at a constant value c. Variation of constants gives

m(t₀ + Δ) = e^{AΔ/θ} m(t₀) + ∫₀^Δ e^{A(Δ−s)/θ} (B/θ) c ds = Ā m(t₀) + B̄ c,

where τ = Δ/θ, **Ā(τ) = e^{τA}**, and **B̄(τ) = (∫₀^τ e^{σA} dσ) B** (substitute σ = (Δ − s)/θ).

**No inverse of A is needed.**
1. Let M = [[A, B], [0, 0]], a (d+1) × (d+1) matrix.
2. By induction, M^n = [[A^n, A^{n−1}B], [0, 0]] for n ≥ 1, since M^{n+1} = M·M^n = [[A^{n+1}, A^n B], [0, 0]].
3. So exp(τM) = I + Σ_{n≥1} τ^n M^n/n! = [[e^{τA}, Σ_{n≥1} τ^n A^{n−1} B/n!], [0, 1]].
4. Σ_{n≥1} τ^n A^{n−1}/n! = ∫₀^τ Σ_{n≥0} σ^n A^n/n! dσ = ∫₀^τ e^{σA} dσ, by termwise integration of an entire series.
5. Hence **exp(τM) = [[Ā, B̄], [0, 1]]** for any square A, singular or not.

A happens to be invertible (F3). That gives two closed forms, B̄ = A^{−1}(Ā − I)B and, with F1, **B̄ = (I − Ā) e0**. Both are tested as identities in T05; neither is used in the computation.

### 2.2 How it ties to the paper

- Eq. (4), p. 2, maps the memory onto m_t = Ā m_{t−1} + B̄ u_t, with "(Ā, B̄) … the discretized matrices provided by the ODE solver for some time-step Δt relative to the window length θ".
- Eq. (5), p. 2, is the Euler example: Ā = (Δt/θ)A + I, B̄ = (Δt/θ)B.
- p. 2 continues: "We also consider discretization methods such as zero-order hold (ZOH)".
- p. 3: "Equation 2 and ZOH are used to initialize the weights of the memory cell (Ā, B̄)".

The paper gives no ZOH formula. The one above is the standard derivation from eq. (1), with the input held constant over the step. Eq. (5) is its first-order truncation: Ā − (I + τA) = τ²A²/2 + O(τ³) (T03c).

### 2.3 Computation

1. `zoh_pair_mp(d, θ, Δ)` builds τM, with τ = Δ/θ formed from the two float64 inputs.
2. It calls `mpmath.expm` (Taylor method; mpmath 1.3.0, pure-Python backend) at 60 significant digits, and again at 100.
3. It accepts the result when every entry of the two runs agrees to at least 20 significant digits. Otherwise both precisions step up by 40 and the check repeats.
4. It returns the finer values.
5. `zoh_pair(d, θ, Δ)` rounds each entry of the finer values to the nearest float64 (ties to even), exactly: the mpf's binary value becomes a Fraction, and Python's integer division rounds correctly. The rounding does not go through `float(mpf)`, whose rounding mode the mpmath docstrings I read do not state.

**Why two runs.** For d = 64 and τ = 10 the entries of Ā are about 10^−47 to 10^−52 (spectral abscissa −11.45). A single 60-digit run keeps only about 23 significant digits on them; a development probe measured this before the self-test. The two-run check catches losses like this wherever they occur.

## 3. The two drive conventions on variable gaps (item 3)

### 3.1 The per-gap updates

Samples (t_k, u_k), k = 1..K, arrive at strictly increasing times, with gaps Δ_k = t_k − t_{k−1} > 0. The state at t₀ is m₀. The input is piecewise constant between samples, and the update over each interval is the exact ZOH of section 2.

- **(a) "end"**: u(t) = u_k on (t_{k−1}, t_k], so **m_k = Ā(Δ_k) m_{k−1} + B̄(Δ_k) u_k**. The state at t_k has already seen u_k.
- **(b) "start"** (a hold of the last observed value): u(t) = u_{k−1} on (t_{k−1}, t_k], where u₀ is the value held before the first sample (0 by default). So **m_k = Ā(Δ_k) m_{k−1} + B̄(Δ_k) u_{k−1}**. The state at t_k has not yet seen u_k.

Each convention is exact for its own piecewise-constant input (T06). They pair each gap with a different sample, so on irregular gaps they are genuinely different systems. At a constant gap with u₀ = 0, (b) is (a) one sample later: m^b_k = m^a_{k−1}, bit for bit (T10).

### 3.2 Which one the paper's update is

**Convention (a).**
- Eq. (4), p. 2, is m_t = Ā m_{t−1} + B̄ u_t at unit steps, with (Ā, B̄) from ZOH (p. 2 and p. 3). The input carrying time index t enters the state carrying index t. Under ZOH that update is exact only if u_t held over the step that ends at t.
- Eq. (7), p. 3, u_t = e_xᵀ x_t + e_hᵀ h_{t−1} + e_mᵀ m_{t−1}, confirms that u_t is formed from the current observation x_t.
- Eq. (6), p. 3, h_t = f(W_x x_t + W_h h_{t−1} + W_m m_t), reads m_t together with x_t.

The paper states nothing about irregular sampling.

### 3.3 DC group delay of the reconstructed window at a constant gap

Let the gap be constant, x = Δ/θ, and y_k = C(r) m_k (the window reconstructed at θ' = rθ). For a real filter H(z), the group delay at zero frequency, in samples, is τ_g = −d arg H(e^{iω})/dω at ω = 0, which equals −H'(1)/H(1).

**Convention (b).**
- H_b(z) = C (zI − Ā)^{−1} B̄.
- Its DC gain is H_b(1) = C (I − Ā)^{−1} B̄ = C e0 = 1, because (I − Ā)^{−1} B̄ = e0. Two ways to see this:
  - B̄ = (I − Ā) e0 (section 2.1);
  - the fixed point of m = Ā m + B̄ is the continuous equilibrium e0 of F1, since ZOH is exact for constant inputs.
- H_b'(z) = −C (zI − Ā)^{−2} B̄, so **τ_b = C (I − Ā)^{−2} B̄ = C(r) (I − Ā(Δ))^{−1} e0**, exactly.

**Convention (a).**
- H_a(z) = z C (zI − Ā)^{−1} B̄ = z H_b(z).
- So **τ_a = τ_b − 1 = C (I − Ā)^{−1} Ā e0**, exactly.

**Expansion for small x** (valid while x·ρ(A) < 2π).
- With N = xA, the Bernoulli series of 1/(1 − e^z) gives (I − e^N)^{−1} = −N^{−1} + I/2 − N/12 + N³/720 − …, so

  τ_b = (1/x)(−C A^{−1} e0) + 1/2 + (x/12) C B + (x³/720) C A³ e0 + O(x⁵).

- By F2, −C A^{−1} e0 = (P_0(r) + P_1(r))/2 = r for d ≥ 2 (P_1(r) = 2r − 1), and 1 for d = 1. Hence, in gaps:
  - **τ_a = θ'/Δ − 1/2 + (x/12) K_d(r) + O(x³)**;
  - **τ_b = θ'/Δ + 1/2 + (x/12) K_d(r) + O(x³)**.
- Here K_d(r) = C(r)B = Σ_i (2i+1)(−1)^i P_i(r), which is the Christoffel–Darboux kernel K_d(r, 0). K_d(0) = d², K_d(1) = (−1)^{d−1} d, and |K_d| ≤ d².
- For d = 1, θ/Δ replaces θ'/Δ: the decoder is the constant P_0 = 1, a leaky integrator (p. 3). The exact values are τ_b = 1/(1 − e^{−x}) and τ_a = 1/(e^x − 1).

**Reading.**
- Under (a) the reconstructed window sits half a gap early: the hold assigns u_k to the whole preceding interval, whose center is t_k − Δ/2.
- Under (b) it sits half a gap late.
- The continuous-time memory itself has a DC group delay of exactly θ' for d ≥ 2 (from F2).
- The O(x) correction grows like d²x near θ' = 0, and is not negligible for high orders at coarse gaps. For example, at d = 24, x = 0.05, r = 0, τ_a is −0.21 rather than −0.5 (T09).

**Numerical checks.**
- T09 compares the exact formula with three independent measurements: the ramp lag of the trajectory, the centroid of the trajectory's impulse response, and the phase slope of the float64 pair's transfer function.
- T07 shows the half-gap timing in the time domain, and T08 in a band-limited reconstruction.

## 4. The memory trajectory (item 4)

`memory_trajectory(d, θ, gaps, inputs, convention="a", m0=None, u_before=0.0)` returns every state m_1 … m_K as a (K, d) float64 array, for one input feature.

- **Inputs**: `gaps[k−1] = t_k − t_{k−1}`, which must be finite and > 0, and `inputs[k−1] = u_k`.
- **Convention**: `convention` is "a" (alias "end") or "b" (alias "start"). `u_before` is u₀ for (b).
- **Caching**: each distinct gap value costs one pair request per call, keyed by its float64 value. A dict holds the pairs within a call, and LRU caches keep them across calls (the 100-digit pair, then the float64 pair).
- **Update**: in float64, m ← Ā m + B̄ · drive.
- **Hooks**: `pair_fn(d, θ, gap)` can replace the pair source, for example to drive another implementation's pairs through the same convention bookkeeping. `return_info=True` also returns the number of distinct gaps.
- **Group delay**: `dc_group_delay(d, θ, Δ, θ', convention)` returns the exact formula of section 3.3, and `dc_group_delay_series(...)` returns its expansion terms.
- **Cost**: a distinct gap costs about 30 s at d = 64 (pure-Python mpmath), and well under a second for d ≤ 16.

## 5. Self-tests and results

Run: `selftest --jobs 4` (4 worker processes, BLAS threads 1), started 2026-12-07T23:46:42+00:00, finished 2026-12-08T00:02:08+00:00, wall 926 s; Python 3.14.7, numpy 2.5.3, mpmath 1.3.0 (backend python). Module sha256 `f8c5c4a36a8833848e101e87579d50074436d93d1e0195c8e7052ab957120314`. **10 of 10 tests passed**. Every tolerance below was written in `tmp/reeval/l4/k5/TEST_PLAN.txt` before the first test ran (one method change, section 6).

| Test | What it checks | Tolerance (stated before running) | Result |
|---|---|---|---|
| T01 | eq. (2) matrices: literal, structure, determinant, stability (eq. (1), (2), p. 2) | exact integer equality: the d=4 literal of eq. (2); for d=1..64 A e0 = -B, A(e0+e1) = -2 e0 (d>=2), trace A = -d^2, det A = (-1)^d 2^(d-1) prod(2i+1) (Bareiss); float64 spectral abscissa <= -0.5 for d=1..64; mpmath.eig abscissa < 0 for d in {1..16,24,32,48,64} and \|float64 - mpmath\| <= 1e-6 max(1,\|mpmath\|) | PASS: 9/9 criteria |
| T02 | eq. (3) decoder: values, endpoints, orthogonality, polynomial-window and Pade moments (eq. (3), p. 2; Pade claim p. 2 and p. 6) | eq. (3) exact vs numpy legval(2r-1): <= 1e-12 (i<64, 101 r); P_i(0) = (-1)^i and P_i(1) = 1 exactly; int_0^1 P_i P_j = delta_ij/(2i+1) exactly (i,j<20); -C(r) A^-(n+1) B = (-r)^n/n! exactly for n <= d-1 (all r) and for n <= 2d-1 but not 2d at r = 1 (d=1..10, r in {0,1/4,1/3,1/2,2/3,1}) | PASS: 6/6 criteria |
| T03 | ZOH pair against independent integrators (Taylor stepping, eigendecomposition) and the Euler limit (eq. (1) p. 2; eq. (5) p. 2; ZOH p. 2-3) | (a) fixed-step Taylor integration (no expm, 60 digits) vs the reference pair: max abs diff <= 1e-40, d in {1,2,3,5,8,12,16}, tau in {1e-3,0.1,1,10}; (b) eigendecomposition at 120 digits vs the pair: every entry agrees to >= 20 significant digits, d in {24,32,64}, tau in {1e-3,1,10}; (c) Euler limit, eq. (5): \|\|Abar - I - tau A - tau^2 A^2/2\|\|_inf <= e^(tau a)(tau a)^3/6 and \|\|Bbar - tau B - tau^2 AB/2\|\|_inf <= e^(tau a)(tau a)^2 tau b/6 (rigorous), d in {1,4,16}, tau in {1e-4,1e-5} | PASS: 7/7 criteria |
| T04 | d = 1..64 sweep: float64 rounding of the pair against the 60- and 100-digit values (ZOH p. 2-3) | d = 1..64, tau in {1e-3, 2^-9, 0.1, 2^-3, 1, 10}: every float64 entry within 0.5 ulp of the fine (>= 100-digit) value and within 0.501 ulp of the 60-digit value; 60/100-digit agreement >= 20 digits; last row of the augmented exponential exactly [0 .. 0 1]; plain float64 expm error reported only | PASS: 6/6 criteria |
| T05 | high-precision identities: Bbar = (I - Abar) e0, A Bbar = (Abar - I) B, Liouville, semigroup (eq. (1), (2) p. 2) | same pairs: Bbar = e0 - Abar[:,0] per entry within 1e-30 relative; A Bbar = (Abar - I) B row-wise within 1e-30 of sum\|A_ij Bbar_j\| + sum\|Abar_ij B_j\| + \|B_i\|; det Abar = exp(-d^2 tau) within 1e-25 relative where d^2 tau <= 20; Abar(2^-9)^64 = Abar(2^-3), Abar(2^-3)^8 = Abar(1), Abar(1)^10 = Abar(10), Bbar composed alike, max abs diff <= 1e-20 max\|result\| | PASS: 5/5 criteria |
| T06 | variable gaps: staircase response vs the exact continuous solution, both conventions (eq. (1) p. 2; conventions (item 3)) | variable gaps (6 values, 64 samples, theta = 1.7), staircase input, both conventions, d in {1,4,12}: max_k \|\|m_k - m(t_k)\|\|_inf <= 1e-10 max(1, max\|\|m(t_k)\|\|_inf), m(t) by superposed continuous step responses (I - e^(A t/theta)) e0 at exact cumulative times (eigendecomposition) | PASS: 9/9 criteria |
| T07 | impulse response: the half-gap lead (a) and lag (b) by convergence order (conventions (item 3)) | d = 6, delta = 1/n, n in {100,200,400,800}, unit-area pulse at the first sample; observed order (n = 400 -> 800) of the error against g(t - t1 + delta/2) (a) or g(t - t1 - delta/2) (b) in [1.8, 2.2], and against g(t - t1) in [0.9, 1.1] | PASS: 5/5 criteria |
| T08 | band-limited delay reconstruction at constant gaps (eq. (3) p. 2; conventions (item 3)) | (A1) decoded output vs the z-domain steady state of its convention: <= 1e-9; (A2) error vs u(t - theta' + delta/2) (a) or u(t - theta' - delta/2) (b) <= P + 0.25 S + 1e-9 (P continuous-time error, S = sum a_j w_j delta/2); (A3) error vs u(t - theta') >= 2 x (A2) error | PASS: 62/62 criteria |
| T09 | DC group delay of the reconstructed window at a constant gap (eq. (3), (4) p. 2; conventions (item 3)) | exact tau_b = C (I - Abar)^-1 e0, tau_a = tau_b - 1 vs ramp lag, impulse centroid and phase slope (of the float64 pair's transfer function, 50 digits, omega = 1e-20; the plan's float64 omega = 1e-4/max(1,tau) was replaced after a development run, tolerance unchanged): each within 1e-6 max(1,\|tau\|); DC gain within 1e-25 of 1; d = 1 closed form 1/(1 - e^-x) within 1e-25 relative; \|tau - leading\| <= d^2 x/6 where d^2 x <= 0.1 | PASS: 504/504 criteria |
| T10 | trajectory mechanics: one pair per distinct gap, convention bookkeeping, eq. (4), validation (eq. (4) p. 2) | 300 samples over 5 distinct gaps -> exactly 5 pair requests; constant gap, u_before = 0: b state k == a state k-1 bitwise and b state 1 == 0; a == eq. (4) recursion bitwise; ValueError for zero/negative/NaN gap, length mismatch, unknown convention, d = 0, theta <= 0 | PASS: 12/12 criteria |

### T01 matrices
The d = 4 matrices built from eq. (2) equal the hand-written literal; for every d = 1..64 the identities A e0 = -B, A(e0 + e1) = -2 e0, trace A = -d^2 and det A = (-1)^d 2^(d-1) prod(2i+1) hold exactly. Spectral abscissa of A (largest real part of an eigenvalue): -1.000000 (d = 1), -6.485628 (d = 16), -11.448222 (d = 64) by mpmath.eig; the float64 values agree. A is Hurwitz for every d tested, so I - Abar is invertible at every step (needed in item 3).

### T02 decoder
Eq. (3) evaluated exactly agrees with numpy's Legendre series at x = 2r - 1 to 2.31e-14 (i < 64); the endpoint values and the orthogonality int_0^1 P_i P_j dr = delta_ij/(2i+1) hold exactly. Moments: -C(r) A^-(n+1) B = (-r)^n/n! holds exactly for every n <= d - 1 at every r tested (d = 1..10), so the memory's steady state reproduces any delayed polynomial of degree <= d - 1 exactly at every theta'; at r = 1 it holds for n <= 2d - 1 and fails at n = 2d, i.e. the full-window transfer function is the [d-1/d] Pade approximant of e^(-theta s), as p. 2 and p. 6 state. Isolated extra matches (r != 1, n = d): d=2 r=1/3 n_max=2.

### T03 independent integrators
(a) Fixed-step Taylor integration (no expm; up to 1280 steps) agrees with the reference pair to max abs 6.46e-60 (bound 1e-40); the fewest agreeing significant digits on any entry is 31.8. (b) The eigendecomposition route at 120 digits agrees on every entry to at least 37.5 significant digits (bound 20). Its condition estimate ||V|| ||V^-1|| d is 3.1e+12 (d = 24), 1.1e+17 (d = 32), 2.0e+35 (d = 64): the eigenvectors of A are nearly dependent, so an eigendecomposition in float64 cannot discretize this memory at moderate d. (c) The ZOH pair minus its second-order Taylor polynomial stays inside the rigorous remainder bound (largest remainder/bound ratio 0.999988 for Abar and 0.999988 for Bbar, both at d = 1, where the bound is nearly tight), and ||Abar - (I + tau A)||_inf / tau^2 matches ||A^2||_inf / 2 (d = 16, tau = 1e-5: 42393 vs 42408): the Euler pair of eq. (5) is the first-order truncation of the exact ZOH pair.

### T04 float64 rounding, d = 1..64
384 (d, tau) cases. Largest distance of a float64 entry from its fine (>= 100-digit) value: 0.5000 ulp; from the 60-digit value: 0.5000 ulp, so the returned float64 pair is the correctly rounded value of the 60-digit pair as well. The 60- and 100-digit runs agree to at least 23.2 significant digits on every entry (worst case d = 64, tau = 10.0, where the smallest entry is 1.0e-52); 0 case(s) needed a precision step-up. The last row of every augmented exponential is exactly [0 .. 0 1].

Informational (no bound): a plain float64 scaling-and-squaring Taylor expm of the same augmented matrix, against the fine values.

| d | tau | error / max entry | worst entrywise relative error | smallest entry |
|---|---|---|---|---|
| 1 | 0.001 | 1.1e-16 | 4.3e-16 | 1.0e-03 |
| 1 | 1.0 | 5.3e-16 | 5.3e-16 | 3.7e-01 |
| 1 | 10.0 | 1.1e-16 | 1.5e-15 | 4.5e-05 |
| 4 | 0.001 | 2.2e-16 | 2.2e-16 | 9.9e-04 |
| 4 | 1.0 | 1.8e-15 | 2.3e-14 | 9.7e-03 |
| 4 | 10.0 | 2.4e-15 | 8.2e-02 | 9.9e-17 |
| 16 | 0.001 | 2.2e-16 | 4.8e-16 | 8.8e-04 |
| 16 | 1.0 | 3.5e-14 | 2.2e-12 | 8.0e-05 |
| 16 | 10.0 | 1.0e-14 | 2.6e+13 | 2.7e-31 |
| 32 | 0.001 | 1.4e-15 | 1.5e-15 | 5.7e-04 |
| 32 | 1.0 | 1.2e-13 | 1.4e-09 | 1.9e-06 |
| 32 | 10.0 | 1.6e-13 | 2.1e+24 | 4.7e-40 |
| 64 | 0.001 | 6.4e-15 | 4.1e-12 | 4.7e-06 |
| 64 | 1.0 | 7.3e-13 | 5.2e-09 | 1.3e-07 |
| 64 | 10.0 | 1.1e-13 | 1.8e+36 | 1.0e-52 |

Relative to the matrix scale a float64 computation is good to ~1e-13, but at large tau (and large d) the small entries of Abar are tiny (down to ~1e-52 at d = 64, tau = 10) and a float64 computation gets them wrong by orders of magnitude relative to themselves. Comparisons against this reference should use a tolerance scaled to the largest entry, not an entrywise relative one.

### T05 identities at high precision
Over d = 1..64 and the six steps: Bbar = e0 - Abar[:,0] to 2.26e-66 relative (bound 1e-30); A Bbar = (Abar - I) B to 3.55e-102 of the row scale (bound 1e-30); det Abar = exp(-d^2 tau) to 1.74e-99 (bound 1e-25, 159 cases with d^2 tau <= 20); the semigroup products Abar(2^-9)^64, Abar(2^-3)^8, Abar(1)^10 and the composed Bbar match the directly computed pairs to 6.59e-94 of the largest entry (bound 1e-20).

### T06 variable gaps against the exact continuous solution
Staircase input over 64 irregular gaps (six distinct values from 0.003 theta to 0.9 theta), both conventions: largest state error d = 1: 5.6e-17 (a), 1.7e-16 (b), d = 4: 5.6e-16 (a), 2.2e-16 (b), d = 12: 2.2e-16 (a), 2.2e-16 (b) (bound 1e-10 x the state scale). The reference here never uses a per-gap pair: it superposes continuous step responses at the exact cumulative times.

### T07 impulse response: the half-gap timing
| convention | n = 1/delta | error vs g(t - t1 -+ delta/2) | error vs g(t - t1) |
|---|---|---|---|
| a | 100 | 4.39e-04 | 5.87e-02 |
| a | 200 | 1.10e-04 | 2.93e-02 |
| a | 400 | 2.74e-05 | 1.47e-02 |
| a | 800 | 6.86e-06 | 7.34e-03 |
| b | 100 | 4.39e-04 | 5.87e-02 |
| b | 200 | 1.10e-04 | 2.94e-02 |
| b | 400 | 2.74e-05 | 1.47e-02 |
| b | 800 | 6.86e-06 | 7.34e-03 |

Observed orders (n = 400 to 800): shifted 2.000 (a), 2.000 (b); unshifted 1.000 (a), 1.000 (b). A unit-area pulse fed as one sample converges to the continuous impulse response at second order only after the convention's half-gap shift (a: delta/2 early, b: delta/2 late); against the unshifted response the error is first order.

### T08 band-limited delay reconstruction at constant gaps
| config | convention | theta'/theta | vs z-domain steady state | error with half-gap shift | error without shift | continuous-time error P |
|---|---|---|---|---|---|---|
| A (d = 12, theta/delta = 400) | a | 0.0 | 1.6e-15 | 8.28e-05 | 1.30e-03 | 1.2e-12 |
| A (d = 12, theta/delta = 400) | a | 0.25 | 5.9e-15 | 2.52e-06 | 1.38e-03 | 1.9e-13 |
| A (d = 12, theta/delta = 400) | a | 0.5 | 8.8e-15 | 1.86e-06 | 1.38e-03 | 1.4e-13 |
| A (d = 12, theta/delta = 400) | a | 0.75 | 1.1e-14 | 1.73e-06 | 1.38e-03 | 1.1e-13 |
| A (d = 12, theta/delta = 400) | a | 1.0 | 1.3e-14 | 7.25e-06 | 1.38e-03 | 3.8e-24 |
| A (d = 12, theta/delta = 400) | b | 0.0 | 1.8e-15 | 8.28e-05 | 1.46e-03 | 1.2e-12 |
| A (d = 12, theta/delta = 400) | b | 0.25 | 5.8e-15 | 2.52e-06 | 1.38e-03 | 1.9e-13 |
| A (d = 12, theta/delta = 400) | b | 0.5 | 8.7e-15 | 1.86e-06 | 1.38e-03 | 1.4e-13 |
| A (d = 12, theta/delta = 400) | b | 0.75 | 1.1e-14 | 1.73e-06 | 1.38e-03 | 1.1e-13 |
| A (d = 12, theta/delta = 400) | b | 1.0 | 1.3e-14 | 7.25e-06 | 1.38e-03 | 3.8e-24 |
| B (d = 24, theta/delta = 2000) | a | 0.0 | 1.2e-15 | 1.06e-05 | 2.10e-04 | 1.2e-26 |
| B (d = 24, theta/delta = 2000) | a | 0.25 | 1.4e-14 | 1.26e-07 | 2.70e-04 | 1.3e-27 |
| B (d = 24, theta/delta = 2000) | a | 0.5 | 2.2e-14 | 9.99e-08 | 3.95e-04 | 9.8e-28 |
| B (d = 24, theta/delta = 2000) | a | 0.75 | 2.6e-14 | 9.02e-08 | 4.10e-04 | 2.2e-17 |
| B (d = 24, theta/delta = 2000) | a | 1.0 | 2.2e-14 | 4.45e-07 | 4.09e-04 | 3.7e-52 |
| B (d = 24, theta/delta = 2000) | b | 0.0 | 1.2e-15 | 1.06e-05 | 2.31e-04 | 1.2e-26 |
| B (d = 24, theta/delta = 2000) | b | 0.25 | 1.4e-14 | 1.26e-07 | 2.71e-04 | 1.3e-27 |
| B (d = 24, theta/delta = 2000) | b | 0.5 | 2.2e-14 | 9.99e-08 | 3.95e-04 | 9.8e-28 |
| B (d = 24, theta/delta = 2000) | b | 0.75 | 2.6e-14 | 9.02e-08 | 4.10e-04 | 2.2e-17 |
| B (d = 24, theta/delta = 2000) | b | 1.0 | 2.2e-14 | 4.45e-07 | 4.10e-04 | 3.7e-52 |

The decoded window follows u(t - theta' + delta/2) under (a) and u(t - theta' - delta/2) under (b). Without the shift the error is 16x to 4539x larger and close to the nominal half-gap error sum a_j w_j delta/2 (config A: 1.43e-03, config B: 4.45e-04). The residual after the shift is largest at theta' = 0, where the hold's aliasing is largest, and stays 4.3x or more below its (A2) bound. The continuous-time error P is negligible at these orders and frequencies.

### T09 DC group delay at a constant gap (units of the gap)
108 cases (d in {1,2,3,6,12,24}, delta/theta in {0.002, 0.01, 0.05}, theta'/theta in {0, 0.3, 1}, both conventions). Largest deviation of a numerical measurement from the exact formula, relative to max(1, |tau|): ramp lag 3.8e-12, impulse centroid 2.4e-12, phase slope 1.3e-12 (bound 1e-6). DC gain within 1.5e-99 of 1; d = 1 closed form within 4.0e-80.

| d | delta/theta | theta'/theta | tau_a exact | tau_b exact | leading theta'/delta -+ 1/2 | + x K_d(r)/12 | ramp lag (a) |
|---|---|---|---|---|---|---|---|
| 1 | 0.002 | 1.0 | 499.500166667 | 500.500166667 | 499.5000 / 500.5000 | +0.000167 | 499.500166667 |
| 1 | 0.01 | 1.0 | 99.500833332 | 100.500833332 | 99.5000 / 100.5000 | +0.000833 | 99.500833332 |
| 1 | 0.05 | 1.0 | 19.504166493 | 20.504166493 | 19.5000 / 20.5000 | +0.004167 | 19.504166493 |
| 2 | 0.002 | 0.0 | -0.499333334 | 0.500666666 | -0.5000 / 0.5000 | +0.000667 | -0.499333334 |
| 2 | 0.002 | 0.3 | 149.500366667 | 150.500366667 | 149.5000 / 150.5000 | +0.000367 | 149.500366667 |
| 2 | 0.002 | 1.0 | 499.499666667 | 500.499666667 | 499.5000 / 500.5000 | -0.000333 | 499.499666667 |
| 2 | 0.01 | 0.0 | -0.496666689 | 0.503333311 | -0.5000 / 0.5000 | +0.003333 | -0.496666689 |
| 2 | 0.01 | 0.3 | 29.501833336 | 30.501833336 | 29.5000 / 30.5000 | +0.001833 | 29.501833336 |
| 2 | 0.01 | 1.0 | 99.498333394 | 100.498333394 | 99.5000 / 100.5000 | -0.001667 | 99.498333394 |
| 2 | 0.05 | 0.0 | -0.483336112 | 0.516663888 | -0.5000 / 0.5000 | +0.016667 | -0.483336112 |
| 2 | 0.05 | 0.3 | 5.509167013 | 6.509167013 | 5.5000 / 6.5000 | +0.009167 | 5.509167013 |
| 2 | 0.05 | 1.0 | 19.491674304 | 20.491674304 | 19.5000 / 20.5000 | -0.008333 | 19.491674304 |
| 6 | 0.002 | 0.0 | -0.494000089 | 0.505999911 | -0.5000 / 0.5000 | +0.006000 | -0.494000089 |
| 6 | 0.002 | 0.3 | 149.499963324 | 150.499963324 | 149.5000 / 150.5000 | -0.000037 | 149.499963324 |
| 6 | 0.002 | 1.0 | 499.499000166 | 500.499000166 | 499.5000 / 500.5000 | -0.001000 | 499.499000166 |
| 6 | 0.01 | 0.0 | -0.470011132 | 0.529988868 | -0.5000 / 0.5000 | +0.030000 | -0.470011132 |
| 6 | 0.01 | 0.3 | 29.499814759 | 30.499814759 | 29.5000 / 30.5000 | -0.000183 | 29.499814759 |
| 6 | 0.01 | 1.0 | 99.495020698 | 100.495020698 | 99.5000 / 100.5000 | -0.005000 | 99.495020698 |
| 6 | 0.05 | 0.0 | -0.351388213 | 0.648611787 | -0.5000 / 0.5000 | +0.150000 | -0.351388213 |
| 6 | 0.05 | 0.3 | 5.498841852 | 6.498841852 | 5.5000 / 6.5000 | -0.000916 | 5.498841852 |
| 6 | 0.05 | 1.0 | 19.477532603 | 20.477532603 | 19.5000 / 20.5000 | -0.025000 | 19.477532603 |
| 24 | 0.002 | 0.0 | -0.404353964 | 0.595646036 | -0.5000 / 0.5000 | +0.096000 | -0.404353964 |
| 24 | 0.002 | 0.3 | 149.501156690 | 150.501156690 | 149.5000 / 150.5000 | +0.001168 | 149.501156690 |
| 24 | 0.002 | 1.0 | 499.496174654 | 500.496174654 | 499.5000 / 500.5000 | -0.004000 | 499.496174654 |
| 24 | 0.01 | 0.0 | -0.062628861 | 0.937371139 | -0.5000 / 0.5000 | +0.480000 | -0.062628861 |
| 24 | 0.01 | 0.3 | 29.504447863 | 30.504447863 | 29.5000 / 30.5000 | +0.005842 | 29.504447863 |
| 24 | 0.01 | 1.0 | 99.496894247 | 100.496894247 | 99.5000 / 100.5000 | -0.020000 | 99.496894247 |
| 24 | 0.05 | 0.0 | -0.209533371 | 0.790466629 | -0.5000 / 0.5000 | +2.400000 | -0.209533371 |
| 24 | 0.05 | 0.3 | 5.496031847 | 6.496031847 | 5.5000 / 6.5000 | +0.029211 | 5.496031847 |
| 24 | 0.05 | 1.0 | 19.567549312 | 20.567549312 | 19.5000 / 20.5000 | -0.100000 | 19.567549312 |

The measured ramp lags of the two conventions differ by one gap in every case (largest departure from 1: 6.8e-13). Where d^2 x <= 0.1 (48 cases) the leading term plus x K_d(r)/12 matches the exact value to 5.7e-07 gap. Outside that regime the expansion is not usable: at d = 24, x = 0.05, r = 0 the second-order term is +2.40, while the actual deviation from the leading term is +0.290 (the exact formula holds everywhere).

### T10 trajectory mechanics
300 samples over 5 distinct gap values made exactly 5 pair requests; at a constant gap convention b's state k equals convention a's state k - 1 bit for bit (True), b's first state is zero (True), and convention a equals the plain eq. (4) recursion bit for bit (True); every invalid input raised ValueError (7/7).

## 6. Deviations from the plan, development runs, limits

**One method change after a development run (T09).**
- The plan measured the phase slope as a float64 difference quotient at ω = 10^−4/max(1, |τ|).
- In a development run that estimate was 0.14 gap off at θ' = 0. Its truncation error grows like ω²(θ/Δ)³, and the window spans θ/Δ = 500 gaps.
- The recorded run instead evaluates the float64 pair's transfer function in 50-digit arithmetic at ω = 10^−20.
- The tolerance, 10^−6 max(1, |τ|), did not change.
- The change is recorded in `selftest.json` (`plan.changes_after_development_runs`) and in `tmp/reeval/l4/k5/LOG.md`.

**Worker pool.** A spawn pool cannot re-import a module that was loaded by path, so the pool uses the fork start method (mechanics only; no test changed).

**Development runs before the recorded run.** All are in `tmp/reeval/l4/k5/`. No tolerance changed after any of them.
- An environment and timing probe (`s03`).
- An API probe (`s04`).
- A precision probe of `mpmath.expm` at 60, 100 and 200 digits for d = 16, 32 and 64 (`s05`). It motivated the two-run acceptance check.
- A smoke run of the module's functions and cheap tasks (`s06`).
- A partial run of the tasks for d ∈ {1, 2, 3, 5, 24} plus all light tasks (`s07`). Every criterion passed except the partial-coverage counts.
- A probe of the d = 64 eigendecomposition check (`s09`).

**Limits.**
- The reference path costs about 30 s per distinct gap at d = 64 (pure-Python mpmath; gmpy2 is not installed), so very long irregular trajectories at high order are slow.
- The small-gap expansion of the group delay is asserted only where d²x ≤ 0.1; elsewhere it is reported.
- The float64-expm comparison in T04 is informational by design.

## 7. Independence record

**Files I opened** (by the Read tool, `cat`, `grep`, `pdftotext`, `pdfinfo` or `sha256sum`), and nothing else:
1. `tmp/reeval/briefs/L4_K5.md`, the brief: read in full; `ls -la` on that file.
2. `papers/NeurIPS-2019-legendre-memory-units-continuous-time-representation-in-recurrent-neural-networks-Paper.pdf`: through `pdftotext -layout` (the whole document, then pages 1-7 one at a time), `pdfinfo` and `sha256sum`. I did not open the `_annotated` copy and did not list `papers/`.
3. My extraction `tmp/reeval/l4/k5/paper_layout.txt` (read in full), and `paper_p1.txt` to `paper_p7.txt` (searched with grep).
4. `util/ad-hoc/README.md`, lines 1-619 of 810. The Read tool truncated the file; the header convention is at lines 17-49, and I did not read the rest.
5. Help output:
   - `--help` of `util/tmp_path_literal_check.py`, `util/home_path_literal_check.py` and `/opt/miniforge3/bin/pre-commit run`.
   - `util/ad-hoc/2026-10-05_codeql_python_prescreen.py --help` printed a traceback instead: the tool has no help option and treated the flag as a file name.
   - I then ran all four tools on my module. They read their own configuration and baselines, which I did not open.
   - I also ran flake8 7.3.0 (with bugbear) on the module.
6. Library documentation via `__doc__`: `mpmath.expm`, `workprec`, `workdps`, `matrix`, `mpf`, `nstr`, `eig`, `lu_solve`, `inverse`; `numpy.polynomial.legendre.legval`. I read no library source.
7. My own files:
   - the module;
   - in `tmp/reeval/l4/k5/`: `LOG.md`, `TEST_PLAN.txt`, the `s01`-`s14` scripts and their outputs, `log.bash`, `run_bg.bash`, `statement_static.md.txt`, `statement_tail.md.txt`, `golden_appendix.md.txt` and `AGENT_REPORT.txt` (`ls -la` was run on this directory only);
   - the outputs in this directory, which `s13_check_reports.py` lists in order to write `SHA256SUMS`.

**Web requests: none.** No web search, no fetch, and no MCP or connector call. I installed no package and imported nothing named juniper*. I ran no git command myself; pre-commit calls git internally, read-only.

**Seen without opening.** The harness placed three things in my context at the start of the session. I did not open, search for or follow any of them. None contains an equation, a matrix or code of another implementation; one memory-index fragment states a result about one, discussed below the list. Quoted exactly where relevant:
- **The instruction files** (CLAUDE.md / AGENTS.md of the ecosystem and the repository). Their repository tables describe juniper-recurrence as "LMU recurrence service + model + client"; they also name some of its package's data-split and cross-validation functions and its release versions, and say nothing about the memory or its discretization.
- **The user's memory index** (MEMORY.md), with these lines:
  - "`[LMU REEVALUATION arc 12-03](project_lmu_skill_reevaluation_arc_2026-12-03.md) — ml#2758; S4 12-07: prereg v1.1 LANDED ml#2919, handoff ml#2920: L1 part 3 NEXT; the arc's scratch is snug-conjuring-meteor's tmp/: EnterWorktree(path) into it, KEEP it at exit; ZOH wrong from d17 (#248), split-unadjusted shares (#562), paper MG = RECALL`"
  - "`[LMU follow-ups R1-R5 arc](project_lmu_followups_r1_r5_arc_2026-12-02.md) — R1/R2/R4/R3a/#252/R3b LANDED (R3b = rec#266 + ml#2917, 12-07); model 0.8.0 + data 0.18.0 ON PyPI 12-07; NEXT: app = ONE 0.9.0 (R19 floors in the proposal; ask the Overtoad re the juniper-ml [recurrence] ceiling PR); security header via the util/ad-hoc filler; client gap rec#267; #248 UNOWNED`"
  - "`[recurrence × equities: service-default linear/ridge-0 EXPLODES out of support](reference_min_norm_lstsq_on_rank_deficient_lmu_design_explodes_oos.md) — a param-less request measures the DEFAULTS; ridge 0 amplifies, drift is the cause; digits reproduce within an env`"
- **The git status snapshot.** Its recent commit subjects include "feat(experiments): the recurrence runner takes train.alignment and stops a run whose service ignored it (R3b) (#2917)" and "docs(recurrence): LMU reevaluation -- pre-registration v1.1 (the Overtoad's rulings of 2026-12-04 and 2026-12-05), plan v0.7 (#2919)".

The fragment "ZOH wrong from d17 (#248)" is a claim about some existing implementation, and I did not pursue it. The two-run precision check came from my own probe (`s05`, d = 64 at τ = 10), and the d = 1..64 sweep of T04 treats every order alike.

## Appendix A: golden values (float64, repr; regenerate with the module)

`zoh_pair(4, 1.0, 0.1)`:

```text
Abar =
  [0.8942245250378473, -0.08365869273162878, -0.07957615109675116, -0.03979035399476497]
  [0.2509760781948863, 0.7228245979397122, -0.2650494565323718, -0.13642211788514613]
  [-0.3978807554837558, 0.4417490942206196, 0.46136596034110255, -0.2908284404361289]
  [0.2785324779633548, -0.318318275065341, 0.4071598166105804, 0.43387612571189044]
Bbar = [0.10577547496215263, -0.2509760781948863, 0.3978807554837558, -0.2785324779633548]
```

`zoh_pair(6, 784.0, 1.0)`:

```text
Abar =
  [0.9987197547179796, -0.001269144142669293, -0.0012753808328768474, -0.0012610099246682708, -0.001264078870488378, -0.0012464549916891864]
  [0.0038074324280078795, 0.9961877031228485, -0.0038310230294311552, -0.003787873472171299, -0.0037970882557914957, -0.0037441714874673388]
  [-0.006376904164384236, 0.006385038382385259, 0.9935986724306356, -0.006329288747369682, -0.00634467323283298, -0.006256328034956913]
  [0.008827069472677895, -0.008838371435066364, 0.008861004246317555, 0.9911049742284023, -0.008916619817612312, -0.00879261980879947]
  [-0.011376709834395402, 0.011391264767374487, -0.011420411819099363, 0.011464225479787257, 0.9884771822181023, -0.011362845015587495]
  [0.013711004908581051, -0.013728628787380242, 0.013763921676905207, -0.013816973985256309, 0.01388792168571805, 0.9860230532484335]
Bbar = [0.0012802452820204128, -0.0038074324280078795, 0.006376904164384236, -0.008827069472677895, 0.011376709834395402, -0.013711004908581051]
```

`decoder(6, 1.0, 0.3)` = [1.0, -0.4, -0.25999999999999995, 0.44, -0.11300000000000004, -0.27064]

`memory_trajectory(4, 1.0, gaps=[0.1, 0.25, 0.05], inputs=[1.0, -0.5, 2.0], convention, u_before=0.0)`:

```text
convention a:
  [0.10577547496215263, -0.2509760781948863, 0.3978807554837558, -0.2785324779633548]
  [-0.03100783389121571, 0.1352709344746637, -0.43352969092458643, 0.18233809944037277]
  [0.08429239843948483, -0.11110450871695263, 0.14622175372713025, -0.4890861316851666]
convention b:
  [0.0, 0.0, 0.0, 0.0]
  [0.2448696918078105, -0.5741702374714026, 0.46759920306798697, -0.01829987160285048]
  [0.21017612077487402, -0.4598880408838288, 0.036584259462328794, 0.4227514299343195]
```

| d | delta/theta | theta'/theta | tau_a (gaps) | tau_b (gaps) |
|---|---|---|---|---|
| 4 | 0.01 | 0.0 | -0.4866676888880418 | 0.5133323111119582 |
| 4 | 0.01 | 0.5 | 49.49874986667433 | 50.49874986667433 |
| 4 | 0.01 | 1.0 | 99.49666925517282 | 100.49666925517282 |
| 64 | 0.0012755102040816326 | 1.0 | 783.4981615244844 | 784.4981615244844 |
