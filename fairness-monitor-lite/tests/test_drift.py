import pytest

from fairness_monitor_lite.drift import two_proportion_z_test


def test_two_proportion_z_test_detects_difference():
    result = two_proportion_z_test(success_a=20, n_a=100, success_b=45, n_b=100)
    assert result.shifted_rate == pytest.approx(0.45)
    assert result.baseline_rate == pytest.approx(0.20)
    assert result.p_value < 0.001


def test_two_proportion_z_test_no_difference():
    result = two_proportion_z_test(success_a=25, n_a=100, success_b=25, n_b=100)
    assert result.z_stat == pytest.approx(0.0)
    assert result.p_value == pytest.approx(1.0)
