"""Exploratory analysis: revenue trends, products, countries, repeat rate."""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "cleaned_transactions.csv.gz"
OUT = ROOT / "outputs"


def main() -> None:
    df = pd.read_csv(CLEAN, parse_dates=["InvoiceDate"])
    OUT.mkdir(parents=True, exist_ok=True)

    monthly = (
        df.assign(Month=df["InvoiceDate"].dt.to_period("M").dt.to_timestamp())
        .groupby("Month")
        .agg(revenue=("Revenue", "sum"), orders=("InvoiceNo", "nunique"),
             customers=("CustomerID", "nunique"), units=("Quantity", "sum"))
        .reset_index()
    )
    monthly["avg_order_value"] = monthly["revenue"] / monthly["orders"]
    monthly.to_csv(OUT / "monthly_revenue.csv", index=False)

    top_products = (
        df.groupby(["StockCode", "Description"])
        .agg(revenue=("Revenue", "sum"), units=("Quantity", "sum"),
             orders=("InvoiceNo", "nunique"))
        .reset_index()
        .sort_values("revenue", ascending=False)
        .head(20)
    )
    top_products.to_csv(OUT / "top_products.csv", index=False)

    by_country = (
        df.groupby("Country")
        .agg(revenue=("Revenue", "sum"), orders=("InvoiceNo", "nunique"),
             customers=("CustomerID", "nunique"))
        .reset_index()
        .sort_values("revenue", ascending=False)
    )
    by_country["revenue_share_pct"] = (
        by_country["revenue"] / by_country["revenue"].sum() * 100
    ).round(2)
    by_country.to_csv(OUT / "revenue_by_country.csv", index=False)

    orders_per_customer = df.groupby("CustomerID")["InvoiceNo"].nunique()
    repeat_customers = int((orders_per_customer > 1).sum())
    total_customers = int(orders_per_customer.shape[0])
    repeat_revenue = df[df["CustomerID"].isin(
        orders_per_customer[orders_per_customer > 1].index)]["Revenue"].sum()

    summary = {
        "total_revenue_gbp": round(float(df["Revenue"].sum()), 2),
        "period": f"{df['InvoiceDate'].min().date()} to {df['InvoiceDate'].max().date()}",
        "transactions": int(len(df)),
        "orders": int(df["InvoiceNo"].nunique()),
        "customers": total_customers,
        "countries": int(df["Country"].nunique()),
        "avg_order_value_gbp": round(
            float(df.groupby("InvoiceNo")["Revenue"].sum().mean()), 2),
        "repeat_customers": repeat_customers,
        "repeat_customer_rate_pct": round(repeat_customers / total_customers * 100, 2),
        "repeat_customer_revenue_share_pct": round(
            float(repeat_revenue / df["Revenue"].sum() * 100), 2),
        "top_product": top_products.iloc[0]["Description"],
        "top_product_revenue_gbp": round(float(top_products.iloc[0]["revenue"]), 2),
        "top_country": by_country.iloc[0]["Country"],
        "top_country_revenue_share_pct": float(by_country.iloc[0]["revenue_share_pct"]),
        "best_month": str(monthly.loc[monthly["revenue"].idxmax(), "Month"].date()),
        "best_month_revenue_gbp": round(float(monthly["revenue"].max()), 2),
    }
    (OUT / "eda_summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
