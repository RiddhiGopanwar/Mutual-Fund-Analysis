from pathlib import Path
import pandas as pd
import nbformat as nbf

BASE = Path("data/processed")
OUT = Path("reports/eda_charts")
OUT.mkdir(parents=True, exist_ok=True)

def load(name):
    return pd.read_csv(BASE / name)

nav = load("02_nav_history_cleaned.csv")
aum = load("03_aum_by_fund_house_cleaned.csv")
sip = load("04_monthly_sip_inflows_cleaned.csv")
cat = load("05_category_inflows_cleaned.csv")
folios = load("06_industry_folio_count_cleaned.csv")
tx = load("08_investor_transactions_cleaned.csv")
holdings = load("09_portfolio_holdings_cleaned.csv")
funds = load("01_fund_master_cleaned.csv")

# Generate ten findings from actual data
aum["date"] = pd.to_datetime(aum["date"])
sip["month"] = pd.to_datetime(sip["month"])
cat["month"] = pd.to_datetime(cat["month"])
folios["month"] = pd.to_datetime(folios["month"])

sbi = aum[aum["fund_house"].str.contains("SBI", case=False, na=False)]
sbi_value = sbi.sort_values("date").iloc[-1]["aum_lakh_crore"] if len(sbi) else float("nan")

sip_peak = sip.loc[sip["sip_inflow_crore"].idxmax()]
category_total = cat.groupby("category")["net_inflow_crore"].sum()
top_category = category_total.idxmax()
top_category_value = category_total.max()

investors = tx.drop_duplicates("investor_id")
top_age = investors["age_group"].value_counts().idxmax()
top_gender = investors["gender"].value_counts().idxmax()

sip_tx = tx[tx["transaction_type"].str.upper() == "SIP"].copy()
sip_tx["amount_inr"] = pd.to_numeric(sip_tx["amount_inr"], errors="coerce")
top_state = sip_tx.groupby("state")["amount_inr"].sum().idxmax()
top_state_value = sip_tx.groupby("state")["amount_inr"].sum().max()

tier_totals = sip_tx.groupby("city_tier")["amount_inr"].sum()
top_tier = tier_totals.idxmax()

first_folio = folios.sort_values("month").iloc[0]
last_folio = folios.sort_values("month").iloc[-1]
folio_growth = last_folio["total_folios_crore"] / first_folio["total_folios_crore"] - 1

top_sector = holdings.groupby("sector")["weight_pct"].sum().idxmax()

findings = [
    f"SBI's latest recorded AUM is ?{sbi_value:.2f} lakh crore; see Chart 2 for the fund-house comparison.",
    f"Monthly SIP inflows peaked at ?{sip_peak['sip_inflow_crore']:,.0f} crore in {sip_peak['month']:%b %Y}; see Chart 3.",
    f"{top_category} recorded the highest cumulative net inflow in the supplied category dataset (?{top_category_value:,.0f} crore); see Charts 4 and 15.",
    f"The largest investor age group by distinct investor count is {top_age}; see Chart 5.",
    f"The gender group with the highest distinct investor count is {top_gender}; see Chart 7.",
    f"{top_state} has the highest aggregate SIP transaction amount (?{top_state_value:,.0f}); see Chart 8.",
    f"{top_tier} accounts for the larger aggregate SIP transaction amount in this dataset; see Chart 9.",
    f"Total folios increased from {first_folio['total_folios_crore']:.2f} crore to {last_folio['total_folios_crore']:.2f} crore, a rise of {folio_growth:.1%}; see Chart 10.",
    f"{top_sector} has the largest summed holding-weight contribution in the supplied portfolio holdings; see Chart 12.",
    "The NAV return correlation heatmap highlights how similarly the selected ten schemes moved over their common available history; see Chart 11."
]

