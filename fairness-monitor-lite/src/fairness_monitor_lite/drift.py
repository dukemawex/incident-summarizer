from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass
class ZTestResult:
    z_stat: float
    p_value: float
    baseline_rate: float
    shifted_rate: float


def _norm_cdf(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def two_proportion_z_test(success_a: int, n_a: int, success_b: int, n_b: int) -> ZTestResult:
    if n_a <= 0 or n_b <= 0:
        raise ValueError("Sample sizes must be > 0")

    p_a = success_a / n_a
    p_b = success_b / n_b
    p_pool = (success_a + success_b) / (n_a + n_b)
    se = math.sqrt(max(p_pool * (1 - p_pool) * (1 / n_a + 1 / n_b), 0.0))

    if se == 0:
        z = 0.0
        p = 1.0
    else:
        z = (p_b - p_a) / se
        p = 2 * (1 - _norm_cdf(abs(z)))

    return ZTestResult(z_stat=float(z), p_value=float(p), baseline_rate=float(p_a), shifted_rate=float(p_b))


def _count_successes(preds: list[int], mask: list[bool]) -> tuple[int, int]:
    selected = [p for p, m in zip(preds, mask) if m]
    return sum(selected), len(selected)


def detect_fairness_drift(
    preds_base: list[int],
    y_base: list[int],
    group_base: list[int],
    preds_shift: list[int],
    y_shift: list[int],
    group_shift: list[int],
    alpha: float = 0.05,
) -> dict:
    def _selection_test(g: int) -> ZTestResult:
        sb, nb = _count_successes(preds_base, [v == g for v in group_base])
        ss, ns = _count_successes(preds_shift, [v == g for v in group_shift])
        return two_proportion_z_test(sb, nb, ss, ns)

    def _tpr_test(g: int) -> ZTestResult:
        sb, nb = _count_successes(preds_base, [(gb == g and y == 1) for gb, y in zip(group_base, y_base)])
        ss, ns = _count_successes(preds_shift, [(gs == g and y == 1) for gs, y in zip(group_shift, y_shift)])
        return two_proportion_z_test(sb, nb, ss, ns)

    def _fpr_test(g: int) -> ZTestResult:
        sb, nb = _count_successes(preds_base, [(gb == g and y == 0) for gb, y in zip(group_base, y_base)])
        ss, ns = _count_successes(preds_shift, [(gs == g and y == 0) for gs, y in zip(group_shift, y_shift)])
        return two_proportion_z_test(sb, nb, ss, ns)

    tests = {
        "selection_rate_group_0": _selection_test(0),
        "selection_rate_group_1": _selection_test(1),
        "tpr_group_0": _tpr_test(0),
        "tpr_group_1": _tpr_test(1),
        "fpr_group_0": _fpr_test(0),
        "fpr_group_1": _fpr_test(1),
    }

    out: dict = {}
    for key, value in tests.items():
        out[key] = {
            "z_stat": value.z_stat,
            "p_value": value.p_value,
            "baseline_rate": value.baseline_rate,
            "shifted_rate": value.shifted_rate,
            "drift_detected": value.p_value < alpha,
        }

    out["alpha"] = alpha
    num_significant = sum(1 for value in out.values() if isinstance(value, dict) and value.get("drift_detected"))
    out["summary"] = {"num_significant": int(num_significant), "any_drift": bool(num_significant > 0)}
    return out
