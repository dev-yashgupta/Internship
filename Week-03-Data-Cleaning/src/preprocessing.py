"""Leakage-aware cleaning pipeline for REES46-style cosmetics event CSVs.

This implementation expects the event schema documented in the Week 2 plan.
It keeps raw files untouched, quarantines structurally unusable records, and
flags suspicious numeric values instead of silently deleting them.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

REQUIRED_COLUMNS = [
    "event_time", "event_type", "product_id", "price", "user_id", "user_session"
]
OPTIONAL_COLUMNS = ["category_id", "category_code", "brand"]
ALLOWED_EVENTS = {"view", "cart", "remove_from_cart", "purchase"}
EVENT_ALIASES = {
    "add_to_cart": "cart",
    "add to cart": "cart",
    "remove from cart": "remove_from_cart",
}


def load_events(path: str | Path) -> pd.DataFrame:
    """Load CSV while preserving identifier columns as strings."""
    dtype = {
        "event_type": "string",
        "product_id": "string",
        "category_id": "string",
        "category_code": "string",
        "brand": "string",
        "user_id": "string",
        "user_session": "string",
    }
    return pd.read_csv(path, dtype=dtype, low_memory=False)


def normalize_text(series: pd.Series) -> pd.Series:
    """Trim strings and convert common textual null tokens to pd.NA."""
    cleaned = series.astype("string").str.strip()
    return cleaned.replace({"": pd.NA, "nan": pd.NA, "None": pd.NA, "NULL": pd.NA})


def clean_events(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Return (clean_events, quarantined_events, quality_metrics)."""
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in raw.columns]
    if missing_columns:
        raise ValueError(f"Missing required source columns: {missing_columns}")

    df = raw.copy()
    original_columns = list(df.columns)
    exact_duplicates = df.duplicated(subset=original_columns, keep="first")
    df.insert(0, "source_row_number", np.arange(1, len(df) + 1))

    # Preserve source text before any normalization or parsing.
    df["event_time_source_value"] = df["event_time"].astype("string")
    df["event_type_source_value"] = df["event_type"].astype("string")

    for column in [
        "event_type", "product_id", "category_id", "category_code",
        "brand", "user_id", "user_session",
    ]:
        if column in df.columns:
            df[column] = normalize_text(df[column])

    df["event_type"] = df["event_type"].str.lower().replace(EVENT_ALIASES)
    df["event_time"] = pd.to_datetime(df["event_time"], errors="coerce", utc=True)
    df["price_raw"] = df["price"].astype("string")
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df["price"] = df["price"].replace([np.inf, -np.inf], np.nan)

    # Optional categorical fields receive explicit values rather than silent row loss.
    for column, fallback in [
        ("brand", "unknown"),
        ("category_code", "unclassified"),
        ("category_id", "unknown"),
    ]:
        if column not in df.columns:
            df[column] = pd.NA
        df[column] = df[column].fillna(fallback)

    invalid_time = df["event_time"].isna()
    invalid_event = ~df["event_type"].isin(ALLOWED_EVENTS)
    missing_product = df["product_id"].isna()
    quarantine_mask = exact_duplicates | invalid_time | invalid_event | missing_product

    reasons = []
    for duplicate, bad_time, bad_event, no_product in zip(
        exact_duplicates, invalid_time, invalid_event, missing_product
    ):
        flags = []
        if duplicate:
            flags.append("exact_duplicate")
        if bad_time:
            flags.append("invalid_or_missing_event_time")
        if bad_event:
            flags.append("unsupported_or_missing_event_type")
        if no_product:
            flags.append("missing_product_id")
        reasons.append(";".join(flags))

    df["quarantine_reason"] = reasons
    quarantined = df.loc[quarantine_mask].copy()
    clean = df.loc[~quarantine_mask].copy()

    # Keep event rows when price is unusable; flag the issue for later analysis.
    clean["price_invalid"] = clean["price"].isna() | (clean["price"] < 0)
    clean.loc[clean["price"] < 0, "price"] = np.nan
    clean["price_zero"] = clean["price"].eq(0).fillna(False)
    clean["customer_eligible"] = clean["user_id"].notna() & clean["user_id"].ne("")
    clean["session_eligible"] = (
        clean["user_session"].notna() & clean["user_session"].ne("")
    )

    valid_prices = clean.loc[clean["price"].notna() & (clean["price"] >= 0), "price"]
    if len(valid_prices) >= 4:
        q1, q3 = valid_prices.quantile([0.25, 0.75])
        iqr = q3 - q1
        lower = max(0.0, float(q1 - 1.5 * iqr))
        upper = float(q3 + 1.5 * iqr)
        clean["price_outlier_flag"] = clean["price"].notna() & (
            (clean["price"] < lower) | (clean["price"] > upper)
        )
        outlier_rule = {
            "method": "1.5*IQR diagnostic",
            "lower_bound": lower,
            "upper_bound": upper,
        }
    else:
        clean["price_outlier_flag"] = False
        outlier_rule = {"method": "not calculated: fewer than 4 valid prices"}

    metrics: dict[str, Any] = {
        "raw_rows": int(len(raw)),
        "quarantined_rows": int(quarantine_mask.sum()),
        "clean_event_rows": int(len(clean)),
        "exact_duplicate_rows_quarantined": int(exact_duplicates.sum()),
        "invalid_timestamp_rows": int(invalid_time.sum()),
        "invalid_event_type_rows": int(invalid_event.sum()),
        "missing_product_id_rows": int(missing_product.sum()),
        "customer_ineligible_rows_retained": int((~clean["customer_eligible"]).sum()),
        "session_ineligible_rows_retained": int((~clean["session_eligible"]).sum()),
        "invalid_or_missing_price_rows_retained_with_flag": int(clean["price_invalid"].sum()),
        "zero_price_rows_retained_with_flag": int(clean["price_zero"].sum()),
        "price_outlier_rows_flagged_not_removed": int(clean["price_outlier_flag"].sum()),
        "price_outlier_rule": outlier_rule,
        "event_type_counts_after_cleaning": {
            str(key): int(value)
            for key, value in clean["event_type"].value_counts(dropna=False).items()
        },
        "optional_brand_unknown_rows": int(clean["brand"].eq("unknown").sum()),
        "optional_category_unclassified_rows": int(
            clean["category_code"].eq("unclassified").sum()
        ),
        "notes": [
            "Synthetic demonstration metrics are not real dataset findings.",
            "Missing user IDs remain available for event-level analysis but are ineligible for customer-level prediction.",
            "Price outliers are flagged, not automatically deleted.",
            "Purchase event rows are not assumed to equal distinct orders without source-semantic validation.",
        ],
    }
    return clean, quarantined, metrics


def run_pipeline(input_path: str | Path, output_dir: str | Path) -> dict[str, Any]:
    """Run cleaning and write retained rows, quarantine rows and a JSON audit."""
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    raw = load_events(input_path)
    clean, quarantine, metrics = clean_events(raw)

    clean.to_csv(output / "cleaned_events.csv", index=False)
    quarantine.to_csv(output / "quarantined_events.csv", index=False)
    with (output / "quality_report.json").open("w", encoding="utf-8") as handle:
        json.dump(metrics, handle, indent=2, ensure_ascii=False)
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Clean REES46-style cosmetics event CSVs"
    )
    parser.add_argument("--input", required=True, help="Path to approved raw CSV")
    parser.add_argument("--output-dir", default="outputs", help="Output directory")
    args = parser.parse_args()
    print(json.dumps(run_pipeline(args.input, args.output_dir), indent=2))


if __name__ == "__main__":
    main()
