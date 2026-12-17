from pathlib import Path
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from scorecard import safe_divide, business_scenario, build_scorecard


def test_safe_divide_handles_zero():
    assert safe_divide(5, 0) == 0.0
    assert safe_divide(3, 6) == 0.5


def test_business_scenario_is_explicitly_illustrative():
    result = business_scenario(100, contact_cost=5, assumed_uplift=0.02, contribution_margin=300)
    assert result["illustrative_campaign_cost_inr"] == 500
    assert result["illustrative_incremental_orders"] == 2
    assert result["illustrative_incremental_contribution_inr"] == 600
    assert "randomized holdout" in result["caveat"]


def test_scorecard_champion_and_counts(tmp_path):
    result = build_scorecard(ROOT / "data", tmp_path)
    assert result["source_status"] == "synthetic demonstration only"
    assert result["champion_by_holdout_average_precision"] == "logistic_regression"
    assert result["confusion_counts"] == {"tn": 141, "fp": 106, "fn": 27, "tp": 54}


def test_output_artifacts_are_created(tmp_path):
    build_scorecard(ROOT / "data", tmp_path)
    assert (tmp_path / "test_metric_summary.csv").exists()
    assert (tmp_path / "top_k_campaign_summary.csv").exists()
    assert (tmp_path / "business_evaluation_summary.json").exists()
