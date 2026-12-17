# Week 6 Evaluation Protocol

## Evaluation stages
1. **Data and label audit:** verify snapshot grain, stable customer identity, distinct completed-order identifier, full 30-day outcome maturity, missingness, timestamp cut-off and exclusions. Product lines from one checkout are not separate orders.
2. **Leakage gate:** predictors must exist at the snapshot. Exclude post-snapshot activity, IDs, target proxies and outcome-period variables. Fit preprocessing only inside the training pipeline.
3. **Temporal validation:** train on earlier data, validate on a later period and test on the newest period. Apply at least a 30-day embargo for a 30-day outcome horizon. Keep the final test untouched until model and threshold decisions are frozen.
4. **Model comparison:** compare a dummy-prior baseline, Logistic Regression, Decision Tree and Random Forest. Select the ranking model on validation Average Precision; choose the operational threshold using outreach capacity and false-positive/false-negative costs.
5. **Final test report:** include class prevalence, confusion matrix, precision, recall, F1/F2, Average Precision, ROC-AUC, balanced accuracy, Brier/log loss and calibration plots. Add bootstrap confidence intervals when the real sample and design permit.
6. **Subgroup and temporal robustness:** examine tenure, purchase-frequency band, product category, device and calendar periods where sample sizes support reporting. Avoid firm conclusions for low-support segments.
7. **Operational readiness:** assess latency, missing feature rates, score distribution, calibration, drift, campaign capacity, consent, frequency caps, inventory and opt-out controls.
8. **Causal impact test:** randomize eligible customers into campaign and holdout groups. Measure incremental repeat-order rate, contribution margin and complaints. A propensity model estimates likelihood; randomized testing estimates campaign impact.

## Metric interpretation
- **Accuracy:** correct classifications divided by all observations; can be misleading under class imbalance.
- **Precision:** share of predicted-positive/contacted customers who actually repeat.
- **Recall:** share of actual repeat purchasers identified.
- **F1/F2:** combine precision and recall; F2 gives greater weight to recall.
- **Average Precision:** summarizes the precision-recall curve and is informative when positives are uncommon.
- **ROC-AUC:** discrimination/ranking quality across thresholds; does not specify a usable campaign threshold.
- **Brier score/log loss:** probabilistic scoring metrics. Use reliability diagrams to inspect calibration directly.
- **Top-K precision/recall and lift:** show the value of the top-ranked customers under contact-capacity limits.

## Synthetic demonstration summary
The example holdout has 328 records and 81 positive labels (24.7%). Logistic Regression was selected by validation Average Precision. On the synthetic holdout it has Average Precision 0.496, ROC-AUC 0.698, precision 0.338 and recall 0.667 at threshold 0.44; confusion counts are TN=141, FP=106, FN=27, TP=54. These are generated demonstration values, not real-customer findings.

## Business translation
The scorecard illustrates why accuracy alone can mislead: the dummy baseline reaches 75.3% accuracy by predicting no repeat buyers, while its precision and recall are both zero. At a hypothetical 20% contact capacity, the synthetic top-K table selects 65 customers, of whom 30 are positive in the held-out labels. This is a ranking illustration, not a forecast of campaign response.

The financial sensitivity scenario uses assumed contact cost, incremental uplift and contribution margin. It is not model output or ROI evidence. Estimate real incremental impact through a randomized holdout before scaling spend.

## Governance and limitations
Use model scores only to prioritize an approved experiment, not to deny service or infer sensitive traits. Respect consent, marketing preferences, contact limits and customer protections. Preserve the dataset snapshot, code/version, model card, threshold decision and rollback path. Monitor input drift, feature coverage, score/calibration drift, subgroup performance and observed campaign outcomes. Synthetic examples validate the communication workflow only; they do not establish real-world performance, fairness, seasonality or production readiness.
