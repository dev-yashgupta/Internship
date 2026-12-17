"""Leakage-aware models for 30-day repeat-purchase prediction."""
from __future__ import annotations
import argparse
import json
import warnings
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, average_precision_score, balanced_accuracy_score,
    brier_score_loss, confusion_matrix, f1_score, fbeta_score,
    precision_score, recall_score, roc_auc_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

LEAKAGE_PREFIXES = ("future_", "next_", "outcome_", "target_")
LEAKAGE_TOKENS = ("label", "repeat_purchase_30d", "purchased_in_window", "post_snapshot")
IDENTIFIER_COLUMNS = {
    "customer_id", "user_id", "user_session", "session_id", "order_id", "customer_key"
}


def select_feature_columns(frame: pd.DataFrame, target: str, date_col: str,
                           customer_id_col: str | None = None) -> list[str]:
    """Select candidate predictors; review them and replace with an approved allow-list for real data."""
    excluded = {target, date_col} | IDENTIFIER_COLUMNS
    if customer_id_col:
        excluded.add(customer_id_col)
    columns = []
    for col in frame.columns:
        lower = str(col).strip().lower()
        if col in excluded or lower.startswith(LEAKAGE_PREFIXES):
            continue
        if any(token in lower for token in LEAKAGE_TOKENS) or lower.endswith(("_id", "_key")):
            continue
        columns.append(col)
    if not columns:
        raise ValueError("No eligible predictor columns remain.")
    return columns


def chronological_split(frame: pd.DataFrame, date_col: str, horizon_days: int = 30):
    """Chronological 70/15/15-style split with a calendar embargo around later partitions."""
    dates = pd.to_datetime(frame[date_col], errors="coerce", utc=True)
    if dates.isna().any() or dates.nunique() < 20:
        raise ValueError("Valid dates and at least 20 distinct snapshot dates are required.")
    q1, q2 = dates.quantile(0.70), dates.quantile(0.85)
    gap = pd.Timedelta(days=horizon_days)
    train = frame.index[dates <= q1 - gap]
    valid = frame.index[(dates > q1) & (dates <= q2 - gap)]
    test = frame.index[dates > q2]
    if min(len(train), len(valid), len(test)) == 0:
        raise ValueError("Empty partition; review data history, snapshot frequency and target horizon.")
    info = {
        "train_end": str(dates.loc[train].max().date()),
        "validation_start": str(dates.loc[valid].min().date()),
        "validation_end": str(dates.loc[valid].max().date()),
        "test_start": str(dates.loc[test].min().date()),
        "gap_days": str(horizon_days),
    }
    return train, valid, test, info


def make_preprocessor(X: pd.DataFrame, scale_numeric: bool = True) -> ColumnTransformer:
    numeric = X.select_dtypes(include=["number", "bool"]).columns.tolist()
    categorical = [c for c in X.columns if c not in numeric]
    transformers = []
    if numeric:
        steps = [("imputer", SimpleImputer(strategy="median"))]
        if scale_numeric:
            steps.append(("scaler", StandardScaler()))
        transformers.append(("numeric", Pipeline(steps), numeric))
    if categorical:
        cat_pipe = Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore", min_frequency=5)),
        ])
        transformers.append(("categorical", cat_pipe, categorical))
    if not transformers:
        raise ValueError("No numeric or categorical predictors found.")
    return ColumnTransformer(transformers, remainder="drop")


def build_models(X_train: pd.DataFrame) -> dict[str, Pipeline]:
    return {
        "dummy_baseline": Pipeline([("model", DummyClassifier(strategy="prior"))]),
        "logistic_regression": Pipeline([
            ("preprocess", make_preprocessor(X_train, True)),
            ("model", LogisticRegression(
                class_weight="balanced", C=1.0, max_iter=2000, random_state=42
            )),
        ]),
        "decision_tree": Pipeline([
            ("preprocess", make_preprocessor(X_train, False)),
            ("model", DecisionTreeClassifier(
                max_depth=5, min_samples_leaf=20, class_weight="balanced", random_state=42
            )),
        ]),
        "random_forest": Pipeline([
            ("preprocess", make_preprocessor(X_train, False)),
            ("model", RandomForestClassifier(
                n_estimators=300, max_depth=12, min_samples_leaf=10,
                max_features="sqrt", class_weight="balanced_subsample",
                n_jobs=-1, random_state=42,
            )),
        ]),
    }


def choose_f2_threshold(y_true: pd.Series, probabilities: np.ndarray) -> float:
    """Choose a recall-oriented threshold on validation data only."""
    best_threshold, best_score = 0.5, -1.0
    for threshold in np.linspace(0.05, 0.95, 91):
        pred = (probabilities >= threshold).astype(int)
        rate = float(np.mean(pred))
        if rate <= 0 or rate > 0.80:  # demonstration guardrail; set capacity from business policy
            continue
        score = fbeta_score(y_true, pred, beta=2, zero_division=0)
        if score > best_score:
            best_threshold, best_score = float(threshold), float(score)
    return best_threshold


