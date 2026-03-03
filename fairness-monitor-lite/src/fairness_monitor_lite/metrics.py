from __future__ import annotations


def _rate(preds: list[int], mask: list[bool]) -> float:
    selected = [p for p, m in zip(preds, mask) if m]
    if not selected:
        return 0.0
    return sum(selected) / len(selected)


def _tpr(preds: list[int], y_true: list[int], mask: list[bool]) -> float:
    positives = [m and y == 1 for m, y in zip(mask, y_true)]
    return _rate(preds, positives)


def _fpr(preds: list[int], y_true: list[int], mask: list[bool]) -> float:
    negatives = [m and y == 0 for m, y in zip(mask, y_true)]
    return _rate(preds, negatives)


def demographic_parity_difference(preds: list[int], group: list[int]) -> float:
    g0 = [g == 0 for g in group]
    g1 = [g == 1 for g in group]
    p0 = _rate(preds, g0)
    p1 = _rate(preds, g1)
    return abs(p1 - p0)


def equalized_odds_difference(preds: list[int], y_true: list[int], group: list[int]) -> float:
    g0 = [g == 0 for g in group]
    g1 = [g == 1 for g in group]

    tpr_diff = abs(_tpr(preds, y_true, g1) - _tpr(preds, y_true, g0))
    fpr_diff = abs(_fpr(preds, y_true, g1) - _fpr(preds, y_true, g0))
    return max(tpr_diff, fpr_diff)


def metric_components(preds: list[int], y_true: list[int], group: list[int]) -> dict:
    g0 = [g == 0 for g in group]
    g1 = [g == 1 for g in group]
    return {
        "selection_rate_group_0": _rate(preds, g0),
        "selection_rate_group_1": _rate(preds, g1),
        "tpr_group_0": _tpr(preds, y_true, g0),
        "tpr_group_1": _tpr(preds, y_true, g1),
        "fpr_group_0": _fpr(preds, y_true, g0),
        "fpr_group_1": _fpr(preds, y_true, g1),
    }