code = r'''
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px

BASE = Path("data/processed")
OUT = Path("reports/eda_charts")
OUT.mkdir(parents=True, exist_ok=True)

def read(name):
    return pd.read_csv(BASE / name)

def save(name):
    plt.tight_layout()
    plt.savefig(OUT / name, dpi=180, bbox_inches="tight")
    plt.show()
    plt.close()

sns.set_theme(style="whitegrid")
plt.rcParams["figure.figsize"] = (12, 6)

nav = read("02_nav_history_cleaned.csv")
aum = read("03_aum_by_fund_house_cleaned.csv")
sip = read("04_monthly_sip_inflows_cleaned.csv")
cat = read("05_category_inflows_cleaned.csv")
folios = read("06_industry_folio_count_cleaned.csv")
tx = read("08_investor_transactions_cleaned.csv")
holdings = read("09_portfolio_holdings_cleaned.csv")
funds = read("01_fund_master_cleaned.csv")

nav["date"] = pd.to_datetime(nav["date"])
aum["date"] = pd.to_datetime(aum["date"])
sip["month"] = pd.to_datetime(sip["month"])
cat["month"] = pd.to_datetime(cat["month"])
folios["month"] = pd.to_datetime(folios["month"])
tx["transaction_date"] = pd.to_datetime(tx["transaction_date"])

for col in ["nav", "amount_inr"]:
    if col in nav.columns:
        nav[col] = pd.to_numeric(nav[col], errors="coerce")

tx["amount_inr"] = pd.to_numeric(tx["amount_inr"], errors="coerce")
sip_tx = tx[tx["transaction_type"].str.upper() == "SIP"].copy()
unique_investors = tx.drop_duplicates("investor_id")

# Resolve scheme labels when the fund master has a usable name column.
name_col = next((c for c in ["scheme_name", "fund_name", "scheme"] if c in funds.columns), None)
if name_col and "amfi_code" in funds.columns:
    nav = nav.merge(funds[["amfi_code", name_col]].drop_duplicates("amfi_code"),
                    on="amfi_code", how="left")
    label_col = name_col
else:
    label_col = "amfi_code"

print("NAV date range:", nav["date"].min(), "to", nav["date"].max())
print("NAV schemes:", nav["amfi_code"].nunique())
print("SIP data range:", sip["month"].min(), "to", sip["month"].max())

# CHART 1: Daily NAV of all schemes — interactive Plotly
nav_plot = nav.sort_values("date")
fig = px.line(nav_plot, x="date", y="nav", color=label_col,
              title="Daily NAV Trends — All Available Schemes",
              labels={"nav": "NAV (?)", "date": "Date"})
fig.add_vrect(x0="2023-01-01", x1="2023-12-31",
              fillcolor="green", opacity=0.08, line_width=0,
              annotation_text="2023 period")
fig.add_vrect(x0="2024-01-01", x1="2024-12-31",
              fillcolor="red", opacity=0.07, line_width=0,
              annotation_text="2024 period")
fig.show()

plt.figure(figsize=(16, 8))
for name, group in nav_plot.groupby(label_col):
    plt.plot(group["date"], group["nav"], linewidth=0.65, alpha=0.65)
plt.axvspan(pd.Timestamp("2023-01-01"), pd.Timestamp("2023-12-31"), alpha=0.10, color="green")
plt.axvspan(pd.Timestamp("2024-01-01"), pd.Timestamp("2024-12-31"), alpha=0.08, color="red")
plt.title("Daily NAV Trends — All Schemes (raw NAV values)")
plt.xlabel("Date")
plt.ylabel("NAV (?)")
save("01_nav_trends_all_schemes.png")

# CHART 2: Annual year-end AUM grouped by fund house
aum["year"] = aum["date"].dt.year
aum_year = (aum.sort_values("date")
            .drop_duplicates(["fund_house", "year"], keep="last"))
latest_year = int(aum_year["year"].max())
top_houses = (aum_year[aum_year["year"] == latest_year]
              .nlargest(10, "aum_lakh_crore")["fund_house"].tolist())
aum_top = aum_year[aum_year["fund_house"].isin(top_houses)]
plt.figure(figsize=(15, 7))
sns.barplot(data=aum_top, x="fund_house", y="aum_lakh_crore", hue="year")
plt.title("Year-end AUM by Fund House (Top 10 in latest year)")
plt.xlabel("Fund House")
plt.ylabel("AUM (? lakh crore)")
plt.xticks(rotation=45, ha="right")
save("02_aum_grouped_by_fund_house.png")

# CHART 3: Monthly SIP trend — interactive Plotly and PNG
fig = px.line(sip.sort_values("month"), x="month", y="sip_inflow_crore",
              markers=True, title="Monthly SIP Inflows (2022–2025)")
peak = sip.loc[sip["sip_inflow_crore"].idxmax()]
fig.add_annotation(x=peak["month"], y=peak["sip_inflow_crore"],
                   text=f"Peak ?{peak['sip_inflow_crore']:,.0f} Cr",
                   showarrow=True, arrowhead=2)
fig.show()

plt.figure(figsize=(14, 6))
plt.plot(sip["month"], sip["sip_inflow_crore"], marker="o")
plt.scatter([peak["month"]], [peak["sip_inflow_crore"]], s=90)
plt.annotate(f"Peak: ?{peak['sip_inflow_crore']:,.0f} Cr",
             (peak["month"], peak["sip_inflow_crore"]),
             xytext=(10, 15), textcoords="offset points")
plt.title("Monthly SIP Inflows")
plt.xlabel("Month")
plt.ylabel("SIP inflow (? crore)")
save("03_monthly_sip_inflows.png")

# CHART 4: Category inflow heatmap by calendar month
cat["calendar_month"] = cat["month"].dt.strftime("%b")
month_order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
               "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
heat = cat.pivot_table(index="category", columns="calendar_month",
                       values="net_inflow_crore", aggfunc="mean")
heat = heat.reindex(columns=month_order)
plt.figure(figsize=(14, 7))
sns.heatmap(heat, cmap="RdYlGn", center=0, annot=True, fmt=".0f")
plt.title("Average Net Category Inflow by Calendar Month")
plt.xlabel("Month")
plt.ylabel("Fund Category")
save("04_category_inflow_heatmap.png")

# CHART 5: Investor age distribution by distinct investor
age_counts = unique_investors["age_group"].value_counts()
plt.figure(figsize=(8, 8))
plt.pie(age_counts.values, labels=age_counts.index, autopct="%1.1f%%", startangle=90)
plt.title("Investor Distribution by Age Group")
save("05_investor_age_distribution.png")

# CHART 6: SIP amount distribution by age group
plt.figure(figsize=(11, 6))
sns.boxplot(data=sip_tx, x="age_group", y="amount_inr",
            order=["18-25", "26-35", "36-45", "46-55", "56+"])
plt.yscale("log")
plt.title("SIP Transaction Amount by Age Group (log scale)")
plt.xlabel("Age Group")
plt.ylabel("SIP amount (?, log scale)")
save("06_sip_amount_by_age_boxplot.png")

# CHART 7: Gender split by distinct investor
gender_counts = unique_investors["gender"].value_counts()
plt.figure(figsize=(8, 8))
plt.pie(gender_counts.values, labels=gender_counts.index,
        autopct="%1.1f%%", startangle=90)
plt.title("Investor Gender Distribution")
save("07_gender_distribution.png")

# CHART 8: SIP amount by state
state_amount = sip_tx.groupby("state")["amount_inr"].sum().sort_values()
plt.figure(figsize=(11, 8))
state_amount.plot(kind="barh")
plt.title("Aggregate SIP Transaction Amount by State")
plt.xlabel("SIP amount (?)")
plt.ylabel("State")
save("08_sip_amount_by_state.png")

# CHART 9: T30 vs B30 SIP amount split
tier_amount = sip_tx.groupby("city_tier")["amount_inr"].sum()
plt.figure(figsize=(8, 8))
plt.pie(tier_amount.values, labels=tier_amount.index,
        autopct="%1.1f%%", startangle=90)
plt.title("SIP Amount Split — T30 vs B30")
save("09_t30_b30_sip_split.png")

# CHART 10: Folio count milestones
folios = folios.sort_values("month")
plt.figure(figsize=(13, 6))
plt.plot(folios["month"], folios["total_folios_crore"], marker="o")
for _, row in folios.iloc[[0, -1]].iterrows():
    plt.annotate(f'{row["total_folios_crore"]:.2f} Cr',
                 (row["month"], row["total_folios_crore"]),
                 xytext=(8, 10), textcoords="offset points")
plt.title("Mutual Fund Folio Growth")
plt.xlabel("Month")
plt.ylabel("Total folios (crore)")
save("10_folio_count_growth.png")

# CHART 11: Daily return correlation of 10 selected funds
nav_wide = nav.pivot_table(index="date", columns="amfi_code",
                           values="nav", aggfunc="last").sort_index()
returns = nav_wide.pct_change()
selected = returns.notna().sum().nlargest(10).index
corr = returns[selected].corr()
plt.figure(figsize=(11, 9))
sns.heatmap(corr, cmap="coolwarm", center=0, vmin=-1, vmax=1,
            annot=True, fmt=".2f", square=True)
plt.title("Daily NAV Return Correlation — 10 Selected Funds")
save("11_nav_return_correlation.png")

# CHART 12: Sector allocation — average per-fund sector weights
equity_codes = funds.loc[
    funds["category"].astype(str).str.contains("equity", case=False, na=False),
    "amfi_code"
] if "category" in funds.columns else funds["amfi_code"]

equity_holdings = holdings[holdings["amfi_code"].isin(equity_codes)].copy()
fund_sector = (equity_holdings.groupby(["amfi_code", "sector"])["weight_pct"]
               .sum().reset_index())
sector = fund_sector.groupby("sector")["weight_pct"].mean().sort_values(ascending=False)
plt.figure(figsize=(10, 9))
plt.pie(sector.values, labels=sector.index, autopct="%1.1f%%",
        startangle=90, wedgeprops={"width": 0.42})
plt.title("Average Sector Allocation Across Equity Funds")
save("12_sector_allocation_donut.png")

# CHART 13: AUM trend for leading fund houses
house_totals = (aum[aum["year"] == latest_year]
                .groupby("fund_house")["aum_lakh_crore"].max()
                .nlargest(8).index)
trend = aum[aum["fund_house"].isin(house_totals)]
plt.figure(figsize=(13, 7))
sns.lineplot(data=trend, x="date", y="aum_lakh_crore",
             hue="fund_house", marker="o")
plt.title("AUM Trend — Leading Fund Houses")
plt.xlabel("Date")
plt.ylabel("AUM (? lakh crore)")
save("13_leading_fund_house_aum_trend.png")

# CHART 14: Active SIP accounts
plt.figure(figsize=(13, 6))
plt.plot(sip["month"], sip["active_sip_accounts_crore"], marker="o")
plt.title("Active SIP Accounts Over Time")
plt.xlabel("Month")
plt.ylabel("Active SIP accounts (crore)")
save("14_active_sip_accounts.png")

# CHART 15: Total category inflows
category_sum = cat.groupby("category")["net_inflow_crore"].sum().sort_values()
plt.figure(figsize=(10, 6))
category_sum.plot(kind="barh")
plt.title("Cumulative Net Inflows by Category")
plt.xlabel("Net inflow (? crore)")
plt.ylabel("Category")
save("15_category_net_inflows.png")

# CHART 16: Transaction type distribution
type_counts = tx["transaction_type"].value_counts()
plt.figure(figsize=(8, 8))
plt.pie(type_counts.values, labels=type_counts.index,
        autopct="%1.1f%%", startangle=90)
plt.title("Investor Transaction Type Distribution")
save("16_transaction_type_distribution.png")

# CHART 17: SIP payment mode distribution
payment_counts = sip_tx["payment_mode"].value_counts()
plt.figure(figsize=(10, 6))
sns.barplot(x=payment_counts.index, y=payment_counts.values)
plt.title("SIP Transactions by Payment Mode")
plt.xlabel("Payment Mode")
plt.ylabel("Transaction count")
plt.xticks(rotation=25)
save("17_sip_payment_modes.png")

# CHART 18: KYC status distribution
kyc_counts = unique_investors["kyc_status"].value_counts()
plt.figure(figsize=(9, 6))
sns.barplot(x=kyc_counts.index, y=kyc_counts.values)
plt.title("Investor KYC Status")
plt.xlabel("KYC Status")
plt.ylabel("Distinct investors")
save("18_kyc_status.png")

print("\nEDA CHART GENERATION COMPLETE")
print("PNG charts exported:", len(list(OUT.glob("*.png"))))
print("Output folder:", OUT.resolve())
'''

