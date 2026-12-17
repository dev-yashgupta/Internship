# Week 5 — Predictive Modeling and Algorithm Selection

## Project
**Predicting Repeat Purchases in Online Skincare Retail** — Beauty & Wellness.

## Purpose
This week defines and demonstrates a leakage-aware supervised-learning strategy for estimating whether an existing customer will make another purchase in the 30 calendar days after a scoring snapshot. It compares a prior-probability dummy baseline, Logistic Regression, a Decision Tree and a Random Forest.

> **Data integrity:** The included CSV generator creates invented synthetic customer snapshots for software demonstration. It is not REES46 data, does not describe real customers and must not be used as empirical market evidence. No real-data model performance is claimed in this repository.

## Target definition and grain
- One row represents one existing customer at a defined snapshot date.
- Predictors use history available on or before that snapshot (the proposed feature design uses a 90-day lookback).
- The binary target is at least one *additional distinct completed order* during the following 30 calendar days.
- Use a validated order/transaction identifier to count distinct orders. Product-level purchase lines from the same checkout must not be counted as separate orders.
- If no reliable order identifier exists, a distinct purchase session may be evaluated only after its semantics are validated. Label the target as a session-based proxy, not an order-based repeat-purchase outcome.
- Exclude customers whose complete 30-day outcome window is not observed; they are censored/unlabelled, not negative cases.
- If the data cannot reliably identify customers or order units, do not claim that a true repeat-order target has been constructed.

## Candidate models
1. **DummyClassifier (prior):** no-skill reference baseline.
2. **Logistic Regression:** regularized, interpretable linear classifier; a useful first model for direction and calibrated-probability assessment.
3. **Decision Tree:** captures nonlinear thresholds and interactions; constrain depth and leaf size to reduce overfitting.
4. **Random Forest:** averages many trees to model nonlinearities and feature interactions; assess added complexity against the validation baseline.

Clustering can support exploratory customer segmentation, but it is not a substitute for this supervised binary outcome.

## Validation and metrics
- Use chronological train/validation/test blocks (nominally 70/15/15) with an embargo at least as long as the 30-day outcome horizon.
- Tune model choice and the decision threshold on validation only. Keep the final chronological test untouched until decisions are frozen.
- If customers have multiple snapshots, define a customer-aware backtest or use one prespecified index snapshot per customer for the primary evaluation.
- Primary ranking metric: Average Precision (area under the precision-recall curve), especially when repeat purchasers are a minority.
- Report precision, recall, F1/F2, ROC-AUC, balanced accuracy, Brier score, calibration and the confusion matrix. Select the operating threshold according to campaign capacity and the relative cost of missed repeat buyers versus unnecessary contact.
- RMSE is not the primary metric for this binary classification task. It is suitable for a separate continuous forecast (for example, future revenue) with a separately defined target and evaluation design.

## Leakage, robustness and interpretation
- Exclude customer/session/order/product identifiers, target fields, post-snapshot events and any feature that uses future information.
- Fit imputation, scaling and encoding inside a scikit-learn Pipeline/ColumnTransformer, using training data only.
- Inspect class balance, label quality, duplicate snapshots, calendar drift, subgroup performance and probability calibration.
- Compare train and validation performance; constrain tree complexity, regularize, use chronological backtesting and avoid repeated tuning against the test set.
- Translate high-risk scores into retention-campaign prioritization, then test campaign incrementality using a controlled experiment. Predictive propensity does not prove that a campaign causes a purchase.

## Run locally (Python 3.10+ recommended)
From this folder:
\`\`\`bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python src/generate_synthetic.py
python src/modeling.py --input data/synthetic_customer_snapshots.csv --output-dir outputs/synthetic_demo
pytest -q
\`\`\`

The generator creates the synthetic input under \`data/\`. The training script writes \`model_comparison.json\`, \`test_predictions.csv\` and a locally serialized demonstration pipeline to the selected output folder. Do not commit real customer data, predictions containing customer-level information, secrets or production model artifacts.

## Repository map
- \`src/modeling.py\`: preprocessing, time split, candidate models, threshold selection and metrics.
- \`src/generate_synthetic.py\`: deterministic synthetic fixture generator.
- \`tests/test_modeling.py\`: regression tests for leakage exclusions, chronological splitting and the demo run.
- \`docs/model_validation_protocol.md\`: detailed target and evaluation protocol.
- \`report/\`: Week 5 Word report (upload the DOCX here).

## Scope and limitations
This is a modeling plan and synthetic software demonstration. Before any real-world use, the data source, customer identity, order/session semantics, label maturity, consent and permitted use must be verified. Automatic feature selection is only a starting safeguard; replace it with an approved allow-list after reviewing the real schema. The synthetic demonstration metrics are not predictions of real-world model performance.
