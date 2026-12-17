"""Reusable customer-level feature engineering for skincare event data.

Expected columns: event_time, event_type, product_id, price, user_id.
Input must already have passed the Week 3 cleaning and schema checks.

Important:
- This function aggregates event rows, not guaranteed unique orders.
- A purchase-event count must not be described as order count unless the
  source has a validated order identifier and deduplication rule.
- Pass an observation_date and use only events at or before that date.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


REQUIRED_COLUMNS = {"event_time", "event_type", "product_id", "price", "user_id"}


def build_customer_features(
    events: pd.DataFrame,
    observation_date: str | pd.Timestamp,
) -> pd.DataFrame:
    """Build illustrative customer features from cleaned event-level data.

    Parameters
    ----------
    events:
        Cleaned event-level dataframe with the required columns.
    observation_date:
        Inclusive cutoff. Events after this timestamp are excluded.

    Returns
    -------
    pandas.DataFrame
        One row per non-null user_id, with event-level behavioural features.
    """
    missing = REQUIRED_COLUMNS.difference(events.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    data = events.copy()
    data["event_time"] = pd.to_datetime(data["event_time"], errors="coerce", utc=True)
    cutoff = pd.Timestamp(observation_date)
    cutoff = cutoff.tz_localize("UTC") if cutoff.tzinfo is None else cutoff.tz_convert("UTC")

    data["price"] = pd.to_numeric(data["price"], errors="coerce")
    data["event_type"] = data["event_type"].astype("string").str.strip().str.lower()
    data = data.loc[
        data["user_id"].notna()
        & data["event_time"].notna()
        & (data["event_time"] <= cutoff)
    ].copy()

    if data.empty:
        return pd.DataFrame(columns=["user_id"])

    data["is_view"] = data["event_type"].eq("view").astype("int8")
    data["is_cart"] = data["event_type"].isin(["cart", "add_to_cart"]).astype("int8")
    data["is_purchase"] = data["event_type"].eq("purchase").astype("int8")

    # Monetary metrics are computed only from purchase event rows with valid prices.
    purchase_prices = data.loc[data["is_purchase"].eq(1) & data["price"].ge(0)]
    monetary = purchase_prices.groupby("user_id")["price"].agg(
        purchase_price_sum="sum",
        purchase_price_mean="mean",
        purchase_price_median="median",
        purchase_price_std="std",
    )

    features = data.groupby("user_id").agg(
        first_event_time=("event_time", "min"),
        last_event_time=("event_time", "max"),
        event_count=("event_type", "size"),
        view_event_count=("is_view", "sum"),
        cart_event_count=("is_cart", "sum"),
        purchase_event_count=("is_purchase", "sum"),
        active_days=("event_time", lambda s: s.dt.floor("D").nunique()),
        unique_products=("product_id", "nunique"),
    )

    features = features.join(monetary, how="left")
    features["days_since_last_event"] = (
        cutoff - features["last_event_time"]
    ).dt.total_seconds() / 86400.0

    features["view_to_cart_ratio"] = np.divide(
        features["cart_event_count"],
        features["view_event_count"],
        out=np.zeros(len(features), dtype=float),
        where=features["view_event_count"].to_numpy() != 0,
    )
    features["cart_to_purchase_event_ratio"] = np.divide(
        features["purchase_event_count"],
        features["cart_event_count"],
        out=np.zeros(len(features), dtype=float),
        where=features["cart_event_count"].to_numpy() != 0,
    )
    features["purchase_events_per_active_day"] = np.divide(
        features["purchase_event_count"],
        features["active_days"],
        out=np.zeros(len(features), dtype=float),
        where=features["active_days"].to_numpy() != 0,
    )

    features = features.reset_index()
    features["observation_date"] = cutoff
    return features
