"""Clean the raw Superstore CSV and load it into a SQLite database."""
import sqlite3
import pandas as pd

RAW = "data/superstore.csv"
DB = "data/superstore.db"

df = pd.read_csv(RAW, encoding="latin-1")
print(f"raw rows: {len(df):,}")

# 1. Drop completely empty rows (806 rows have no values after Row ID)
df = df.dropna(subset=["Order ID", "Sales"])
print(f"after dropping empty rows: {len(df):,}")

# 2. Drop exact duplicate records (ignoring the Row ID counter)
before = len(df)
df = df.drop_duplicates(subset=[c for c in df.columns if c != "Row ID"])
print(f"duplicates removed: {before - len(df):,} -> {len(df):,} rows")

# 3. Types and tidy names
df["Order Date"] = pd.to_datetime(df["Order Date"], format="%m/%d/%Y")
df["Ship Date"] = pd.to_datetime(df["Ship Date"], format="%m/%d/%Y")
df["Postal Code"] = df["Postal Code"].astype("Int64").astype("string")
df.columns = [c.lower().replace(" ", "_").replace("-", "_") for c in df.columns]
df["order_date"] = df["order_date"].dt.strftime("%Y-%m-%d")
df["ship_date"] = df["ship_date"].dt.strftime("%Y-%m-%d")
df = df.drop(columns=["row_id", "country"])

with sqlite3.connect(DB) as con:
    df.to_sql("orders", con, if_exists="replace", index=False)
    con.execute("CREATE INDEX idx_orders_date ON orders(order_date)")
print(f"loaded {len(df):,} rows into {DB}")
