"""Predict customer churn with scikit-learn.

Definition: features are built from purchases before 1 Sep 2011.
A customer is labelled "churned" if they make no purchase in the
following 90 days (1 Sep - 30 Nov 2011). This avoids leakage because
features never use information from the label window.
"""
import json
from pathlib import Path

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "cleaned_transactions.csv.gz"
OUT = ROOT / "outputs"
CUTOFF = pd.Timestamp("2011-09-01")
LABEL_END = CUTOFF + pd.Timedelta(days=90)


def main() -> None:
    df = pd.read_csv(CLEAN, parse_dates=["InvoiceDate"])
    history = df[df["InvoiceDate"] < CUTOFF]
    future_buyers = set(
        df[(df["InvoiceDate"] >= CUTOFF) & (df["InvoiceDate"] < LABEL_END)]
        ["CustomerID"].unique())

    feats = (
        history.groupby("CustomerID")
        .agg(recency_days=("InvoiceDate", lambda s: (CUTOFF - s.max()).days),
             frequency=("InvoiceNo", "nunique"),
             monetary=("Revenue", "sum"),
             avg_basket=("Revenue", "mean"),
             total_units=("Quantity", "sum"),
             unique_products=("StockCode", "nunique"),
             tenure_days=("InvoiceDate",
                          lambda s: (CUTOFF - s.min()).days),
             is_uk=("Country", lambda s: int(s.mode().iloc[0] == "United Kingdom")))
        .reset_index()
    )
    feats["avg_order_value"] = feats["monetary"] / feats["frequency"]
    feats["churned"] = (~feats["CustomerID"].isin(future_buyers)).astype(int)

    X = feats.drop(columns=["CustomerID", "churned"])
    y = feats["churned"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y)

    models = {
        "logistic_regression": make_pipeline(
            StandardScaler(), LogisticRegression(max_iter=1000)),
        "random_forest": RandomForestClassifier(
            n_estimators=300, random_state=42, n_jobs=-1),
    }
    results = {}
    for name, model in models.items():
        model.fit(X_train, y_train)
        proba = model.predict_proba(X_test)[:, 1]
        pred = (proba >= 0.5).astype(int)
        results[name] = {
            "accuracy": round(float(accuracy_score(y_test, pred)), 4),
            "roc_auc": round(float(roc_auc_score(y_test, proba)), 4),
        }

    rf = models["random_forest"]
    importance = pd.DataFrame({
        "feature": X.columns,
        "importance": rf.feature_importances_,
    }).sort_values("importance", ascending=False)
    importance.to_csv(OUT / "churn_feature_importance.csv", index=False)

    feats["churn_probability"] = rf.predict_proba(X)[:, 1]
    feats.sort_values("churn_probability", ascending=False).to_csv(
        OUT / "customer_churn_scores.csv", index=False)

    summary = {
        "cutoff": str(CUTOFF.date()),
        "label_window_days": 90,
        "customers_modelled": int(len(feats)),
        "churn_rate_pct": round(float(y.mean() * 100), 2),
        "models": results,
        "top_churn_drivers": importance.head(5).round(4).to_dict("records"),
    }
    (OUT / "churn_summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
