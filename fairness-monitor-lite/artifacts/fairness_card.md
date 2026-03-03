# Fairness Card

## Intended use
This model is intended for educational and internal monitoring use to demonstrate fairness drift detection in binary classification.
It should not be used as the sole basis for high-stakes decisions involving employment, credit, housing, healthcare, or legal outcomes.

## Known limitations
- Uses synthetic data and a single binary sensitive attribute.
- Metrics capture group-level parity, not individual fairness or causal fairness.
- Hypothesis tests detect statistical change in rates, not root causes of social harm.
- Drift conclusions depend on alpha threshold and sample size.

## Ethical warnings
- A model can satisfy one fairness definition while violating another.
- Correlation with protected attributes can reintroduce disparate impact.
- Any deployment requires domain governance, stakeholder review, and periodic audits.

## Cited definitions
- **Fairlearn: Demographic Parity**: Demographic parity requires equal selection rates across sensitive groups. (https://fairlearn.org/main/user_guide/assessment/common_fairness_metrics.html#demographic-parity)
- **Fairlearn: Equalized Odds**: Equalized odds requires equal true positive and false positive rates across sensitive groups. (https://fairlearn.org/main/user_guide/assessment/common_fairness_metrics.html#equalized-odds)
- **NIST AI RMF 1.0**: Risk management guidance including governance and measurement considerations for trustworthy AI. (https://www.nist.gov/itl/ai-risk-management-framework)
- **Google Model Cards**: Model card framework for transparent model reporting and limitations. (https://arxiv.org/abs/1810.03993)

## Current fairness snapshot
- Baseline demographic parity difference: **0.2163**
- Shifted demographic parity difference: **0.2218**
- Baseline equalized odds difference: **0.1728**
- Shifted equalized odds difference: **0.1040**
- Significant drift tests at alpha=0.05: **2**
