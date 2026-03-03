from __future__ import annotations

import json
from pathlib import Path

import streamlit as st


st.set_page_config(page_title="Fairness Monitor Lite", layout="wide")
st.title("Fairness Monitor Lite Dashboard")
st.caption("Baseline vs shifted fairness metrics with hypothesis-test drift detection")

artifacts = Path(__file__).resolve().parent / "artifacts"
metrics_path = artifacts / "fairness_metrics.json"
drift_path = artifacts / "drift_tests.json"
card_path = artifacts / "fairness_card.md"

if not metrics_path.exists() or not drift_path.exists():
    st.warning("Artifacts not found. Run `python scripts/run_pipeline.py` first.")
    st.stop()

metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
drift = json.loads(drift_path.read_text(encoding="utf-8"))

col1, col2 = st.columns(2)
with col1:
    st.subheader("Demographic parity difference")
    st.metric("Baseline", f"{metrics['baseline']['demographic_parity_difference']:.4f}")
    st.metric("Shifted", f"{metrics['shifted']['demographic_parity_difference']:.4f}")

with col2:
    st.subheader("Equalized odds difference")
    st.metric("Baseline", f"{metrics['baseline']['equalized_odds_difference']:.4f}")
    st.metric("Shifted", f"{metrics['shifted']['equalized_odds_difference']:.4f}")

st.subheader("Drift test results")
rows = []
for key, value in drift.items():
    if key in {"alpha", "summary"}:
        continue
    rows.append(
        {
            "metric": key,
            "baseline_rate": round(value["baseline_rate"], 4),
            "shifted_rate": round(value["shifted_rate"], 4),
            "z_stat": round(value["z_stat"], 4),
            "p_value": round(value["p_value"], 6),
            "drift_detected": value["drift_detected"],
        }
    )

st.table(rows)
st.write(f"**alpha** = {drift['alpha']} | **significant tests** = {drift['summary']['num_significant']}")

if card_path.exists():
    st.subheader("Fairness card")
    st.markdown(card_path.read_text(encoding="utf-8"))
