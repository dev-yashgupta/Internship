# Week 4 — Exploratory Data Analysis and Feature Engineering

## Project
**Predicting Repeat Purchases in Online Skincare Retail** (Beauty & Wellness).

## Objective
Define a reproducible EDA workflow for the preprocessed event data from Week 3 and design customer-level features for a future repeat-purchase model.

> **Data status:** This repository currently documents the analysis plan and reusable feature-engineering code. Do not interpret illustrative examples as findings from the REES46 dataset. Run the workflow on the actual, licensed dataset before reporting empirical results.

## Suggested structure
- `data/`: place approved input data here; do not commit private or licensed raw customer data.
- `notebooks/`: EDA notebook and exported figures.
- `src/feature_engineering.py`: reusable customer-level feature builder.
- `report/`: Week 4 Word report and supporting notes.
- `outputs/`: aggregate tables and plots; avoid personal data.

## EDA workflow
1. Confirm the input schema, event grain, timezone, date coverage and data provenance.
2. Profile row counts, unique customers/sessions/products, event types, missingness and duplicates.
3. Examine event and purchase volume over time; check weekday, month and seasonal patterns.
4. Analyse customer activity, recency, frequency, monetary value and browsing-to-purchase behaviour.
5. Compare product/category performance, price distributions and category diversity.
6. Use distributions, box plots, time-series plots, cohort heatmaps and correlation analysis. Use statistical tests only after checking assumptions and sample sizes.
7. Document each finding with its denominator, time window, limitations and business implication.

## Target and leakage controls
Define a customer observation date. Build predictors only from events on or before that date. Define repeat purchase using a distinct, validated order identifier in a later outcome window. If the source only contains product-level event rows and no reliable order ID, document the limitation and do not silently equate purchase-event rows with unique orders.

## Feature groups
- Recency/frequency: days since last purchase, purchase-event count, active days.
- Monetary: spend sum/mean/median, average item price, price variability.
- Engagement: views, cart events, purchases, view-to-cart and cart-to-purchase ratios.
- Product preference: unique products/categories, category shares, dominant category.
- Temporal: purchase weekday/hour mix and inter-purchase gaps.
- Interactions: recency × frequency, category diversity × purchase frequency.

Ratios must use safe zero-denominator handling. Fit imputers, encoders and scalers on training data only.

## Run
Install dependencies from the repository root:
```bash
python -m pip install -r requirements.txt
```

Feature builder usage:
```python
import pandas as pd
from Week_04_EDA_Feature_Engineering.src.feature_engineering import build_customer_features

events = pd.read_csv("path/to/cleaned_events.csv")
features = build_customer_features(events, observation_date="2026-01-01")
features.to_csv("customer_features.csv", index=False)
```

Adjust the observation date and source column mappings to the real dataset. Review the function docstring and validate the input grain before using the output for modeling.

## Acceptance checklist
- [ ] Input schema and event grain documented.
- [ ] Missingness and duplicate profile saved.
- [ ] Time, customer, product and category plots reviewed.
- [ ] Statistical comparisons include assumptions and effect sizes where appropriate.
- [ ] Feature definitions and lookback windows documented.
- [ ] No post-observation information enters predictors.
- [ ] Train/test split is chronological or otherwise appropriate to the prediction design.
- [ ] Actual findings are distinguished from synthetic examples.
