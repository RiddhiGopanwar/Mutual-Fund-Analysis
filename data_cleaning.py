import pandas as pd
import os

os.makedirs("data/processed", exist_ok=True)

# 1. Clean NAV History
print("\nCleaning NAV History...")

nav_df = pd.read_csv("data/raw/02_nav_history.csv")

nav_df["date"] = pd.to_datetime(nav_df["date"], errors="coerce")
nav_df["nav"] = pd.to_numeric(nav_df["nav"], errors="coerce")

nav_df = nav_df.dropna(subset=["amfi_code", "date", "nav"])
nav_df = nav_df.sort_values(["amfi_code", "date"])

nav_df = nav_df.drop_duplicates(
    subset=["amfi_code", "date"],
    keep="last"
)

nav_df = nav_df[nav_df["nav"] > 0]

nav_df["nav"] = nav_df.groupby("amfi_code")["nav"].ffill()

nav_df.to_csv("data/processed/02_nav_history_cleaned.csv", index=False)

print("NAV History cleaned successfully.")
print("Rows:", len(nav_df))
print("Saved: data/processed/02_nav_history_cleaned.csv")
print("\nDAY 2 NAV CLEANING COMPLETED")

# ============================================================
# 2. CLEAN INVESTOR TRANSACTIONS
# ============================================================

print("\nCleaning Investor Transactions...")

transactions_df = pd.read_csv("data/raw/08_investor_transactions.csv")

# Standardize transaction types
transactions_df["transaction_type"] = (
    transactions_df["transaction_type"]
    .astype("string")
    .str.strip()
    .str.lower()
    .map({
        "sip": "SIP",
        "lumpsum": "Lumpsum",
        "redemption": "Redemption"
    })
)

# Standardize and validate amounts
transactions_df["amount_inr"] = pd.to_numeric(
    transactions_df["amount_inr"], errors="coerce"
)

# Parse transaction dates
transactions_df["transaction_date"] = pd.to_datetime(
    transactions_df["transaction_date"], errors="coerce"
)

# Standardize KYC status
transactions_df["kyc_status"] = (
    transactions_df["kyc_status"].astype("string").str.strip().str.title()
)

# Keep valid transaction records
transactions_df = transactions_df.dropna(
    subset=["transaction_date", "transaction_type", "amount_inr", "kyc_status"]
)

transactions_df = transactions_df[
    (transactions_df["amount_inr"] > 0) &
    (transactions_df["kyc_status"].isin(["Verified", "Pending"]))
]

# Remove duplicate transactions
transactions_df = transactions_df.drop_duplicates()

# Sort by transaction date
transactions_df = transactions_df.sort_values("transaction_date")

# Save cleaned data
transactions_df.to_csv(
    "data/processed/08_investor_transactions_cleaned.csv",
    index=False
)

print("Investor Transactions cleaned successfully.")
print("Rows:", len(transactions_df))
print("\nTransaction types:")
print(transactions_df["transaction_type"].value_counts())
print("\nKYC statuses:")
print(transactions_df["kyc_status"].value_counts())
print("Saved: data/processed/08_investor_transactions_cleaned.csv")


# ============================================================
# 3. CLEAN SCHEME PERFORMANCE
# ============================================================

print("\nCleaning Scheme Performance...")

performance_df = pd.read_csv("data/raw/07_scheme_performance.csv")

return_columns = [
    "return_1yr_pct",
    "return_3yr_pct",
    "return_5yr_pct",
    "benchmark_3yr_pct"
]

# Convert return columns to numeric
for col in return_columns:
    performance_df[col] = pd.to_numeric(
        performance_df[col], errors="coerce"
    )

# Convert expense ratio to numeric
performance_df["expense_ratio_pct"] = pd.to_numeric(
    performance_df["expense_ratio_pct"], errors="coerce"
)

# Identify invalid numeric values
invalid_returns = performance_df[return_columns].isna().any(axis=1)

# Validate expense ratio
invalid_expense = (
    performance_df["expense_ratio_pct"].isna() |
    (performance_df["expense_ratio_pct"] < 0.1) |
    (performance_df["expense_ratio_pct"] > 2.5)
)

# Detect return anomalies using IQR
performance_df["return_anomaly"] = False

for col in return_columns:
    q1 = performance_df[col].quantile(0.25)
    q3 = performance_df[col].quantile(0.75)
    iqr = q3 - q1

    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr

    performance_df.loc[
        (performance_df[col] < lower_bound) |
        (performance_df[col] > upper_bound),
        "return_anomaly"
    ] = True

# Remove records with invalid required values
performance_df = performance_df[
    ~invalid_returns & ~invalid_expense
].copy()

# Save cleaned performance data
performance_df.to_csv(
    "data/processed/07_scheme_performance_cleaned.csv",
    index=False
)

