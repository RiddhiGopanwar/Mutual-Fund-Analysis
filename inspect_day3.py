import pandas as pd

nav = pd.read_csv("data/processed/02_nav_history_cleaned.csv")
benchmark = pd.read_csv("data/processed/10_benchmark_indices_cleaned.csv")
performance = pd.read_csv("data/processed/07_scheme_performance_cleaned.csv")

print("\n========== NAV HISTORY ==========")
print(nav.head())
print("\nColumns:", nav.columns.tolist())
print("Date range:", nav["date"].min(), "to", nav["date"].max())
print("Number of schemes:", nav["amfi_code"].nunique())
print("Rows:", len(nav))

print("\n========== BENCHMARK INDICES ==========")
print(benchmark.head())
print("\nColumns:", benchmark.columns.tolist())
print("Available indices:")
print(benchmark["index_name"].unique())
print("Date range:", benchmark["date"].min(), "to", benchmark["date"].max())

print("\n========== SCHEME PERFORMANCE ==========")
print(performance.head())
print("\nColumns:", performance.columns.tolist())
print("Rows:", len(performance))
