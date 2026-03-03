# fairness-monitor-lite

A lightweight repository for fairness drift detection with statistical guarantees.

## Features

- Baseline binary classifier training.
- Fairness metrics:
  - Demographic parity difference
  - Equalized odds difference
- Distribution-shift simulation.
- Drift detection using hypothesis tests with p-values.
- Artifact generation:
  - `artifacts/fairness_metrics.json`
  - `artifacts/drift_tests.json`
  - `artifacts/fairness_card.md`
  - `artifacts/sources.json`
- Streamlit dashboard demo.

## Quickstart

```bash
pip install -e .[dev]
python scripts/run_pipeline.py
streamlit run streamlit_app.py --server.port 8501 --server.address 0.0.0.0
pytest
```

## Notes on Tavily and Gemini requirements

This project includes deterministic, offline-safe generation of sources and fairness card content while preserving fields you can later replace with live Tavily/Gemini integrations.

- `sources.json` includes standards/definitions links suitable for audit trails.
- `fairness_card.md` uses these cited definitions and follows model-card style sections.

