"""Build a stakeholder scorecard from synthetic Week 6 evaluation summaries.

The bundled input tables are synthetic teaching examples, not customer evidence.
"""
from __future__ import annotations
import json
from pathlib import Path
import pandas as pd


def safe_divide(numerator: float, denominator: float) -> float:
    return float(numerator / denominator) if denominator else 0.0


def business_scenario(contact_volume: int, contact_cost: float = 6.0,
                      assumed_uplift: float = 0.03,
                      contribution_margin: float = 400.0) -> dict:
    campaign_cost = contact_volume * contact_cost
    incremental_orders = contact_volume * assumed_uplift
    contribution = incremental_orders * contribution_margin
    return {
        "contact_volume": int(contact_volume),
        "assumed_contact_cost_inr": float(contact_cost),
        "assumed_incremental_uplift": float(assumed_uplift),
        "assumed_contribution_margin_per_order_inr": float(contribution_margin),
        "illustrative_campaign_cost_inr": round(campaign_cost, 2),
        "illustrative_incremental_orders": round(incremental_orders, 2),
        "illustrative_incremental_contribution_inr": round(contribution, 2),
        "illustrative_net_contribution_before_overhead_inr": round(contribution - campaign_cost, 2),
        "caveat": "All economics are assumptions. Only a randomized holdout can estimate causal incremental lift."
    }


def build_scorecard(data_dir: Path, output_dir: Path) -> dict:
    metrics_path = data_dir / "test_metric_summary_synthetic.csv"
    topk_path = data_dir / "top_k_campaign_summary_synthetic.csv"
    metrics = pd.read_csv(metrics_path)
    topk = pd.read_csv(topk_path)
    required_metrics = {"model", "accuracy", "precision", "recall", "f1", "f2",
                        "roc_auc", "average_precision", "brier_score", "tn", "fp", "fn", "tp"}
    if not required_metrics.issubset(metrics.columns):
        raise ValueError(f"Metric file is missing: {sorted(required_metrics - set(metrics.columns))}")
    required_topk = {"share_selected", "customers_selected", "precision_at_k", "recall_at_k"}
    if not required_topk.issubset(topk.columns):
        raise ValueError(f"Top-K file is missing: {sorted(required_topk - set(topk.columns))}")

    output_dir.mkdir(parents=True, exist_ok=True)
    metrics.sort_values("average_precision", ascending=False).to_csv(
        output_dir / "test_metric_summary.csv", index=False
    )
    topk.to_csv(output_dir / "top_k_campaign_summary.csv", index=False)
    champion = metrics.sort_values("average_precision", ascending=False).iloc[0]
    contact_volume = int(champion["tp"] + champion["fp"])
    summary = {
        "source_status": "synthetic demonstration only",
        "champion_by_holdout_average_precision": str(champion["model"]),
        "holdout_rows": int(champion["n_test"]),
        "positive_rate": float(champion["positive_rate"]),
        "champion_metrics": {
            key: float(champion[key]) for key in
            ["accuracy", "precision", "recall", "f1", "f2", "roc_auc", "average_precision", "brier_score"]
        },
        "confusion_counts": {
            key: int(champion[key]) for key in ["tn", "fp", "fn", "tp"]
        },
        "top_k_rows": topk.to_dict(orient="records"),
        "illustrative_economics": business_scenario(contact_volume),
        "interpretation": "Predictive propensity is not incremental campaign impact. Do not claim ROI from synthetic data."
    }
    (output_dir / "business_evaluation_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    return summary


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    summary = build_scorecard(root / "data", root / "outputs")
    print(json.dumps({
        "source_status": summary["source_status"],
        "champion_by_holdout_average_precision": summary["champion_by_holdout_average_precision"],
        "holdout_rows": summary["holdout_rows"],
        "confusion_counts": summary["confusion_counts"]
    }, indent=2))


if __name__ == "__main__":
    main()
