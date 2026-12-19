# Bluestock Mutual Fund Analysis – Data Dictionary

## 1. Project Overview

This document describes the cleaned datasets and SQLite database
created for the Bluestock Fintech Mutual Fund Analysis project.

The project uses 10 source CSV datasets, 10 staging tables, and
a six-table relational star schema.

## 2. Source Dataset Definitions

### 01_fund_master_cleaned.csv

- **Source:** `data/raw/01_fund_master.csv`
- **Cleaned file:** `data/processed/01_fund_master_cleaned.csv`

| Column | Data type | Business definition |
|---|---|---|
| `amfi_code` | INTEGER | Unique AMFI identifier for a mutual fund scheme. |
| `fund_house` | TEXT | Asset management company managing the fund. |
| `scheme_name` | TEXT | Name of the mutual fund scheme. |
| `category` | TEXT | Field representing category. |
| `sub_category` | TEXT | Field representing sub category. |
| `plan` | TEXT | Field representing plan. |
| `launch_date` | TEXT | Field representing launch date. |
| `benchmark` | TEXT | Field representing benchmark. |
| `expense_ratio_pct` | REAL | Annual expense ratio expressed as a percentage. |
| `exit_load_pct` | REAL | Field representing exit load pct. |
| `min_sip_amount` | INTEGER | Field representing min sip amount. |
| `min_lumpsum_amount` | INTEGER | Field representing min lumpsum amount. |
| `fund_manager` | TEXT | Field representing fund manager. |
| `risk_category` | TEXT | Field representing risk category. |
| `sebi_category_code` | TEXT | Field representing sebi category code. |

### 02_nav_history_cleaned.csv

- **Source:** `data/raw/02_nav_history.csv`
- **Cleaned file:** `data/processed/02_nav_history_cleaned.csv`

| Column | Data type | Business definition |
|---|---|---|
| `amfi_code` | INTEGER | Unique AMFI identifier for a mutual fund scheme. |
| `date` | TEXT | Date of the observation or record. |
| `nav` | REAL | Net Asset Value per mutual fund unit. |

### 03_aum_by_fund_house_cleaned.csv

- **Source:** `data/raw/03_aum_by_fund_house.csv`
- **Cleaned file:** `data/processed/03_aum_by_fund_house_cleaned.csv`

| Column | Data type | Business definition |
|---|---|---|
| `date` | TEXT | Date of the observation or record. |
| `fund_house` | TEXT | Asset management company managing the fund. |
| `aum_lakh_crore` | REAL | Assets Under Management expressed in lakh crore rupees. |
| `aum_crore` | INTEGER | Assets Under Management expressed in crore rupees. |
| `num_schemes` | INTEGER | Field representing num schemes. |

### 04_monthly_sip_inflows_cleaned.csv

- **Source:** `data/raw/04_monthly_sip_inflows.csv`
- **Cleaned file:** `data/processed/04_monthly_sip_inflows_cleaned.csv`

| Column | Data type | Business definition |
|---|---|---|
| `month` | TEXT | Field representing month. |
| `sip_inflow_crore` | INTEGER | Monthly Systematic Investment Plan inflow in crore rupees. |
| `active_sip_accounts_crore` | REAL | Field representing active sip accounts crore. |
| `new_sip_accounts_lakh` | REAL | Field representing new sip accounts lakh. |
| `sip_aum_lakh_crore` | REAL | Field representing sip aum lakh crore. |
| `yoy_growth_pct` | REAL | Year-over-year growth expressed as a percentage. |

### 05_category_inflows_cleaned.csv

- **Source:** `data/raw/05_category_inflows.csv`
- **Cleaned file:** `data/processed/05_category_inflows_cleaned.csv`

| Column | Data type | Business definition |
|---|---|---|
| `month` | TEXT | Field representing month. |
| `category` | TEXT | Field representing category. |
| `net_inflow_crore` | REAL | Field representing net inflow crore. |

### 06_industry_folio_count_cleaned.csv

- **Source:** `data/raw/06_industry_folio_count.csv`
- **Cleaned file:** `data/processed/06_industry_folio_count_cleaned.csv`

| Column | Data type | Business definition |
|---|---|---|
| `month` | TEXT | Field representing month. |
| `total_folios_crore` | REAL | Field representing total folios crore. |
| `equity_folios_crore` | REAL | Field representing equity folios crore. |
| `debt_folios_crore` | REAL | Field representing debt folios crore. |
| `hybrid_folios_crore` | REAL | Field representing hybrid folios crore. |
| `others_folios_crore` | REAL | Field representing others folios crore. |

### 07_scheme_performance_cleaned.csv

- **Source:** `data/raw/07_scheme_performance.csv`
- **Cleaned file:** `data/processed/07_scheme_performance_cleaned.csv`

