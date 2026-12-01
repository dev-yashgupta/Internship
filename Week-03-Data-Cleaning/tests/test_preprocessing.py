import pandas as pd
import pytest

from src.preprocessing import clean_events


def sample_frame():
    return pd.DataFrame([
        {"event_time": "2019-10-01 10:00:00 UTC", "event_type": "view",
         "product_id": "1", "price": "10", "user_id": "u1",
         "user_session": "s1", "brand": "A", "category_code": "skincare.face"},
        {"event_time": "bad-time", "event_type": "view", "product_id": "2",
         "price": "12", "user_id": "u2", "user_session": "s2",
         "brand": "B", "category_code": "skincare.face"},
        {"event_time": "2019-10-01 11:00:00 UTC", "event_type": "not-real",
         "product_id": "3", "price": "12", "user_id": "u3",
         "user_session": "s3", "brand": "C", "category_code": "skincare.face"},
        {"event_time": "2019-10-01 12:00:00 UTC", "event_type": "purchase",
         "product_id": "4", "price": "-2", "user_id": "u4",
         "user_session": "s4", "brand": None, "category_code": None},
    ])


def test_invalid_time_and_event_are_quarantined():
    clean, quarantine, _ = clean_events(sample_frame())
    assert len(clean) == 2
    assert len(quarantine) == 2


def test_negative_price_is_flagged_without_dropping_event():
    clean, _, _ = clean_events(sample_frame())
    row = clean.loc[clean["product_id"].eq("4")].iloc[0]
    assert pd.isna(row["price"])
    assert bool(row["price_invalid"])


def test_missing_user_is_retained_but_not_customer_eligible():
    sample = sample_frame().iloc[[0]].copy()
    sample.loc[sample.index[0], "user_id"] = None
    clean, _, _ = clean_events(sample)
    assert len(clean) == 1
    assert not bool(clean.iloc[0]["customer_eligible"])


def test_missing_required_column_fails_fast():
    sample = sample_frame().drop(columns=["event_type"])
    with pytest.raises(ValueError, match="Missing required source columns"):
        clean_events(sample)
