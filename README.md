# E-commerce Sales & Customer Churn Analysis

**SQL · Python (Pandas, Scikit-learn) · Power BI (DAX) · Excel**

An end-to-end data analysis project on 541,909 raw e-commerce transactions:
data cleaning, sales trend analysis, RFM customer segmentation, and a
machine-learning churn model — with SQL queries and a Power BI dashboard
design (DAX measures included) for business reporting.

---

## Business problem

An online retailer selling giftware across 37 countries wants to know:

1. How is revenue trending, and which products and markets drive it?
2. Which customers are most valuable, and which are slipping away?
3. Can we predict which customers will stop buying, so marketing can
   target retention offers before they churn?

## Dataset

[UCI Online Retail dataset](https://archive.ics.uci.edu/dataset/352/online+retail)
— transactions from a UK-based online retailer, 1 Dec 2010 – 9 Dec 2011.
The raw file is **not** committed to this repo; `python/download_data.py`
fetches it from UCI. A 1,000-row cleaned sample is in
`outputs/cleaned_sample.csv`.

**Cleaning** (`python/01_cleaning.py`): removed duplicates, rows with no
CustomerID, cancelled invoices, and non-positive quantity/price rows —
541,909 raw rows → **392,692 clean transactions**.

## Key findings (from the analysis)

| Metric | Result |
|---|---|
| Total revenue | **£8,887,209** |
| Period | 1 Dec 2010 – 9 Dec 2011 |
| Orders | 18,532 |
| Customers | 4,338 across 37 countries |
| Average order value | £479.56 |
| Repeat customer rate | **65.6%** of customers ordered more than once |
| Repeat customers' revenue share | **93.1%** of total revenue |
| Top market | United Kingdom — 82.0% of revenue |
| Best month | Nov 2011 — £1,156,206 (pre-Christmas peak) |

- **Seasonality is strong:** revenue climbs from £644k in Aug 2011 to
  £1.04M in Oct and £1.16M in Nov, so stock and marketing should ramp
  up from September.
- **Top product by revenue** is "PAPER CRAFT, LITTLE BIRDIE" (£168,470),
  but that came from a single wholesale order; the strongest regular
  seller is the **Regency Cakestand 3 Tier** (£142,265 across 1,703 orders).
- **Retention is the business:** repeat customers are 65.6% of the base
  but generate 93.1% of revenue — losing them costs far more than
  acquiring new ones saves.

### RFM segmentation (`python/03_rfm_segmentation.py`)

| Segment | Customers | Customer share | Revenue share |
|---|---:|---:|---:|
| Champions | 1,121 | 25.8% | **65.9%** |
| Loyal Customers | 821 | 18.9% | 15.5% |
| At Risk | 661 | 15.2% | 9.3% |
| Lost / Hibernating | 1,074 | 24.8% | 5.9% |
| Needs Attention | 351 | 8.1% | 1.8% |
| New / Promising | 310 | 7.2% | 1.6% |

Champions average 10.1 orders and £5,226 lifetime spend. The 661
**At Risk** customers (£823,912 historical revenue, last purchase
~151 days ago on average) are the highest-value win-back target.

### Churn model (`python/04_churn_model.py`)

Features from purchases before 1 Sep 2011 predict whether a customer
buys again in the next 90 days (no leakage — features never use the
label window). 3,317 customers modelled; observed churn rate 43.8%.

| Model | Accuracy | ROC-AUC |
|---|---:|---:|
| Logistic Regression | **0.670** | **0.734** |
| Random Forest | 0.625 | 0.702 |

Strongest churn drivers: total units bought, lifetime spend, and
recency — customers who buy less, spend less, and haven't ordered
recently are the most likely to churn. Per-customer churn scores are
saved to `outputs/customer_churn_scores.csv` for CRM targeting.

## Dashboard preview

![Monthly revenue trend](images/monthly_revenue_trend.png)

![Top products](images/top_products.png)

![RFM segments](images/rfm_segments.png)

![Churn drivers](images/churn_drivers.png)

The native Power BI version — star-schema data model, DAX measures
(Total Revenue, AOV, Repeat Customer Rate, Revenue at Risk, …) and
report-page layout — is documented in
[`powerbi/DAX_measures.md`](powerbi/DAX_measures.md).

## SQL analysis

[`sql/analysis_queries.sql`](sql/analysis_queries.sql) contains the table
DDL plus MySQL/PostgreSQL queries for monthly revenue, top products,
revenue by country, repeat customer rate, RFM inputs, cohort retention,
and at-risk customer lists.

## How to run

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python python/download_data.py        # fetch dataset from UCI into data/
python python/01_cleaning.py          # clean -> data/cleaned_transactions.csv.gz
python python/02_eda.py               # sales EDA -> outputs/
python python/03_rfm_segmentation.py  # RFM segments -> outputs/
python python/04_churn_model.py       # churn model -> outputs/
python python/05_charts.py            # charts -> images/
```

## Project structure

```
├── python/     # download, cleaning, EDA, RFM, churn model, charts
├── sql/        # schema DDL + analysis queries (MySQL/PostgreSQL)
├── powerbi/    # DAX measures + data model for the dashboard
├── images/     # dashboard preview charts
├── outputs/    # CSV/JSON results (summaries, segments, churn scores)
├── data/       # downloaded dataset (gitignored)
├── requirements.txt
└── README.md
```

## Skills demonstrated

- **Python:** Pandas data cleaning (deduplication, cancellations, missing
  IDs), EDA, RFM segmentation, Scikit-learn classification with
  leakage-safe train/label windows, Matplotlib reporting charts
- **SQL:** aggregation, window functions, CTEs, cohort analysis,
  repeat-rate and at-risk customer queries
- **Power BI:** star-schema modelling, DAX measures (MoM %, repeat rate,
  revenue at risk), dashboard design
- **Business analysis:** seasonality, customer lifetime value, retention
  economics, win-back targeting recommendations
