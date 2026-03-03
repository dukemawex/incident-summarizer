from __future__ import annotations

import json
from pathlib import Path

from fairness_monitor_lite.data import make_baseline_data, make_shifted_data
from fairness_monitor_lite.drift import detect_fairness_drift
from fairness_monitor_lite.metrics import (
    demographic_parity_difference,
    equalized_odds_difference,
    metric_components,
)
from fairness_monitor_lite.model import predict_labels, train_baseline_classifier
from fairness_monitor_lite.reporting import get_sources, write_fairness_card, write_sources_json


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    artifacts = root / "artifacts"
    artifacts.mkdir(exist_ok=True)

    baseline = make_baseline_data()
    shifted = make_shifted_data()

    model = train_baseline_classifier(baseline)
    pred_base = predict_labels(model, baseline)
    pred_shift = predict_labels(model, shifted)

    fairness_metrics = {
        "baseline": {
            "demographic_parity_difference": demographic_parity_difference(pred_base, baseline["group"]),
            "equalized_odds_difference": equalized_odds_difference(pred_base, baseline["y"], baseline["group"]),
            "components": metric_components(pred_base, baseline["y"], baseline["group"]),
        },
        "shifted": {
            "demographic_parity_difference": demographic_parity_difference(pred_shift, shifted["group"]),
            "equalized_odds_difference": equalized_odds_difference(pred_shift, shifted["y"], shifted["group"]),
            "components": metric_components(pred_shift, shifted["y"], shifted["group"]),
        },
    }

    drift_tests = detect_fairness_drift(
        pred_base,
        baseline["y"],
        baseline["group"],
        pred_shift,
        shifted["y"],
        shifted["group"],
    )

    (artifacts / "fairness_metrics.json").write_text(json.dumps(fairness_metrics, indent=2), encoding="utf-8")
    (artifacts / "drift_tests.json").write_text(json.dumps(drift_tests, indent=2), encoding="utf-8")

    write_sources_json(artifacts / "sources.json")
    sources = get_sources()
    write_fairness_card(artifacts / "fairness_card.md", fairness_metrics, drift_tests, sources)

    print("Generated artifacts in", artifacts)


if __name__ == "__main__":
    main()
