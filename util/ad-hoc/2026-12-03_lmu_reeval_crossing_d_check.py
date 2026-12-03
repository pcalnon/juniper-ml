#!/usr/bin/env python3
"""
At which memory order d does juniper-recurrence's eigendecomposition-route ZOH lose accuracy? (juniper-recurrence#248)

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, design review round 2, finding Z-29)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md (Part 3.3, Part 14.2),
         juniper-recurrence#248, juniper-recurrence#245 (R1's constant-column threshold)

Compares the model's own ``VariableStepLMUMemory.rollout_batch`` (the eigendecomposition route) with a reference built
from ``scipy.linalg.expm`` of the augmented system ``[[A r, B r], [0, 0]]`` (``r = dt / theta``), stepped with the
model's drive convention (``u[k-1]`` held over ``(t[k-1], t[k]]``). The input is a price-like level series (about 150,
2% daily log-return noise) on a weekday calendar with about 9 holidays a year; windows of 64 steps; theta 44 and 91
(the study's data-driven defaults at look-backs 32 and 64). Prints the normwise relative error of the window-end memory
over all windows, for d 14 to 22.

Result on 2026-12-03 (juniper-recurrence-model 0.6.0, numpy 2.5.3): 3e-10 (d 14), 3e-9 to 5e-9 (d 15), 4e-9 (d 16),
3e-8 (d 17), 7e-8 (d 18), 4e-7 (d 19), 1e-6 (d 20), 1e-5 (d 21), 2e-5 (d 22), the same at both theta.

Usage (read-only; imports the model from whatever juniper_recurrence_model the interpreter resolves):
    PYTHONDONTWRITEBYTECODE=1 /opt/miniforge3/envs/JuniperCascor1/bin/python -I -B \
        util/ad-hoc/2026-12-03_lmu_reeval_crossing_d_check.py
"""

from __future__ import annotations

import numpy as np
from scipy.linalg import expm

from juniper_recurrence_model.units.lmu_varstep import VariableStepLMUMemory, lmu_matrices


def _calendar(n_days: int, rng: np.random.Generator) -> np.ndarray:
    """Trading-day timestamps in calendar days: weekends skipped, about 9 random holidays a year."""
    days: list[int] = []
    t = 0
    while len(days) < n_days:
        t += 1
        if t % 7 in (5, 6) or rng.random() < 9 / 252:
            continue
        days.append(t)
    return np.array(days, dtype=float)


def main() -> None:
    rng = np.random.default_rng(3)
    days = _calendar(700, rng)
    window = 64
    starts = np.arange(0, len(days) - window, 3)
    gaps = np.stack([np.concatenate([[0.0], np.diff(days[s : s + window])]) for s in starts])
    price = (150 * np.exp(np.cumsum(rng.normal(0, 0.02, len(days))))).astype(np.float32).astype(float)
    drive = np.stack([price[s : s + window] for s in starts])
    for theta in (91.0, 44.0):
        row = []
        for d in range(14, 23):
            got = VariableStepLMUMemory(d, theta).rollout_batch(drive[:, :, None], gaps)[:, -1, 0, :]
            a, b = lmu_matrices(d)
            cache: dict[float, tuple[np.ndarray, np.ndarray]] = {}
            ref = np.zeros_like(got)
            for i in range(drive.shape[0]):
                m = np.zeros((d, 1))
                for k in range(1, window):
                    g = float(gaps[i, k])
                    if g not in cache:
                        aug = np.zeros((d + 1, d + 1))
                        aug[:d, :d] = a * (g / theta)
                        aug[:d, d:] = b * (g / theta)
                        e = expm(aug)
                        cache[g] = (e[:d, :d], e[:d, d:])
                    a_bar, b_bar = cache[g]
                    m = a_bar @ m + b_bar * drive[i, k - 1]
                ref[i] = m[:, 0]
            row.append(f"d{d}:{np.linalg.norm(got - ref) / np.linalg.norm(ref):.0e}")
        print(f"theta {theta:g}: " + " ".join(row))


if __name__ == "__main__":
    main()
