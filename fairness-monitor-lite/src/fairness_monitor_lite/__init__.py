"""fairness-monitor-lite package."""

from .metrics import demographic_parity_difference, equalized_odds_difference
from .drift import two_proportion_z_test, detect_fairness_drift

__all__ = [
    "demographic_parity_difference",
    "equalized_odds_difference",
    "two_proportion_z_test",
    "detect_fairness_drift",
]