| Column | Data type | Business definition |
|---|---|---|
| `amfi_code` | INTEGER | Unique AMFI identifier for a mutual fund scheme. |
| `scheme_name` | TEXT | Name of the mutual fund scheme. |
| `fund_house` | TEXT | Asset management company managing the fund. |
| `category` | TEXT | Field representing category. |
| `plan` | TEXT | Field representing plan. |
| `return_1yr_pct` | REAL | Fund return over one year, expressed as a percentage. |
| `return_3yr_pct` | REAL | Fund return over three years, expressed as a percentage. |
| `return_5yr_pct` | REAL | Fund return over five years, expressed as a percentage. |
| `benchmark_3yr_pct` | REAL | Benchmark return over three years. |
| `alpha` | REAL | Measure of return relative to benchmark-adjusted expected performance. |
| `beta` | REAL | Measure of fund sensitivity to market movements. |
| `sharpe_ratio` | REAL | Risk-adjusted return measured using total volatility. |
| `sortino_ratio` | REAL | Risk-adjusted return measured using downside volatility. |
| `std_dev_ann_pct` | REAL | Field representing std dev ann pct. |
| `max_drawdown_pct` | REAL | Maximum observed peak-to-trough decline. |
| `aum_crore` | INTEGER | Assets Under Management expressed in crore rupees. |
| `expense_ratio_pct` | REAL | Annual expense ratio expressed as a percentage. |
| `morningstar_rating` | INTEGER | Field representing morningstar rating. |
| `risk_grade` | TEXT | Risk classification assigned to the scheme. |
| `return_anomaly` | BOOLEAN | Boolean flag indicating a potentially anomalous return value. |

### 08_investor_transactions_cleaned.csv

- **Source:** `data/raw/08_investor_transactions.csv`
- **Cleaned file:** `data/processed/08_investor_transactions_cleaned.csv`

| Column | Data type | Business definition |
|---|---|---|
| `investor_id` | TEXT | Field representing investor id. |
| `transaction_date` | TEXT | Date on which the investor transaction occurred. |
| `amfi_code` | INTEGER | Unique AMFI identifier for a mutual fund scheme. |
| `transaction_type` | TEXT | Type of transaction: SIP, Lumpsum, or Redemption. |
| `amount_inr` | INTEGER | Transaction amount in Indian rupees. |
| `state` | TEXT | Indian state associated with the investor. |
| `city` | TEXT | City associated with the investor. |
| `city_tier` | TEXT | Field representing city tier. |
| `age_group` | TEXT | Field representing age group. |
| `gender` | TEXT | Field representing gender. |
| `annual_income_lakh` | REAL | Field representing annual income lakh. |
| `payment_mode` | TEXT | Field representing payment mode. |
| `kyc_status` | TEXT | Investor Know Your Customer verification status. |

### 09_portfolio_holdings_cleaned.csv

- **Source:** `data/raw/09_portfolio_holdings.csv`
- **Cleaned file:** `data/processed/09_portfolio_holdings_cleaned.csv`

| Column | Data type | Business definition |
|---|---|---|
| `amfi_code` | INTEGER | Unique AMFI identifier for a mutual fund scheme. |
| `stock_symbol` | TEXT | Field representing stock symbol. |
| `stock_name` | TEXT | Field representing stock name. |
| `sector` | TEXT | Field representing sector. |
| `weight_pct` | REAL | Portfolio holding weight expressed as a percentage. |
| `market_value_cr` | REAL | Market value of the portfolio holding in crore rupees. |
| `current_price_inr` | REAL | Field representing current price inr. |
| `portfolio_date` | TEXT | Field representing portfolio date. |

### 10_benchmark_indices_cleaned.csv

- **Source:** `data/raw/10_benchmark_indices.csv`
- **Cleaned file:** `data/processed/10_benchmark_indices_cleaned.csv`

| Column | Data type | Business definition |
|---|---|---|
| `date` | TEXT | Date of the observation or record. |
| `index_name` | TEXT | Field representing index name. |
| `close_value` | REAL | Closing value of a benchmark index. |

## 3. SQLite Star Schema

| Table | Description |
|---|---|
| `dim_fund` | Mutual fund scheme dimension. |
| `dim_date` | Calendar date dimension. |
| `fact_nav` | Daily scheme NAV observations. |
| `fact_transactions` | Investor transaction records. |
| `fact_performance` | Scheme performance and risk metrics. |
| `fact_aum` | Fund-house-level AUM observations. |

## 4. Staging Tables

Each cleaned CSV is also loaded into a staging table prefixed with `stg_`.
These tables preserve the cleaned source dataset structure for analysis.

## 5. Key Relationships

- `dim_fund.amfi_code` → `fact_nav.amfi_code`
- `dim_date.date_key` → `fact_nav.date_key`
- `dim_fund.amfi_code` → `fact_transactions.amfi_code`
- `dim_date.date_key` → `fact_transactions.date_key`
- `dim_fund.amfi_code` → `fact_performance.amfi_code`
- `dim_date.date_key` → `fact_aum.date_key`

## 6. Data Quality Notes

- NAV values are validated to be greater than zero.
- Duplicate records are removed during cleaning.
- Transaction amounts must be greater than zero.
- Transaction types are standardized to SIP, Lumpsum, and Redemption.
- Scheme expense ratios are validated against the 0.1%–2.5% range.
- Potential return anomalies are flagged rather than silently deleted.
- Missing 2022 SIP year-over-year growth values are preserved as NULL.
- Negative category net inflows are preserved because they represent valid outflows.

## 7. Database File

`bluestock_mf.db` – SQLite database containing the staging tables and star schema.

## 8. SQL Analysis

`queries.sql` contains 10 analytical queries used for mutual fund analysis.