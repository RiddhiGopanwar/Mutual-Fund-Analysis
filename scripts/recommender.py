import pandas as pd
from pathlib import Path

INPUT_FILE = Path("reports/fund_scorecard.csv")

RISK_MAPPING = {
    "low": ["Low"],
    "moderate": ["Moderate"],
    "high": ["High", "Moderately High", "Very High"]
}

def recommend_funds():
    if not INPUT_FILE.exists():
        print("Error: Fund scorecard not found.")
        return

    df = pd.read_csv(INPUT_FILE)

    required = ["scheme_name", "risk_category", "sharpe_ratio"]
    missing = [col for col in required if col not in df.columns]

    if missing:
        print("Missing required columns:", missing)
        return

    df["sharpe_ratio"] = pd.to_numeric(
        df["sharpe_ratio"], errors="coerce"
    )

    print("\nMUTUAL FUND RECOMMENDER")
    print("=" * 45)
    print("Available risk appetites: Low, Moderate, High")

    appetite = input("\nEnter your risk appetite: ").strip().lower()

    if appetite not in RISK_MAPPING:
        print("Invalid input. Please enter Low, Moderate, or High.")
        return

    allowed_categories = RISK_MAPPING[appetite]

    candidates = df[
        df["risk_category"].isin(allowed_categories)
    ].dropna(subset=["sharpe_ratio"]).copy()

    if candidates.empty:
        print("No funds available for this risk category.")
        return

    recommendations = candidates.sort_values(
        "sharpe_ratio", ascending=False
    ).head(3)

    print("\nTOP 3 FUNDS FOR", appetite.upper(), "RISK APPETITE")
    print("=" * 75)

    display = recommendations[
        ["scheme_name", "risk_category", "sharpe_ratio"]
    ].copy()

    display["sharpe_ratio"] = display["sharpe_ratio"].round(4)
    display.insert(0, "Rank", range(1, len(display) + 1))

    print(display.to_string(index=False))

    print("\nTotal matching funds:", len(candidates))
    print("\nNote: This is an educational ranking based on historical")
    print("Sharpe ratios and broad risk categories. It is not")
    print("personalized investment advice or a guarantee of returns.")

if __name__ == "__main__":
    recommend_funds()