def score_predictions(y_true: pd.Series, probabilities: np.ndarray, threshold: float) -> dict[str, Any]:
    pred = (probabilities >= threshold).astype(int)
    labels = np.asarray(y_true, dtype=int)
    result = {
        "n_rows": int(len(labels)), "positive_rate": float(np.mean(labels)),
        "threshold": float(threshold), "accuracy": float(accuracy_score(labels, pred)),
        "balanced_accuracy": float(balanced_accuracy_score(labels, pred)),
        "precision": float(precision_score(labels, pred, zero_division=0)),
        "recall": float(recall_score(labels, pred, zero_division=0)),
        "f1": float(f1_score(labels, pred, zero_division=0)),
        "f2": float(fbeta_score(labels, pred, beta=2, zero_division=0)),
        "brier_score": float(brier_score_loss(labels, probabilities)),
        "confusion_matrix_tn_fp_fn_tp": confusion_matrix(labels, pred, labels=[0, 1]).ravel().tolist(),
    }
    if np.unique(labels).size == 2:
        result["roc_auc"] = float(roc_auc_score(labels, probabilities))
        result["average_precision_pr_auc"] = float(average_precision_score(labels, probabilities))
    else:
        result["roc_auc"] = None
        result["average_precision_pr_auc"] = None
    return result


def run_training(input_path: Path, output_dir: Path, target: str = "repeat_purchase_30d",
                 date_col: str = "snapshot_date", customer_id_col: str | None = "customer_id",
                 horizon_days: int = 30) -> dict[str, Any]:
    data = pd.read_csv(input_path)
    missing = {target, date_col} - set(data.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")
    if customer_id_col and customer_id_col in data and data[customer_id_col].duplicated().any():
        warnings.warn(
            "Repeated customers exist across snapshots. Use one prespecified index snapshot per customer "
            "or a customer-aware temporal backtest for primary evaluation.", UserWarning
        )
    y = pd.to_numeric(data[target], errors="coerce")
    if y.isna().any() or not set(y.unique()).issubset({0, 1}):
        raise ValueError(f"{target} must contain only binary values 0 and 1.")
    y = y.astype(int)
    features = select_feature_columns(data, target, date_col, customer_id_col)
    train, valid, test, split_info = chronological_split(data, date_col, horizon_days)
    X_train, y_train = data.loc[train, features], y.loc[train]
    X_valid, y_valid = data.loc[valid, features], y.loc[valid]
    X_test, y_test = data.loc[test, features], y.loc[test]
    for name, labels in [("train", y_train), ("validation", y_valid), ("test", y_test)]:
        if labels.nunique() < 2:
            raise ValueError(f"{name} partition contains only one class; adjust split or history.")

    output_dir.mkdir(parents=True, exist_ok=True)
    results, fitted = {}, {}
    for name, pipe in build_models(X_train).items():
        pipe.fit(X_train, y_train)
        val_prob = pipe.predict_proba(X_valid)[:, 1]
        threshold = choose_f2_threshold(y_valid, val_prob)
        test_prob = pipe.predict_proba(X_test)[:, 1]
        results[name] = {
            "validation": score_predictions(y_valid, val_prob, threshold),
            "test": score_predictions(y_test, test_prob, threshold),
        }
        fitted[name] = pipe

    champion = max(
        results,
        key=lambda k: results[k]["validation"]["average_precision_pr_auc"]
        if results[k]["validation"]["average_precision_pr_auc"] is not None else -1,
    )
    joblib.dump(fitted[champion], output_dir / f"{champion}.joblib")
    report = {
        "input_file": input_path.name, "target": target,
        "prediction_horizon_days": horizon_days, "split": split_info,
        "rows": {"total": len(data), "train": len(train), "validation": len(valid), "test": len(test)},
        "feature_columns": features,
        "excluded_columns": sorted(set(data.columns) - set(features) - {target}),
        "model_comparison": results,
        "champion_selected_on_validation_average_precision": champion,
        "interpretation_note": "Synthetic fixture metrics are code demonstrations, not real customer evidence.",
    }
    (output_dir / "model_comparison.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    champion_prob = fitted[champion].predict_proba(X_test)[:, 1]
    threshold = results[champion]["validation"]["threshold"]
    pd.DataFrame({
        "snapshot_date": pd.to_datetime(data.loc[test, date_col]).astype(str).values,
        "actual": y_test.values, "predicted_probability": champion_prob,
        "predicted_class_at_validation_threshold": (champion_prob >= threshold).astype(int),
    }).to_csv(output_dir / "test_predictions.csv", index=False)
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="Customer snapshot CSV")
    parser.add_argument("--output-dir", type=Path, default=Path("outputs"))
    parser.add_argument("--target", default="repeat_purchase_30d")
    parser.add_argument("--date-col", default="snapshot_date")
    parser.add_argument("--customer-id-col", default="customer_id")
    parser.add_argument("--horizon-days", type=int, default=30)
    args = parser.parse_args()
    result = run_training(
        args.input, args.output_dir, args.target, args.date_col,
        args.customer_id_col or None, args.horizon_days
    )
    print(json.dumps({
        "champion_selected_on_validation_average_precision": result["champion_selected_on_validation_average_precision"],
        "rows": result["rows"],
        "test_metrics": {k: v["test"] for k, v in result["model_comparison"].items()},
    }, indent=2))


if __name__ == "__main__":
    main()
