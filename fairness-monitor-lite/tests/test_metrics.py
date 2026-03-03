import pytest

from fairness_monitor_lite.metrics import demographic_parity_difference, equalized_odds_difference


def test_demographic_parity_difference_deterministic_case():
    preds = [1, 1, 0, 0, 1, 0]
    group = [0, 0, 0, 1, 1, 1]
    assert demographic_parity_difference(preds, group) == pytest.approx(1 / 3)


def test_equalized_odds_difference_deterministic_case():
    preds = [1, 1, 0, 0, 1, 0, 1, 0]
    y = [1, 1, 1, 0, 1, 0, 0, 0]
    group = [0, 0, 0, 0, 1, 1, 1, 1]
    assert equalized_odds_difference(preds, y, group) == pytest.approx(1 / 3)
