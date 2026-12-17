# Week 6 — Model Evaluation, Reporting & Business Impact Communication

## Project
**Predicting Repeat Purchases in Online Skincare Retail** — Beauty & Wellness.

## Purpose
This final-week package explains how to evaluate the Week 5 repeat-purchase classifier and communicate its results to both technical reviewers and business stakeholders. It connects classification metrics, temporal validation, operational constraints and a controlled marketing experiment.

> **Evidence status:** All committed numerical tables are synthetic demonstration outputs. They are not findings from REES46 or real skincare customers. They do not prove campaign uplift, incremental revenue or production readiness.

## Contents
- `src/scorecard.py`: rebuilds a compact evaluation scorecard and illustrative campaign-cost calculation from the committed synthetic CSV summaries.
- `data/`: clearly labelled synthetic holdout metric and top-K summaries.
- `docs/evaluation_protocol.md`: validation stages, metric rationale, monitoring and experiment design.
- `docs/evaluation_flow.mmd`: evaluation lifecycle flowchart.
- `tests/`: automated checks for metric handling and business arithmetic.
- `report/`: Week 6 Word report upload location.
- `outputs/`: regenerated local scorecard outputs; generated results are not automatically committed.

## Run locally
Python 3.10+ recommended.

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python src/scorecard.py
pytest -q
```

The script reads the synthetic summaries in `data/` and writes CSV/JSON artifacts under `outputs/`.

## Metrics explained for stakeholders
- **Accuracy**: overall share classified correctly; do not use alone when repeat purchasers are a minority.
- **Precision**: share of selected/contacted customers who actually repeated in the outcome window.
- **Recall**: share of all repeat purchasers found by the model.
- **F1/F2**: trade-off summaries; F2 puts more weight on recall.
- **Average Precision / PR-AUC**: ranking quality across precision-recall thresholds; useful for imbalanced outcomes.
- **ROC-AUC**: ranking/discrimination summary, not a campaign threshold.
- **Brier score and calibration plots**: assess probability quality; Brier score is not a calibration-only measure.
- **Top-K precision, recall and lift**: align ranking with a fixed outreach capacity.

## Business-use safeguards
Propensity to purchase is not incremental campaign impact. Treat scores as prioritization for an approved test, then use randomized treatment/holdout groups to estimate incremental repeat-order rate and contribution margin. Verify distinct-order semantics, customer identity, outcome maturity, consent and contact-frequency rules before real use.

Do not publish raw/private customer data, customer-level predictions, credentials or campaign targeting lists.