nb = nbf.v4.new_notebook()
nb.cells.append(nbf.v4.new_markdown_cell(
    "# Day 4 — Mutual Fund Exploratory Data Analysis\n"
    "This notebook explores NAV, AUM, SIP inflows, categories, investor demographics, "
    "geography, folios, return correlations and portfolio sectors.\n\n"
    "**Data source:** cleaned CSV datasets in `data/processed/`.\n\n"
    "**Important:** charts use the actual available data. Any requested headline figure "
    "is reported only if supported by the supplied dataset."
))
nb.cells.append(nbf.v4.new_markdown_cell(
    "## Data preparation and chart generation\n"
    "The following cell creates 18 charts. Plotly charts are interactive in Jupyter; "
    "PNG versions are exported to `reports/eda_charts/`."
))
nb.cells.append(nbf.v4.new_code_cell(code))

nb.cells.append(nbf.v4.new_markdown_cell("# Ten Key EDA Findings"))
for i, finding in enumerate(findings, 1):
    nb.cells.append(nbf.v4.new_markdown_cell(f"## Finding {i}\n\n{finding}"))

nb.metadata = {
    "kernelspec": {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3"
    }
}

path = Path("notebooks/EDA_Analysis.ipynb")
nbf.write(nb, path)
print("Notebook created:", path.resolve())
print("Notebook cells:", len(nb.cells))
print("EDA findings:", len(findings))
print("Chart code includes 18 visualizations.")

