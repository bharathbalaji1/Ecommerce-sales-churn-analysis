"""Clean the raw Online Retail transactions and save a tidy dataset.

Cleaning rules
--------------
- Parse InvoiceDate to datetime.
- Drop rows with no CustomerID (cannot attribute revenue to a customer).
- Drop cancelled invoices (InvoiceNo starting with 'C').
- Drop non-positive Quantity or UnitPrice (returns / adjustments / free items).
- Drop exact duplicate rows.
- Add Revenue = Quantity * UnitPrice.
"""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "Online Retail.xlsx"
CLEAN = ROOT / "data" / "cleaned_transactions.csv.gz"
SAMPLE = ROOT / "outputs" / "cleaned_sample.csv"
REPORT = ROOT / "outputs" / "cleaning_report.json"


def main() -> None:
    df = pd.read_excel(RAW)
    report = {"raw_rows": int(len(df))}

    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    df["InvoiceNo"] = df["InvoiceNo"].astype(str)

    df = df.drop_duplicates()
    report["after_dedup"] = int(len(df))

    df = df[df["CustomerID"].notna()]
    report["after_dropping_missing_customer"] = int(len(df))

    df = df[~df["InvoiceNo"].str.startswith("C")]
    report["after_dropping_cancellations"] = int(len(df))

    df = df[(df["Quantity"] > 0) & (df["UnitPrice"] > 0)]
    report["after_dropping_non_positive"] = int(len(df))

    df["CustomerID"] = df["CustomerID"].astype(int)
    df["Description"] = df["Description"].fillna("Unknown").str.strip()
    df["Revenue"] = df["Quantity"] * df["UnitPrice"]
    df = df.sort_values("InvoiceDate").reset_index(drop=True)

    report.update(
        {
            "clean_rows": int(len(df)),
            "rows_removed": int(report["raw_rows"] - len(df)),
            "period_start": str(df["InvoiceDate"].min().date()),
            "period_end": str(df["InvoiceDate"].max().date()),
            "customers": int(df["CustomerID"].nunique()),
            "invoices": int(df["InvoiceNo"].nunique()),
            "countries": int(df["Country"].nunique()),
            "total_revenue_gbp": round(float(df["Revenue"].sum()), 2),
        }
    )

    CLEAN.parent.mkdir(parents=True, exist_ok=True)
    SAMPLE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN, index=False, compression="gzip")
    df.head(1000).to_csv(SAMPLE, index=False)
    REPORT.write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
