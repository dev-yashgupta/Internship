from pathlib import Path
import sys
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from modeling import select_feature_columns, chronological_split, choose_f2_threshold, run_training


def test_feature_selector_excludes_identifiers_and_future_fields():
    data = pd.DataFrame(columns=[
        "customer_id", "snapshot_date", "purchase_count_90d",
        "next_30d_purchase_count", "repeat_purchase_30d", "category"
    ])
    selected = select_feature_columns(data, "repeat_purchase_30d", "snapshot_date", "customer_id")
    assert selected == ["purchase_count_90d", "category"]


def test_chronological_split_orders_partitions_and_embargoes():
    dates = pd.date_range("2025-01-01", periods=400, freq="D", tz="UTC")
    frame = pd.DataFrame({"snapshot_date": dates})
    train, valid, test, info = chronological_split(frame, "snapshot_date", 30)
    assert pd.to_datetime(frame.loc[train, "snapshot_date"]).max() < pd.to_datetime(frame.loc[valid, "snapshot_date"]).min()
    assert pd.to_datetime(frame.loc[valid, "snapshot_date"]).max() < pd.to_datetime(frame.loc[test, "snapshot_date"]).min()
    assert info["gap_days"] == "30"


def test_threshold_is_valid_and_not_degenerate():
    y = pd.Series([0, 0, 0, 1, 1, 1, 0, 1])
    probabilities = np.array([0.05, 0.20, 0.40, 0.55, 0.70, 0.80, 0.35, 0.65])
    threshold = choose_f2_threshold(y, probabilities)
    predicted_rate = float(np.mean(probabilities >= threshold))
    assert 0.05 <= threshold <= 0.95
    assert 0 < predicted_rate <= 0.80


def test_end_to_end_synthetic_demo(tmp_path):
    demo = ROOT / "data" / "synthetic_customer_snapshots.csv"
    if not demo.exists():
        import runpy
        runpy.run_path(str(ROOT / "src" / "generate_synthetic.py"), run_name="__main__")
    result = run_training(demo, tmp_path)
    assert set(result["model_comparison"]) == {
        "dummy_baseline", "logistic_regression", "decision_tree", "random_forest"
    }
    assert (tmp_path / "model_comparison.json").exists()
    assert (tmp_path / "test_predictions.csv").exists()
