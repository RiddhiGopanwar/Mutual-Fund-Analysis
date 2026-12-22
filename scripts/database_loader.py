import sqlite3
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, event

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
DB_PATH = BASE_DIR / "data" / "db" / "bluestock_mf.db"
SCHEMA_PATH = BASE_DIR / "sql" / "schema.sql"

# Connect using SQLAlchemy
engine = create_engine(f"sqlite:///{DB_PATH}")

# Enable foreign-key checks on every SQLite connection
@event.listens_for(engine, "connect")
def enable_foreign_keys(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()

# Read all cleaned datasets
files = {
    "fund_master": "01_fund_master_cleaned.csv",
    "nav_history": "02_nav_history_cleaned.csv",
    "aum_by_fund_house": "03_aum_by_fund_house_cleaned.csv",
    "monthly_sip_inflows": "04_monthly_sip_inflows_cleaned.csv",
    "category_inflows": "05_category_inflows_cleaned.csv",
    "industry_folio_count": "06_industry_folio_count_cleaned.csv",
    "scheme_performance": "07_scheme_performance_cleaned.csv",
    "investor_transactions": "08_investor_transactions_cleaned.csv",
    "portfolio_holdings": "09_portfolio_holdings_cleaned.csv",
    "benchmark_indices": "10_benchmark_indices_cleaned.csv",
}

data = {}

for name, filename in files.items():
    path = PROCESSED_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Missing cleaned dataset: {path}")
    data[name] = pd.read_csv(path)
    print(f"Loaded {filename}: {len(data[name]):,} rows")

# Create the six star-schema tables
if not SCHEMA_PATH.exists():
    raise FileNotFoundError("schema.sql not found")

with sqlite3.connect(DB_PATH) as connection:
    connection.execute("PRAGMA foreign_keys=ON")
    connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))

# Load all 10 cleaned datasets into staging tables
with engine.begin() as connection:
    for name, df in data.items():
        table_name = f"stg_{name}"
        df.to_sql(table_name, connection, if_exists="replace", index=False)
        print(f"Staging table created: {table_name} ({len(df):,} rows)")

# Clear existing star-schema records in foreign-key-safe order.
# Staging tables are preserved.
with engine.begin() as connection:
    for table in [
        "fact_aum",
        "fact_performance",
        "fact_transactions",
        "fact_nav",
        "dim_date",
        "dim_fund",
    ]:
        connection.exec_driver_sql(f"DELETE FROM {table}")
        print(f"Cleared existing records: {table}")

# Populate fund dimension
fund = data["fund_master"].copy()
fund.to_sql("dim_fund", engine, if_exists="append", index=False)

# Collect dates used by the fact tables and supporting datasets
date_columns = {
    "nav_history": "date",
    "investor_transactions": "transaction_date",
    "aum_by_fund_house": "date",
    "monthly_sip_inflows": "month",
    "category_inflows": "month",
    "industry_folio_count": "month",
    "portfolio_holdings": "portfolio_date",
    "benchmark_indices": "date",
}

all_dates = set()

for dataset_name, column in date_columns.items():
    dates = pd.to_datetime(data[dataset_name][column], errors="coerce")
    all_dates.update(dates.dropna().dt.normalize().tolist())

date_dimension = pd.DataFrame({"full_date": sorted(all_dates)})
date_dimension["date_key"] = date_dimension["full_date"].dt.strftime("%Y%m%d").astype(int)
date_dimension["year"] = date_dimension["full_date"].dt.year
date_dimension["quarter"] = date_dimension["full_date"].dt.quarter
date_dimension["month"] = date_dimension["full_date"].dt.month
date_dimension["month_name"] = date_dimension["full_date"].dt.month_name()
date_dimension["day"] = date_dimension["full_date"].dt.day
date_dimension["day_of_week"] = date_dimension["full_date"].dt.day_name()
date_dimension["full_date"] = date_dimension["full_date"].dt.strftime("%Y-%m-%d")

date_dimension = date_dimension[
    ["date_key", "full_date", "year", "quarter", "month",
     "month_name", "day", "day_of_week"]
]
date_dimension.to_sql("dim_date", engine, if_exists="append", index=False)
print(f"Date dimension loaded: {len(date_dimension):,} rows")

# Populate NAV fact table
nav = data["nav_history"].copy()
nav["date_key"] = pd.to_datetime(nav["date"]).dt.strftime("%Y%m%d").astype(int)
nav[["amfi_code", "date_key", "nav"]].to_sql(
    "fact_nav", engine, if_exists="append", index=False
)

# Populate transactions fact table
transactions = data["investor_transactions"].copy()
transactions["date_key"] = (
    pd.to_datetime(transactions["transaction_date"]).dt.strftime("%Y%m%d").astype(int)
)
transaction_columns = [
    "investor_id", "date_key", "amfi_code", "transaction_type", "amount_inr",
    "state", "city", "city_tier", "age_group", "gender",
    "annual_income_lakh", "payment_mode", "kyc_status"
]
transactions[transaction_columns].to_sql(
    "fact_transactions", engine, if_exists="append", index=False
)

# Populate performance fact table
performance_columns = [
    "amfi_code", "return_1yr_pct", "return_3yr_pct", "return_5yr_pct",
    "benchmark_3yr_pct", "alpha", "beta", "sharpe_ratio", "sortino_ratio",
    "std_dev_ann_pct", "max_drawdown_pct", "aum_crore",
    "expense_ratio_pct", "morningstar_rating", "risk_grade", "return_anomaly"
]
performance = data["scheme_performance"].copy()
performance[performance_columns].to_sql(
    "fact_performance", engine, if_exists="append", index=False
)

# Populate AUM fact table
aum = data["aum_by_fund_house"].copy()
aum["date_key"] = pd.to_datetime(aum["date"]).dt.strftime("%Y%m%d").astype(int)
aum_columns = [
    "fund_house", "date_key", "aum_lakh_crore", "aum_crore", "num_schemes"
]
aum[aum_columns].to_sql("fact_aum", engine, if_exists="append", index=False)

# Verify staging-table row counts against cleaned CSV files
print("\nSTAGING TABLE ROW COUNT VERIFICATION")
with engine.connect() as connection:
    for name, df in data.items():
        table_name = f"stg_{name}"
        actual = connection.exec_driver_sql(
            f"SELECT COUNT(*) FROM {table_name}"
        ).scalar_one()
        status = "PASS" if actual == len(df) else "FAIL"
        print(f"{table_name}: CSV={len(df):,}, DB={actual:,} [{status}]")

# Verify star-schema row counts
print("\nSTAR SCHEMA ROW COUNT VERIFICATION")
star_tables = {
    "dim_fund": len(fund),
    "dim_date": len(date_dimension),
    "fact_nav": len(nav),
    "fact_transactions": len(transactions),
    "fact_performance": len(performance),
    "fact_aum": len(aum),
}

with engine.connect() as connection:
    for table_name, expected in star_tables.items():
        actual = connection.exec_driver_sql(
            f"SELECT COUNT(*) FROM {table_name}"
        ).scalar_one()
        status = "PASS" if actual == expected else "FAIL"
        print(f"{table_name}: Expected={expected:,}, Actual={actual:,} [{status}]")

print("\nDATABASE LOADING COMPLETED.")
print(f"Database location: {DB_PATH}")


