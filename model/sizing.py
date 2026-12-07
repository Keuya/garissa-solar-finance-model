"""Debt sizing: turn the lender's question into a number.

The base case runs at a fixed 70% gearing. A lender would not size debt off the
base case. These helpers answer two questions directly:

1. What is the most debt the project can carry and still hold a minimum DSCR
   in the downside case? (max_gearing)
2. What tariff does the project need for a given structure to hold that DSCR?
   (breakeven_tariff)
"""

from .assumptions import Assumptions
from .engine import metrics


def _bisect(f, lo: float, hi: float, target: float, increasing: bool, tol: float = 1e-6) -> float:
    """Find x in [lo, hi] where f(x) == target. f must be monotonic."""
    for _ in range(80):
        mid = (lo + hi) / 2
        above = f(mid) >= target
        if above == increasing:
            hi = mid
        else:
            lo = mid
        if hi - lo < tol:
            break
    return (lo + hi) / 2


def max_gearing(a: Assumptions, target_min_dscr: float = 1.20) -> float:
    """Highest gearing (0 to 0.95) whose minimum DSCR still meets the target.

    Min DSCR falls as gearing rises, so we look for the largest gearing that is
    still at or above the target. Returns 0.0 if even very low gearing fails.
    """
    if metrics(a.scale(gearing=0.01))["Min DSCR"] < target_min_dscr:
        return 0.0
    if metrics(a.scale(gearing=0.95))["Min DSCR"] >= target_min_dscr:
        return 0.95
    # f(g) = min DSCR, decreasing in g. Find g where it equals the target.
    return _bisect(lambda g: metrics(a.scale(gearing=g))["Min DSCR"], 0.01, 0.95,
                   target_min_dscr, increasing=False)


def breakeven_tariff(a: Assumptions, target_min_dscr: float = 1.20) -> float:
    """Lowest USD/kWh tariff at which the structure in `a` holds the target DSCR."""
    return _bisect(lambda t: metrics(a.scale(tariff_usd_kwh=t))["Min DSCR"], 0.03, 0.30,
                   target_min_dscr, increasing=True)
