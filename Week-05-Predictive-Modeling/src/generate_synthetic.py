"""Generate a deterministic, clearly synthetic customer snapshot CSV."""
from pathlib import Path
import numpy as np
import pandas as pd


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    data_dir = root / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    rng = np.random.default_rng(2026)
    n = 2200
    dates = pd.Timestamp("2024-01-01", tz="UTC") + pd.to_timedelta(
        rng.integers(0, 760, size=n), unit="D"
    )
    recency = rng.integers(1, 120, size=n)
    purchase_count = rng.poisson(2.4, size=n)
    spend = np.round(np.maximum(0, rng.normal(1150, 650, size=n)), 2)
    views = rng.poisson(8, size=n)
    carts = np.minimum(views, rng.poisson(2, size=n))
    category_count = rng.integers(1, 6, size=n)
    gap = np.round(rng.uniform(8, 95, size=n), 1)
    category = rng.choice(
        ["moisturizer", "cleanser", "serum", "sunscreen", "haircare"], size=n
    )
    device = rng.choice(["mobile", "desktop", "tablet"], size=n, p=[0.72, 0.24, 0.04])

    # This artificial relationship exists only to exercise the modeling code.
    logit = (
        -1.8 + 0.23 * purchase_count - 0.018 * recency + 0.00065 * spend
        + 0.11 * carts + 0.12 * category_count - 0.006 * gap
        + (category == "serum") * 0.18 + (device == "mobile") * 0.10
    )
    probability = 1 / (1 + np.exp(-logit))
    target = rng.binomial(1, probability)

    frame = pd.DataFrame({
        "customer_id": [f"SYN-{i:05d}" for i in range(n)],
        "snapshot_date": dates.strftime("%Y-%m-%d"),
        "days_since_last_purchase": recency,
        "purchase_sessions_90d": purchase_count,
        "spend_90d": spend,
        "product_views_30d": views,
        "cart_sessions_30d": carts,
        "category_count_90d": category_count,
        "mean_interpurchase_gap_days": gap,
        "preferred_category": category,
        "device_type": device,
        "repeat_purchase_30d": target,
    }).sort_values("snapshot_date")
    output = data_dir / "synthetic_customer_snapshots.csv"
    frame.to_csv(output, index=False)
    print(f"Created {len(frame)} synthetic rows: {output}")


if __name__ == "__main__":
    main()
