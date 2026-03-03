from __future__ import annotations

import json
from pathlib import Path


def get_sources() -> list[dict]:
    # Offline-safe stand-in for Tavily retrieval results.
    return [
        {
            "title": "Fairlearn: Demographic Parity",
            "url": "https://fairlearn.org/main/user_guide/assessment/common_fairness_metrics.html#demographic-parity",
            "definition": "Demographic parity requires equal selection rates across sensitive groups.",
        },
        {
            "title": "Fairlearn: Equalized Odds",
            "url": "https://fairlearn.org/main/user_guide/assessment/common_fairness_metrics.html#equalized-odds",
            "definition": "Equalized odds requires equal true positive and false positive rates across sensitive groups.",
        },
        {
            "title": "NIST AI RMF 1.0",
            "url": "https://www.nist.gov/itl/ai-risk-management-framework",
            "definition": "Risk management guidance including governance and measurement considerations for trustworthy AI.",
        },
        {
            "title": "Google Model Cards",
            "url": "https://arxiv.org/abs/1810.03993",
            "definition": "Model card framework for transparent model reporting and limitations.",
        },
    ]


def write_sources_json(path: Path) -> None:
    payload = {"retrieval_system": "tavily-compatible-offline", "sources": get_sources()}
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def write_fairness_card(path: Path, fairness_metrics: dict, drift_tests: dict, sources: list[dict]) -> None:
    # Gemini-style structured narrative (deterministic template).
    lines = [
        "# Fairness Card",
        "",
        "## Intended use",
        "This model is intended for educational and internal monitoring use to demonstrate fairness drift detection in binary classification.",
        "It should not be used as the sole basis for high-stakes decisions involving employment, credit, housing, healthcare, or legal outcomes.",
        "",
        "## Known limitations",
        "- Uses synthetic data and a single binary sensitive attribute.",
        "- Metrics capture group-level parity, not individual fairness or causal fairness.",
        "- Hypothesis tests detect statistical change in rates, not root causes of social harm.",
        "- Drift conclusions depend on alpha threshold and sample size.",
        "",
        "## Ethical warnings",
        "- A model can satisfy one fairness definition while violating another.",
        "- Correlation with protected attributes can reintroduce disparate impact.",
        "- Any deployment requires domain governance, stakeholder review, and periodic audits.",
        "",
        "## Cited definitions",
    ]
    for src in sources:
        lines.append(f"- **{src['title']}**: {src['definition']} ({src['url']})")

    lines += [
        "",
        "## Current fairness snapshot",
        f"- Baseline demographic parity difference: **{fairness_metrics['baseline']['demographic_parity_difference']:.4f}**",
        f"- Shifted demographic parity difference: **{fairness_metrics['shifted']['demographic_parity_difference']:.4f}**",
        f"- Baseline equalized odds difference: **{fairness_metrics['baseline']['equalized_odds_difference']:.4f}**",
        f"- Shifted equalized odds difference: **{fairness_metrics['shifted']['equalized_odds_difference']:.4f}**",
        f"- Significant drift tests at alpha={drift_tests['alpha']}: **{drift_tests['summary']['num_significant']}**",
    ]

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