# Save anomaly report
anomalies = performance_df[
    performance_df["return_anomaly"]
]

anomalies.to_csv(
    "reports/performance_anomalies.csv",
    index=False
)

print("Scheme Performance cleaned successfully.")
print("Valid rows:", len(performance_df))
print("Invalid return records:", invalid_returns.sum())
print("Invalid expense ratio records:", invalid_expense.sum())
print("Return anomaly records:", len(anomalies))
print("Saved: data/processed/07_scheme_performance_cleaned.csv")
print("Anomaly report: reports/performance_anomalies.csv")


# ============================================================
# 4. CLEAN THE REMAINING SEVEN DATASETS
# ============================================================

print("\nCleaning Remaining Datasets...")

def save_cleaned(df, filename):
    df = df.drop_duplicates()
    df.to_csv(
        f"data/processed/{filename}_cleaned.csv",
        index=False
    )
    print(f"{filename}: {len(df)} rows saved.")


# 1. FUND MASTER
df = pd.read_csv("data/raw/01_fund_master.csv")

df["amfi_code"] = pd.to_numeric(df["amfi_code"], errors="coerce")
df["launch_date"] = pd.to_datetime(df["launch_date"], errors="coerce")

for col in [
    "expense_ratio_pct", "exit_load_pct",
    "min_sip_amount", "min_lumpsum_amount"
]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.dropna(subset=["amfi_code", "scheme_name"])
df = df.drop_duplicates(subset=["amfi_code"], keep="last")
save_cleaned(df, "01_fund_master")


# 2. AUM BY FUND HOUSE
df = pd.read_csv("data/raw/03_aum_by_fund_house.csv")

df["date"] = pd.to_datetime(df["date"], errors="coerce")

for col in ["aum_lakh_crore", "aum_crore", "num_schemes"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.dropna(subset=["date", "fund_house", "aum_crore"])
df = df.sort_values(["fund_house", "date"])
save_cleaned(df, "03_aum_by_fund_house")


# 3. MONTHLY SIP INFLOWS
df = pd.read_csv("data/raw/04_monthly_sip_inflows.csv")

df["month"] = pd.to_datetime(df["month"], errors="coerce")

sip_numeric = [
    "sip_inflow_crore",
    "active_sip_accounts_crore",
    "new_sip_accounts_lakh",
    "sip_aum_lakh_crore",
    "yoy_growth_pct"
]

for col in sip_numeric:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Preserve missing YoY growth values
df = df.dropna(subset=["month"])
df = df.sort_values("month")
save_cleaned(df, "04_monthly_sip_inflows")


# 4. CATEGORY INFLOWS
df = pd.read_csv("data/raw/05_category_inflows.csv")

df["month"] = pd.to_datetime(df["month"], errors="coerce")
df["net_inflow_crore"] = pd.to_numeric(
    df["net_inflow_crore"], errors="coerce"
)

df = df.dropna(subset=["month", "category", "net_inflow_crore"])
df = df.sort_values(["category", "month"])
save_cleaned(df, "05_category_inflows")


# 5. INDUSTRY FOLIO COUNT
df = pd.read_csv("data/raw/06_industry_folio_count.csv")

df["month"] = pd.to_datetime(df["month"], errors="coerce")

folio_columns = [
    "total_folios_crore",
    "equity_folios_crore",
    "debt_folios_crore",
    "hybrid_folios_crore",
    "others_folios_crore"
]

for col in folio_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.dropna(subset=["month"])
df = df.sort_values("month")
save_cleaned(df, "06_industry_folio_count")


# 6. PORTFOLIO HOLDINGS
df = pd.read_csv("data/raw/09_portfolio_holdings.csv")

df["amfi_code"] = pd.to_numeric(df["amfi_code"], errors="coerce")
df["portfolio_date"] = pd.to_datetime(
    df["portfolio_date"], errors="coerce"
)

for col in ["weight_pct", "market_value_cr", "current_price_inr"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.dropna(subset=["amfi_code", "stock_symbol", "portfolio_date"])
df = df.sort_values(["amfi_code", "portfolio_date"])
save_cleaned(df, "09_portfolio_holdings")


# 7. BENCHMARK INDICES
df = pd.read_csv("data/raw/10_benchmark_indices.csv")

df["date"] = pd.to_datetime(df["date"], errors="coerce")
df["close_value"] = pd.to_numeric(
    df["close_value"], errors="coerce"
)

df = df.dropna(subset=["date", "index_name", "close_value"])
df = df[df["close_value"] > 0]
df = df.sort_values(["index_name", "date"])
save_cleaned(df, "10_benchmark_indices")


print("\nALL REMAINING DATASETS CLEANED SUCCESSFULLY!")

