# Superstore Sales Analysis (SQL + Python)

SQL-driven analysis of four years of sales for a fictional US office-supplies retailer, using the public "Sample Superstore" dataset. The goal is to find where the business makes and loses money.

![Dashboard](dashboard/dashboard.png)

## Key findings

- **Discounts are the biggest profit leak.** Order lines with no discount earn a 29.5% margin and 1-20% discounts earn 11.9%. Lines discounted 21-40% lose 15.3% and lines discounted 41%+ lose 77.4%. The 41%+ group is about 9% of order lines.
- **Three sub-categories lose money overall:** Tables (-$17.7K), Bookcases (-$3.5K) and Supplies (-$1.2K). Tables lose money in the East (-$11.0K), South and Central regions.
- **Growth is real but uneven:** sales fell 2.8% in 2016, then grew 29.5% in 2017 and 20.4% in 2018, with a strong November/December seasonal peak each year.
- **Profit margin is about 12.5% overall** ($286K profit on $2.30M sales). Copiers, Phones and Accessories drive most profit.
- **Customer retention is high:** 71-81% of each year's customers had also bought in the prior year.
- **Sales are not concentrated in a few customers:** the top customer is about 1.1% of total sales.

## What's in this repo

| File | Purpose |
|---|---|
| `load_data.py` | Cleans the raw CSV (drops 806 empty rows and 1 duplicate, parses dates) and loads it into SQLite |
| `sql/queries.sql` | 11 business queries: KPIs, YoY growth (`LAG`), moving average (window frame), `RANK` / `ROW_NUMBER`, discount-band analysis (`CASE`), customer retention (self-join), shipping time |
| `make_dashboard.py` | Runs SQL against the database and draws the dashboard |
| `dashboard/dashboard.png` | Output dashboard |

## How to run

1. Download the dataset (`superstore.csv`) from [leonism/sample-superstore](https://github.com/leonism/sample-superstore/tree/master/data) and save it as `data/superstore.csv`. The data is not included in this repo.
2. `pip install -r requirements.txt`
3. `python load_data.py`
4. `python make_dashboard.py`
5. Run any query in `sql/queries.sql` against `data/superstore.db` (SQLite 3.25+ for window functions).

## Data notes

- 9,993 order lines, 5,009 orders and 793 customers from January 2015 to December 2018, after cleaning.
- The dataset is a fictional sample commonly used for BI practice, so the findings illustrate method and not a real business.
- Retention is calculated at the customer-year level and is not defined for 2015 (no earlier year).
- This is a descriptive analysis. It shows association (for example, heavy discounts coincide with losses) and does not prove that discounts cause the losses.
