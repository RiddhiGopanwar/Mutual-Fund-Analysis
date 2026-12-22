from pathlib import Path
import pandas as pd
import sqlite3

BASE = Path(__file__).resolve().parent.parent
PROCESSED = BASE / "data" / "processed"
DB = BASE / "data" / "db" / "bluestock_mf.db"

definitions = {
    "amfi_code": "Unique AMFI identifier for a mutual fund scheme.",
    "fund_house": "Asset management company managing the fund.",
    "scheme_name": "Name of the mutual fund scheme.",
    "date": "Date of the observation or record.",
    "transaction_date": "Date on which the investor transaction occurred.",
    "transaction_type": "Type of transaction: SIP, Lumpsum, or Redemption.",
    "amount_inr": "Transaction amount in Indian rupees.",
    "nav": "Net Asset Value per mutual fund unit.",
    "aum_crore": "Assets Under Management expressed in crore rupees.",
    "aum_lakh_crore": "Assets Under Management expressed in lakh crore rupees.",
    "expense_ratio_pct": "Annual expense ratio expressed as a percentage.",
    "return_1yr_pct": "Fund return over one year, expressed as a percentage.",
    "return_3yr_pct": "Fund return over three years, expressed as a percentage.",
    "return_5yr_pct": "Fund return over five years, expressed as a percentage.",
    "benchmark_3yr_pct": "Benchmark return over three years.",
    "alpha": "Measure of return relative to benchmark-adjusted expected performance.",
    "beta": "Measure of fund sensitivity to market movements.",
    "sharpe_ratio": "Risk-adjusted return measured using total volatility.",
    "sortino_ratio": "Risk-adjusted return measured using downside volatility.",
    "max_drawdown_pct": "Maximum observed peak-to-trough decline.",
    "risk_grade": "Risk classification assigned to the scheme.",
    "kyc_status": "Investor Know Your Customer verification status.",
    "state": "Indian state associated with the investor.",
    "city": "City associated with the investor.",
    "weight_pct": "Portfolio holding weight expressed as a percentage.",
    "market_value_cr": "Market value of the portfolio holding in crore rupees.",
    "close_value": "Closing value of a benchmark index.",
    "sip_inflow_crore": "Monthly Systematic Investment Plan inflow in crore rupees.",
    "yoy_growth_pct": "Year-over-year growth expressed as a percentage.",
    "return_anomaly": "Boolean flag indicating a potentially anomalous return value."
}

type_map = {
    "object": "TEXT",
    "string": "TEXT",
    "int64": "INTEGER",
    "Int64": "INTEGER",
    "float64": "REAL",
    "bool": "BOOLEAN",
    "datetime64[ns]": "DATE"
}

files = sorted(PROCESSED.glob("*_cleaned.csv"))

lines = [
    "# Bluestock Mutual Fund Analysis – Data Dictionary",
    "",
    "## 1. Project Overview",
    "",
    "This document describes the cleaned datasets and SQLite database",
    "created for the Bluestock Fintech Mutual Fund Analysis project.",
    "",
    "The project uses 10 source CSV datasets, 10 staging tables, and",
    "a six-table relational star schema.",
    "",
    "## 2. Source Dataset Definitions",
    ""
]

for file in files:
    df = pd.read_csv(file, nrows=5)
    lines.extend([
        f"### {file.name}",
        "",
        f"- **Source:** `data/raw/{file.name.replace('_cleaned', '')}`",
        f"- **Cleaned file:** `data/processed/{file.name}`",
        "",
        "| Column | Data type | Business definition |",
        "|---|---|---|"
    ])

    for column, dtype in df.dtypes.items():
        sql_type = type_map.get(str(dtype), "TEXT")
        definition = definitions.get(
            column,
            f"Field representing {column.replace('_', ' ')}."
        )
        lines.append(f"| `{column}` | {sql_type} | {definition} |")

    lines.append("")

lines.extend([
    "## 3. SQLite Star Schema",
    "",
    "| Table | Description |",
    "|---|---|",
    "| `dim_fund` | Mutual fund scheme dimension. |",
    "| `dim_date` | Calendar date dimension. |",
    "| `fact_nav` | Daily scheme NAV observations. |",
    "| `fact_transactions` | Investor transaction records. |",
    "| `fact_performance` | Scheme performance and risk metrics. |",
    "| `fact_aum` | Fund-house-level AUM observations. |",
    "",
    "## 4. Staging Tables",
    "",
    "Each cleaned CSV is also loaded into a staging table prefixed with `stg_`.",
    "These tables preserve the cleaned source dataset structure for analysis.",
    "",
    "## 5. Key Relationships",
    "",
    "- `dim_fund.amfi_code` ? `fact_nav.amfi_code`",
    "- `dim_date.date_key` ? `fact_nav.date_key`",
    "- `dim_fund.amfi_code` ? `fact_transactions.amfi_code`",
    "- `dim_date.date_key` ? `fact_transactions.date_key`",
    "- `dim_fund.amfi_code` ? `fact_performance.amfi_code`",
    "- `dim_date.date_key` ? `fact_aum.date_key`",
    "",
    "## 6. Data Quality Notes",
    "",
    "- NAV values are validated to be greater than zero.",
    "- Duplicate records are removed during cleaning.",
    "- Transaction amounts must be greater than zero.",
    "- Transaction types are standardized to SIP, Lumpsum, and Redemption.",
    "- Scheme expense ratios are validated against the 0.1%–2.5% range.",
    "- Potential return anomalies are flagged rather than silently deleted.",
    "- Missing 2022 SIP year-over-year growth values are preserved as NULL.",
    "- Negative category net inflows are preserved because they represent valid outflows.",
    "",
    "## 7. Database File",
    "",
    "`bluestock_mf.db` – SQLite database containing the staging tables and star schema.",
    "",
    "## 8. SQL Analysis",
    "",
    "`queries.sql` contains 10 analytical queries used for mutual fund analysis."
])

output = BASE / "data_dictionary.md"
output.write_text("\n".join(lines), encoding="utf-8")

print("DATA DICTIONARY CREATED")
print(f"File: {output}")
print(f"Source datasets documented: {len(files)}")

with sqlite3.connect(DB) as connection:
    tables = pd.read_sql_query(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name",
        connection
    )

print(f"Database tables detected: {len(tables)}")
print(tables.to_string(index=False))


