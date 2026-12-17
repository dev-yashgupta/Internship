# Model Validation Protocol — Week 5

## 1. Prediction unit and decision point
Create one observation for each eligible existing customer at a predeclared scoring date. The scoring date must correspond to a realistic business decision point (for example, a weekly retention-campaign selection). Record the timezone, event cutoff and data extraction timestamp.

## 2. Target and outcome maturity
Recommended target: at least one additional distinct completed order in the 30 calendar days after the snapshot. Use a verified order/transaction key. Do not count product line-items as separate orders. A purchase-session proxy is permissible only where the source semantics prove that a session represents one checkout; document it as a proxy. Customers without a fully observed outcome window are censored and must not be labelled negative.

## 3. Predictor window
Construct all predictors from the 90 days ending at or before the snapshot, unless a field has a separately justified window. Potential features include days since last purchase, validated purchase count, spend, active days, views, cart sessions, category diversity, preferred category, inter-purchase interval and device category. Exclude IDs, direct target components, post-snapshot events and variables unavailable at scoring time.

## 4. Temporal partition
Sort by snapshot date. Use an earlier training block, a later validation block and the newest final test block. A nominal 70/15/15 split is a planning target, not a hard requirement. Apply an embargo of at least the outcome horizon (30 calendar days) between blocks so labels mature without temporal overlap. The demonstration split uses date quantiles and a 30-day gap; inspect exact dates and sample counts on real data. If multiple snapshots belong to a customer, account for dependence with a customer-aware temporal design or choose one prespecified index snapshot per customer for the primary test.

## 5. Pipeline and model selection
Fit imputation, one-hot encoding and scaling within a scikit-learn Pipeline/ColumnTransformer. Logistic Regression receives scaled numeric values; tree models do not require standardization. Compare a prior dummy baseline, regularized Logistic Regression, a constrained Decision Tree and a Random Forest. Select the model using validation Average Precision, then select a classification threshold using a predeclared business objective (F2 or capacity-constrained precision/recall). Freeze both before the final test.

## 6. Metrics
Report positive prevalence and:
- Average Precision / PR-AUC as the primary ranking metric for an imbalanced positive class.
- Precision, recall, F1 and F2 at the selected threshold.
- ROC-AUC and balanced accuracy as additional discrimination summaries.
- Confusion matrix with TN, FP, FN and TP.
- Brier score and calibration plot for probability quality.
- Precision@K / lift@K where the business can contact only the top K or a fixed share of customers.

RMSE is not the primary metric for a binary label. Use MAE/RMSE only for a distinct continuous forecasting target such as 30-day revenue, with its own leakage-safe design.

## 7. Overfit, underfit and robustness checks
Compare train and validation metrics; use regularization, tree depth and minimum leaf-size constraints; inspect learning curves where sample size permits. Check subgroup metrics, calendar drift, missingness shifts, label-noise cases and calibration. Repeat evaluation across more than one forward time window when sufficient history exists. Do not repeatedly adjust models based on the final test results.

## 8. Operational interpretation
A propensity score estimates likelihood, not incremental campaign impact. Translate ranked scores into a feasible contact list with exclusions for consent, contact frequency, inventory and customer-care policy. Run a randomized holdout or other suitable causal experiment to estimate whether the campaign changes repeat purchasing. Monitor input drift, score distribution, calibration and realized outcomes after deployment.

## 9. Limitations to declare
A synthetic fixture validates code paths only. It cannot establish business lift, accuracy on real customers, seasonality, fairness or production readiness. Verify the dataset licence, permitted purpose, customer identity quality, order/session grain and complete observation windows before modeling real data.
