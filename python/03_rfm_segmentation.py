"""RFM (Recency, Frequency, Monetary) customer segmentation."""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "cleaned_transactions.csv.gz"
OUT = ROOT / "outputs"


def segment(row: pd.Series) -> str:
    r, f = row["R_score"], row["F_score"]
    if r >= 4 and f >= 4:
        return "Champions"
    if r >= 3 and f >= 3:
        return "Loyal Customers"
    if r >= 4 and f <= 2:
        return "New / Promising"
    if r <= 2 and f >= 3:
        return "At Risk"
    if r <= 2 and f <= 2:
        return "Lost / Hibernating"
    return "Needs Attention"


def main() -> None:
    df = pd.read_csv(CLEAN, parse_dates=["InvoiceDate"])
    snapshot = df["InvoiceDate"].max() + pd.Timedelta(days=1)

    rfm = (
        df.groupby("CustomerID")
        .agg(recency_days=("InvoiceDate", lambda s: (snapshot - s.max()).days),
             frequency=("InvoiceNo", "nunique"),
             monetary=("Revenue", "sum"))
        .reset_index()
    )
    # Rank-based quintiles handle the many tied frequency values.
    rfm["R_score"] = pd.qcut(
        rfm["recency_days"].rank(method="first"), 5, labels=[5, 4, 3, 2, 1]
    ).astype(int)
    rfm["F_score"] = pd.qcut(
        rfm["frequency"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]
    ).astype(int)
    rfm["M_score"] = pd.qcut(
        rfm["monetary"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]
    ).astype(int)
    rfm["segment"] = rfm.apply(segment, axis=1)
    rfm.to_csv(OUT / "rfm_customers.csv", index=False)

    summary = (
        rfm.groupby("segment")
        .agg(customers=("CustomerID", "count"), revenue=("monetary", "sum"),
             avg_recency_days=("recency_days", "mean"),
             avg_frequency=("frequency", "mean"),
             avg_monetary=("monetary", "mean"))
        .reset_index()
        .sort_values("revenue", ascending=False)
    )
    summary["customer_share_pct"] = (
        summary["customers"] / summary["customers"].sum() * 100).round(2)
    summary["revenue_share_pct"] = (
        summary["revenue"] / summary["revenue"].sum() * 100).round(2)
    summary = summary.round(2)
    summary.to_csv(OUT / "rfm_segment_summary.csv", index=False)

    print(f"Snapshot date: {snapshot.date()}")
    print(summary.to_string(index=False))
    (OUT / "rfm_summary.json").write_text(
        json.dumps({"snapshot_date": str(snapshot.date()),
                    "segments": summary.to_dict("records")}, indent=2))


if __name__ == "__main__":
    main()
