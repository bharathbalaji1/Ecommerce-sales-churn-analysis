# Power BI Dashboard — Data Model & DAX Measures

The preview images in `../images/` show the intended dashboard. This file
contains everything needed to recreate it natively in Power BI Desktop.

## Data model (star schema)

| Table | Grain | Key columns |
|---|---|---|
| `FactTransactions` | one row per invoice line | InvoiceNo, StockCode, CustomerID, InvoiceDate, Quantity, UnitPrice, Revenue |
| `DimCustomer` | one row per customer | CustomerID, Country, Segment (from `outputs/rfm_customers.csv`), ChurnProbability (from `outputs/customer_churn_scores.csv`) |
| `DimProduct` | one row per stock code | StockCode, Description |
| `DimDate` | one row per day | Date, Month, MonthName, Year, Quarter |

Relationships: `FactTransactions[CustomerID] → DimCustomer[CustomerID]`,
`FactTransactions[StockCode] → DimProduct[StockCode]`,
`FactTransactions[InvoiceDate] → DimDate[Date]` (all single-direction).

Load `data/cleaned_transactions.csv.gz` (produced by `python/01_cleaning.py`)
as `FactTransactions`, and join the RFM/churn outputs into `DimCustomer`.

## DAX measures

```dax
Total Revenue = SUM ( FactTransactions[Revenue] )

Total Orders = DISTINCTCOUNT ( FactTransactions[InvoiceNo] )

Total Customers = DISTINCTCOUNT ( FactTransactions[CustomerID] )

Avg Order Value = DIVIDE ( [Total Revenue], [Total Orders] )

Units Sold = SUM ( FactTransactions[Quantity] )

Revenue MoM % =
VAR CurrentMonth = [Total Revenue]
VAR PreviousMonth =
    CALCULATE ( [Total Revenue], DATEADD ( DimDate[Date], -1, MONTH ) )
RETURN
    DIVIDE ( CurrentMonth - PreviousMonth, PreviousMonth )

Repeat Customers =
COUNTROWS (
    FILTER (
        VALUES ( FactTransactions[CustomerID] ),
        CALCULATE ( DISTINCTCOUNT ( FactTransactions[InvoiceNo] ) ) > 1
    )
)

Repeat Customer Rate % = DIVIDE ( [Repeat Customers], [Total Customers] )

Champions Revenue =
CALCULATE ( [Total Revenue], DimCustomer[Segment] = "Champions" )

Champions Revenue Share % = DIVIDE ( [Champions Revenue], [Total Revenue] )

At-Risk Customers =
CALCULATE ( [Total Customers], DimCustomer[Segment] = "At Risk" )

High Churn Risk Customers =
CALCULATE (
    [Total Customers],
    FILTER ( DimCustomer, DimCustomer[ChurnProbability] >= 0.7 )
)

Revenue at Risk =
CALCULATE (
    [Total Revenue],
    FILTER ( DimCustomer, DimCustomer[ChurnProbability] >= 0.7 )
)
```

## Suggested report pages

1. **Sales Overview** — KPI cards (Total Revenue, Orders, Customers, AOV),
   monthly revenue line chart, revenue by country bar chart, MoM % trend.
2. **Product Performance** — top 10 products by revenue, units vs revenue
   scatter, product table with revenue share.
3. **Customer Segments** — RFM segment bar chart (customers + revenue share),
   segment table with avg recency/frequency/monetary, repeat rate KPI.
4. **Churn Risk** — high-risk customer count and revenue at risk, churn
   probability distribution, table of top at-risk customers for CRM action.

Slicers on every page: Month, Country, Segment.
