"""Generate clean dashboard-preview charts with matplotlib."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
IMG = ROOT / "images"
NAVY, TEAL, AMBER, GREY = "#1f3864", "#2a9d8f", "#e9c46a", "#8d99ae"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#cccccc",
                     "axes.grid": True, "grid.color": "#eeeeee",
                     "figure.facecolor": "white"})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(IMG / name, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(name)


def main() -> None:
    IMG.mkdir(parents=True, exist_ok=True)

    monthly = pd.read_csv(OUT / "monthly_revenue.csv", parse_dates=["Month"])
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(monthly["Month"], monthly["revenue"] / 1000, color=NAVY, lw=2.5,
            marker="o", ms=4)
    ax.fill_between(monthly["Month"], monthly["revenue"] / 1000,
                    color=TEAL, alpha=0.15)
    ax.set_title("Monthly Revenue (£000s)", fontsize=13, weight="bold", color=NAVY)
    ax.set_ylabel("Revenue (£000s)")
    fig.autofmt_xdate(rotation=35)
    save(fig, "monthly_revenue_trend.png")

    top = pd.read_csv(OUT / "top_products.csv").head(10).iloc[::-1]
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.barh(top["Description"].str.title(), top["revenue"] / 1000, color=TEAL)
    ax.set_title("Top 10 Products by Revenue (£000s)", fontsize=13,
                 weight="bold", color=NAVY)
    ax.set_xlabel("Revenue (£000s)")
    save(fig, "top_products.png")

    seg = pd.read_csv(OUT / "rfm_segment_summary.csv").sort_values("customers")
    fig, ax1 = plt.subplots(figsize=(10, 5))
    bars = ax1.barh(seg["segment"], seg["customers"], color=NAVY, alpha=0.85,
                    label="Customers")
    ax1.set_xlabel("Customers")
    ax2 = ax1.twiny()
    ax2.scatter(seg["revenue_share_pct"], seg["segment"], color=AMBER,
                s=110, zorder=5, edgecolor=NAVY, label="Revenue share %")
    ax2.set_xlabel("Revenue share (%)")
    ax1.set_title("RFM Segments: Customers vs Revenue Share", fontsize=13,
                  weight="bold", color=NAVY)
    for bar, pct in zip(bars, seg["revenue_share_pct"]):
        ax1.text(bar.get_width() + 30, bar.get_y() + bar.get_height() / 2,
                 f"{pct:.1f}% rev", va="center", fontsize=9, color=GREY)
    save(fig, "rfm_segments.png")

    imp = pd.read_csv(OUT / "churn_feature_importance.csv").head(8).iloc[::-1]
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.barh(imp["feature"].str.replace("_", " ").str.title(),
            imp["importance"], color=AMBER, edgecolor=NAVY)
    ax.set_title("Churn Model — Feature Importance (Random Forest)",
                 fontsize=13, weight="bold", color=NAVY)
    ax.set_xlabel("Importance")
    ax.xaxis.set_major_formatter(mticker.PercentFormatter(1.0))
    save(fig, "churn_drivers.png")


if __name__ == "__main__":
    main()
