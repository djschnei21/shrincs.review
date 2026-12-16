#!/usr/bin/env python3
"""Clean-room check of bound-to-gap tracking for GRV-041756 at PIN-R4-sa parameters."""

from __future__ import annotations

import math
from math import comb, exp, factorial, lgamma, log


def stirling2(n: int, m: int) -> int:
    if n == 0 and m == 0:
        return 1
    if n == 0 or m == 0:
        return 0
    return m * stirling2(n - 1, m) + stirling2(n - 1, m - 1)


def delta_at(x: float, k: int, m: int) -> float:
    total = 0.0
    for omega in range(m, k + 1):
        total += factorial(m) * stirling2(omega, m) * (x ** (k - omega)) * comb(k, omega)
    return total


def delta_prime_at(x: float, k: int, m: int) -> float:
    total = 0.0
    for omega in range(m, k + 1):
        expn = k - omega
        if expn <= 0:
            continue
        total += expn * factorial(m) * stirling2(omega, m) * (x ** (expn - 1)) * comb(k, omega)
    return total


def gbar(g: float, t: float) -> float:
    return t * (1.0 - (1.0 - 1.0 / t) ** g)


def track_overstatement(pi: float, *, t: int = 8192, k: int = 10, m: int = 1, r: int = 2**40) -> dict[str, float]:
    mean = r * pi
    sigma = math.sqrt(mean * (1.0 - pi))
    lo = max(0, int(mean - 60.0 * sigma))
    hi = int(mean + 60.0 * sigma) + 1
    inv_tk = 1.0 / (t**k)
    inv_2tk1 = 1.0 / (2.0 * (t ** (k + 1)))
    eg_dgb = eg_gap = eg_bound = 0.0
    for g in range(lo, hi + 1):
        logp = lgamma(r + 1) - lgamma(g + 1) - lgamma(r - g + 1) + g * log(pi) + (r - g) * log(1.0 - pi)
        p = exp(logp)
        if p < 1e-200:
            continue
        gb = gbar(float(g), float(t))
        dg = delta_at(float(g), k, m)
        dgb = delta_at(gb, k, m)
        dpg = delta_prime_at(float(g), k, m)
        eg_dgb += p * dgb
        eg_gap += p * inv_tk * (dg - dgb)
        eg_bound += p * inv_2tk1 * (g * (g - 1) * dpg)
    am = inv_tk * eg_dgb
    gap, bound = eg_gap, eg_bound
    return {
        "gap_over_am": gap / am,
        "bound_over_am": bound / am,
        "bound_over_gap": bound / gap,
        "overstatement_fraction": (bound - gap) / gap,
    }


def main() -> None:
    for label, pi in (("pi_2^-45", 2.0**-45), ("pi_2^-36", 2.0**-36)):
        r = track_overstatement(pi)
        print(label)
        for key, val in r.items():
            print(f"  {key}: {val:.12g}")
        print()


if __name__ == "__main__":
    main()