#!/usr/bin/env python
"""Lane L5R2S: (A) the size of a percentile block-bootstrap bound at 0.05 and at 0.05/16; (B) a ridge grid's lower end on
a noise-free smooth chaotic toy series (Lorenz, not T2.1's Mackey-Glass).
Created: 2026-12-30. Status: single-use. No L5 data is read."""
import numpy as np

rng = np.random.default_rng(4242)


def boot_means(x, mb, B):
    n = len(x)
    c = np.concatenate([[0.0], np.cumsum(np.concatenate([x, x]))])
    m = int(n / mb * 1.6 + 25)
    ln = rng.geometric(1 / mb, (B, m)).astype(np.int64)
    end = np.minimum(np.cumsum(ln, 1), n)
    st = np.concatenate([np.zeros((B, 1), np.int64), end[:, :-1]], 1)
    ln = np.minimum(end - st, n)
    s = rng.integers(0, n, (B, m))
    return (c[s + ln] - c[s]).sum(1) / n


for h, R in ((1, 400), (21, 1500), (63, 1500)):
    b = max(2 * h, 15)
    T = 1265
    cnt = np.zeros(2)
    for _ in range(R):
        e = rng.standard_t(5, T + h - 1)
        c = np.concatenate([[0.0], np.cumsum(e)])
        x = c[h:] - c[:-h]
        p = max(np.mean(boot_means(x, mb, 10000) >= 0) for mb in (b, 2 * b))
        cnt += [p <= .05, p <= .05 / 16]
    print(f"A h {h}: rejection at 0.05: {cnt[0] / R:.4f} (x{cnt[0] / R / .05:.1f}); at 0.05/16: {cnt[1] / R:.4f} (x{cnt[1] / R / (.05 / 16):.1f}), R {R}")

# (B)
dt, N = .02, 24000
v = np.array([1., 1., 1.])
f = lambda u: np.array([10 * (u[1] - u[0]), u[0] * (28 - u[2]) - u[1], u[0] * u[1] - 8 / 3 * u[2]])
xs = np.empty(N)
for i in range(N):
    k1 = f(v); k2 = f(v + dt / 2 * k1); k3 = f(v + dt / 2 * k2); k4 = f(v + dt * k3)
    v = v + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    xs[i] = v[0]
xs = (xs - xs.mean()) / xs.std()
W, H = 64, 15
X = np.lib.stride_tricks.sliding_window_view(xs[:-H], W)
Y = xs[W - 1 + H:]
P = np.polynomial.legendre.legvander(np.linspace(-1, 1, W), 39)
Q, _ = np.linalg.qr(P)
M = X @ Q
tr, te = slice(1000, 12000), slice(13000, None)
mu, sd = M[tr].mean(0), M[tr].std(0)
Z = (M - mu) / sd
G = rng.standard_normal((40, 256)) / np.sqrt(40)
F = np.cos(Z @ G + rng.uniform(0, 2 * np.pi, 256))
for name, A in (("linear", Z), ("RFF 256", (F - F[tr].mean(0)) / F[tr].std(0))):
    U, S, Vt = np.linalg.svd(A[tr], full_matrices=False)
    r = U.T @ (Y[tr] - Y[tr].mean())
    out = []
    for lam in (1e-8, 1e-6, 1e-4, 1e-2, 1., 100.):
        w = Vt.T @ (S / (S ** 2 + lam) * r)
        e = Y[te] - Y[tr].mean() - A[te] @ w
        out.append(f"{lam:g}: {np.sqrt(np.mean(e ** 2) / np.mean(Y[te] ** 2)):.4f}")
    print("B", name, "toy NRMSE by ridge", "; ".join(out))
