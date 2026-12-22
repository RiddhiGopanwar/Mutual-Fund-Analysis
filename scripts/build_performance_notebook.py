from pathlib import Path

import nbformat as nbf

nb = nbf.v4.new_notebook()

nb["cells"] = [
    nbf.v4.new_markdown_cell("""# Mutual Fund Performance Analytics

## Day 3 — Performance Analytics

This notebook evaluates the performance and risk of 40 mutual fund schemes using NAV history and benchmark index data.

### Objectives
1. Calculate daily returns.
2. Calculate 1-year, 3-year and 5-year CAGR.
3. Calculate Sharpe and Sortino ratios.
4. Estimate Alpha and Beta against NIFTY 100.
5. Calculate maximum drawdown.
6. Build a composite fund scorecard (0–100).
7. Compare the top five funds against NIFTY 50 and NIFTY 100.

### Data limitation
The available NAV history runs from 3 January 2022 to 29 May 2026. Therefore, a genuine five-year CAGR cannot be calculated. Five-year CAGR will be recorded as missing rather than estimated from a shorter period.

### Methodology
- Risk-free rate: 6.5% annually.
- Trading days per year: 252.
- Alpha and Beta: OLS regression against NIFTY 100.
- Benchmark comparison: NIFTY 50 and NIFTY 100.
- Common analysis end date: latest available NAV date.
"""),

    nbf.v4.new_code_cell("""# 1. Import libraries and load datasets

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import linregress
from pathlib import Path

pd.set_option("display.max_columns", None)
pd.set_option("display.float_format", lambda x: f"{x:,.4f}")

BASE_DIR = Path.cwd()
DATA_DIR = BASE_DIR / "data" / "processed"
REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

nav = pd.read_csv(DATA_DIR / "02_nav_history_cleaned.csv", parse_dates=["date"])
benchmark = pd.read_csv(DATA_DIR / "10_benchmark_indices_cleaned.csv", parse_dates=["date"])
fund_master = pd.read_csv(DATA_DIR / "01_fund_master_cleaned.csv")
performance = pd.read_csv(DATA_DIR / "07_scheme_performance_cleaned.csv")

nav = nav.sort_values(["amfi_code", "date"]).reset_index(drop=True)
benchmark = benchmark.sort_values(["index_name", "date"]).reset_index(drop=True)

print("NAV shape:", nav.shape)
print("Benchmark shape:", benchmark.shape)
print("Number of schemes:", nav["amfi_code"].nunique())
print("NAV date range:", nav["date"].min(), "to", nav["date"].max())
print("Available benchmarks:", sorted(benchmark["index_name"].unique()))
"""),

    nbf.v4.new_markdown_cell("""## 2. Daily Returns

Daily return is calculated as:

\\[
R_t = \\frac{NAV_t}{NAV_{t-1}} - 1
\\]

The calculation is performed separately for each scheme. The first observation for each scheme has no previous NAV and is therefore missing.
"""),

    nbf.v4.new_code_cell("""nav["daily_return"] = nav.groupby("amfi_code")["nav"].pct_change()

daily_returns = nav[["amfi_code", "date", "daily_return"]].copy()

daily_return_summary = daily_returns.groupby("amfi_code")["daily_return"].agg(
    observations="count",
    mean_daily_return="mean",
    std_daily_return="std",
    minimum_return="min",
    maximum_return="max"
).reset_index()

print("Daily return summary:")
display(daily_return_summary.describe().T)

print("\\\\nSample daily returns:")
display(daily_returns.head(10))

print("\\\\nDaily return validation:")
print("Missing returns:", daily_returns["daily_return"].isna().sum())
print("Infinite returns:", np.isinf(daily_returns["daily_return"]).sum())
print("Schemes:", daily_returns["amfi_code"].nunique())
"""),

    nbf.v4.new_markdown_cell("""## 3. CAGR — 1 Year, 3 Years and 5 Years

CAGR is calculated using:

\\[
CAGR = \\left(\\frac{NAV_{end}}{NAV_{start}}\\right)^{1/n} - 1
\\]

For each period, the starting NAV is the last available observation on or before the target start date. The analysis uses the common latest NAV date. A five-year CAGR is unavailable because the dataset does not contain five full years of observations.
"""),

    nbf.v4.new_code_cell("""# Determine the common analysis end date
analysis_end_date = nav["date"].max()

def calculate_cagr(group, years):
    group = group.sort_values("date")
    end_row = group[group["date"] <= analysis_end_date].tail(1)

    if end_row.empty:
        return np.nan

    target_date = analysis_end_date - pd.DateOffset(years=years)
    start_row = group[group["date"] <= target_date].tail(1)

    if start_row.empty:
        return np.nan

    start_nav = start_row.iloc[0]["nav"]
    end_nav = end_row.iloc[0]["nav"]

    if start_nav <= 0 or end_nav <= 0:
        return np.nan

    return (end_nav / start_nav) ** (1 / years) - 1

cagr_records = []

for code, group in nav.groupby("amfi_code"):
    cagr_records.append({
        "amfi_code": code,
        "cagr_1yr": calculate_cagr(group, 1),
        "cagr_3yr": calculate_cagr(group, 3),
        "cagr_5yr": np.nan
    })

cagr_df = pd.DataFrame(cagr_records)

print("CAGR comparison across funds:")
display(cagr_df.sort_values("cagr_3yr", ascending=False))
print("Analysis end date:", analysis_end_date.date())
print("Five-year CAGR is unavailable due to insufficient history.")
"""),

    nbf.v4.new_markdown_cell("""## 4. Sharpe and Sortino Ratios

The annual risk-free rate is 6.5%, converted into a daily rate using 252 trading days.

Sharpe Ratio:

\\[
Sharpe = \\frac{Mean(R_p-R_f)}{Std(R_p)}\\sqrt{252}
\\]

Sortino Ratio uses the standard deviation of negative daily returns as its denominator, following the specified project methodology.
"""),

    nbf.v4.new_code_cell("""RISK_FREE_ANNUAL = 0.065
TRADING_DAYS = 252
daily_rf = (1 + RISK_FREE_ANNUAL) ** (1 / TRADING_DAYS) - 1

ratio_records = []

for code, group in daily_returns.groupby("amfi_code"):
    returns = group["daily_return"].dropna()
    excess_returns = returns - daily_rf

    volatility = returns.std(ddof=1)
    downside_returns = returns[returns < 0]
    downside_std = downside_returns.std(ddof=1)

    sharpe = (
        excess_returns.mean() / volatility * np.sqrt(TRADING_DAYS)
        if pd.notna(volatility) and volatility > 0 else np.nan
    )

    sortino = (
        excess_returns.mean() / downside_std * np.sqrt(TRADING_DAYS)
        if pd.notna(downside_std) and downside_std > 0 else np.nan
    )

    ratio_records.append({
        "amfi_code": code,
        "sharpe_ratio": sharpe,
        "sortino_ratio": sortino,
        "annualized_volatility": volatility * np.sqrt(TRADING_DAYS)
        if pd.notna(volatility) else np.nan
    })

ratios_df = pd.DataFrame(ratio_records)

print("Top funds by Sharpe Ratio:")
display(ratios_df.sort_values("sharpe_ratio", ascending=False).head(10))
print("Top funds by Sortino Ratio:")
display(ratios_df.sort_values("sortino_ratio", ascending=False).head(10))
"""),

    nbf.v4.new_markdown_cell("""## 5. Alpha and Beta — NIFTY 100

Fund returns are regressed against NIFTY 100 daily returns using ordinary least squares.

\\[
R_p = \\alpha + \\beta R_m + \\epsilon
\\]

Annualized alpha is calculated as the daily regression intercept multiplied by 252.

### Data Quality Limitation

Diagnostic checks found unusually low correlations between scheme daily returns and NIFTY 100 returns. Seven matched regular/direct plan pairs also showed an average correlation of approximately 0.0043, which is atypical for plans of the same fund.

Alpha and Beta are mathematically computed using the specified regression method, but their economic interpretation may be unreliable. Other performance metrics and the composite scorecard should also be interpreted with caution because the underlying NAV data may be inconsistent. Source data has been retained without artificial corrections.
"""),

    nbf.v4.new_code_cell("""benchmark_returns = {}

for index_name in ["NIFTY50", "NIFTY100"]:
    index_data = benchmark[benchmark["index_name"] == index_name].sort_values("date").copy()
    index_data["benchmark_return"] = index_data["close_value"].pct_change()
    benchmark_returns[index_name] = index_data[["date", "benchmark_return"]]

nifty100_returns = benchmark_returns["NIFTY100"].rename(
    columns={"benchmark_return": "nifty100_return"}
)

alpha_beta_records = []
tracking_error_records = []

for code, group in daily_returns.groupby("amfi_code"):
    merged = group.merge(nifty100_returns, on="date", how="inner").dropna(
        subset=["daily_return", "nifty100_return"]
    )

    if len(merged) >= 2 and merged["nifty100_return"].std() > 0:
        regression = linregress(
            merged["nifty100_return"],
            merged["daily_return"]
        )
        alpha_beta_records.append({
            "amfi_code": code,
            "alpha_annualized": regression.intercept * TRADING_DAYS,
            "beta": regression.slope,
            "r_squared": regression.rvalue ** 2,
            "p_value": regression.pvalue,
            "regression_stderr": regression.stderr,
            "observations": len(merged)
        })
    else:
        alpha_beta_records.append({
            "amfi_code": code,
            "alpha_annualized": np.nan,
            "beta": np.nan,
            "r_squared": np.nan,
            "p_value": np.nan,
            "regression_stderr": np.nan,
            "observations": len(merged)
        })

    tracking_row = {"amfi_code": code}

    for index_name in ["NIFTY50", "NIFTY100"]:
        benchmark_data = benchmark_returns[index_name].rename(
            columns={"benchmark_return": "benchmark_return"}
        )
        aligned = group.merge(benchmark_data, on="date", how="inner").dropna(
            subset=["daily_return", "benchmark_return"]
        )
        active_returns = aligned["daily_return"] - aligned["benchmark_return"]

        tracking_row[f"tracking_error_{index_name.lower()}"] = (
            active_returns.std(ddof=1) * np.sqrt(TRADING_DAYS)
            if len(active_returns) >= 2 else np.nan
        )

    tracking_error_records.append(tracking_row)

alpha_beta_df = pd.DataFrame(alpha_beta_records)
tracking_error_df = pd.DataFrame(tracking_error_records)

alpha_beta_df.to_csv(REPORT_DIR / "alpha_beta.csv", index=False)

print("Alpha and Beta results:")
display(alpha_beta_df.sort_values("alpha_annualized", ascending=False))
print("Tracking error results:")
display(tracking_error_df.head())
"""),

    nbf.v4.new_markdown_cell("""## 6. Maximum Drawdown

Drawdown measures the percentage decline from the previous running NAV peak.

\\[
Drawdown_t = \\frac{NAV_t}{Running\\ Maximum_t} - 1
\\]

For each scheme, we record the maximum drawdown, peak date, trough date and recovery date. Recovery is the first date after the trough when NAV reaches or exceeds the previous peak.
"""),

    nbf.v4.new_code_cell("""drawdown_records = []

for code, group in nav.groupby("amfi_code"):
    group = group.sort_values("date").copy()
    group["running_max"] = group["nav"].cummax()
    group["drawdown"] = group["nav"] / group["running_max"] - 1

    trough_index = group["drawdown"].idxmin()
    trough_row = group.loc[trough_index]
    peak_candidates = group.loc[:trough_index]
    peak_index = peak_candidates["nav"].idxmax()
    peak_row = group.loc[peak_index]

    recovery_candidates = group[
        (group["date"] > trough_row["date"]) &
        (group["nav"] >= peak_row["nav"])
    ]
    recovery_date = (
        recovery_candidates.iloc[0]["date"]
        if not recovery_candidates.empty else pd.NaT
    )

    drawdown_records.append({
        "amfi_code": code,
        "max_drawdown": trough_row["drawdown"],
        "drawdown_peak_date": peak_row["date"],
        "drawdown_trough_date": trough_row["date"],
        "recovery_date": recovery_date
    })

drawdown_df = pd.DataFrame(drawdown_records)

print("Worst drawdowns:")
display(drawdown_df.sort_values("max_drawdown").head(10))
"""),

    nbf.v4.new_markdown_cell("""## 7. Composite Fund Scorecard

Each metric is converted into a percentile-based score from 0 to 100.

Weights:
- 3-year CAGR: 30%
- Sharpe Ratio: 25%
- Annualized Alpha: 20%
- Expense Ratio: 15% (lower is better)
- Maximum Drawdown: 10% (a less negative drawdown is better)

Missing component scores are excluded and the remaining weights are renormalized for that fund.
"""),

    nbf.v4.new_code_cell("""scorecard = (
    fund_master.merge(cagr_df, on="amfi_code", how="left")
    .merge(ratios_df, on="amfi_code", how="left")
    .merge(alpha_beta_df, on="amfi_code", how="left")
    .merge(drawdown_df, on="amfi_code", how="left")
    .merge(tracking_error_df, on="amfi_code", how="left")
)

# Use the expense ratio from the cleaned scheme performance dataset.
expense_candidates = [
    column for column in performance.columns
    if column == "expense_ratio_pct"
]
if expense_candidates:
    scorecard = scorecard.merge(
        performance[["amfi_code", "expense_ratio_pct"]],
        on="amfi_code", how="left"
    )

score_components = {
    "score_3yr_return": ("cagr_3yr", False, 0.30),
    "score_sharpe": ("sharpe_ratio", False, 0.25),
    "score_alpha": ("alpha_annualized", False, 0.20),
    "score_expense": ("expense_ratio_pct", True, 0.15),
    "score_max_drawdown": ("max_drawdown", False, 0.10)
}

for score_name, (metric, lower_is_better, weight) in score_components.items():
    if metric not in scorecard.columns:
        scorecard[score_name] = np.nan
        continue

    percentile = scorecard[metric].rank(
        pct=True,
        ascending=lower_is_better,
        method="average"
    )
    scorecard[score_name] = (1 - percentile) * 100

weighted_score = pd.Series(0.0, index=scorecard.index)
available_weight = pd.Series(0.0, index=scorecard.index)

for score_name, (_, _, weight) in score_components.items():
    valid = scorecard[score_name].notna()
    weighted_score.loc[valid] += scorecard.loc[valid, score_name] * weight
    available_weight.loc[valid] += weight

scorecard["fund_score"] = (
    weighted_score / available_weight.replace(0, np.nan)
)

scorecard = scorecard.sort_values("fund_score", ascending=False)

scorecard.to_csv(REPORT_DIR / "fund_scorecard.csv", index=False)

print("Top 10 funds by composite score:")
display(scorecard.head(10))
print("Scorecard saved to:", REPORT_DIR / "fund_scorecard.csv")
"""),

    nbf.v4.new_markdown_cell("""## 8. Benchmark Comparison — Top Five Funds

The five highest-scoring funds are compared with NIFTY 50 and NIFTY 100 over the latest three-year period.

Each series is normalized to 100 at its first available observation within the comparison period. This makes the cumulative performance paths comparable.
"""),

    nbf.v4.new_code_cell("""top_five = scorecard.head(5)["amfi_code"].tolist()
comparison_start = analysis_end_date - pd.DateOffset(years=3)

plt.figure(figsize=(14, 8))

for code in top_five:
    fund_data = nav[
        (nav["amfi_code"] == code) &
        (nav["date"] >= comparison_start)
    ].sort_values("date").copy()

    if not fund_data.empty:
        normalized = fund_data["nav"] / fund_data["nav"].iloc[0] * 100
        fund_name = scorecard.loc[
            scorecard["amfi_code"] == code, "scheme_name"
        ]
        label = fund_name.iloc[0] if not fund_name.empty else str(code)
        plt.plot(fund_data["date"], normalized, label=label)

for index_name in ["NIFTY50", "NIFTY100"]:
    index_data = benchmark[
        (benchmark["index_name"] == index_name) &
        (benchmark["date"] >= comparison_start)
    ].sort_values("date").copy()

    if not index_data.empty:
        normalized = (
            index_data["close_value"] /
            index_data["close_value"].iloc[0] * 100
        )
        plt.plot(index_data["date"], normalized, label=index_name)

plt.title("Top 5 Mutual Funds vs NIFTY 50 and NIFTY 100 — 3 Years")
plt.xlabel("Date")
plt.ylabel("Normalized Value (Base = 100)")
plt.legend(loc="best", fontsize=8)
plt.grid(True)
plt.tight_layout()

chart_path = REPORT_DIR / "benchmark_comparison_top5.png"
plt.savefig(chart_path, dpi=300, bbox_inches="tight")
plt.show()

print("Benchmark chart saved to:", chart_path)
"""),

    nbf.v4.new_markdown_cell("""## 9. Final Deliverables and Validation

The following files are generated by this notebook:

- `reports/fund_scorecard.csv`
- `reports/alpha_beta.csv`
- `reports/benchmark_comparison_top5.png`

The notebook itself is `Performance_Analytics.ipynb`.

Review the tables and chart before submitting. The five-year CAGR is intentionally missing because the supplied NAV history is shorter than five years.
"""),

    nbf.v4.new_code_cell("""# Final validation

print("Analysis end date:", analysis_end_date.date())
print("Number of funds in scorecard:", scorecard["amfi_code"].nunique())
print("Daily return rows:", len(daily_returns))
print("Alpha/Beta rows:", len(alpha_beta_df))
print("Tracking error rows:", len(tracking_error_df))

print("\\\\nDeliverable files:")
for path in [
    REPORT_DIR / "fund_scorecard.csv",
    REPORT_DIR / "alpha_beta.csv",
    REPORT_DIR / "benchmark_comparison_top5.png"
]:
    print(path, "| Exists:", path.exists())

print("\\\\nTop 5 funds:")
display(scorecard[["amfi_code", "scheme_name", "fund_score"]].head(5))
""")
]

nb["metadata"] = {
    "kernelspec": {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3"
    },
    "language_info": {
        "name": "python",
        "version": "3"
    }
}

output_path = Path("notebooks/Performance_Analytics.ipynb")
nbf.write(nb, output_path)

print("Notebook created successfully:", output_path.resolve())
print("Total notebook cells:", len(nb["cells"]))

