import pandas as pd
from pathlib import Path

# Load datasets
fund_master = pd.read_csv("data/raw/01_fund_master.csv")
nav_history = pd.read_csv("data/raw/02_nav_history.csv")

# Extract unique scheme codes
fund_codes = set(fund_master["amfi_code"].dropna().astype(int))
nav_codes = set(nav_history["amfi_code"].dropna().astype(int))

# Compare codes
matched_codes = fund_codes.intersection(nav_codes)
missing_codes = fund_codes.difference(nav_codes)
extra_codes = nav_codes.difference(fund_codes)

# Display results
print("=" * 60)
print("SCHEME CODE VALIDATION")
print("=" * 60)

print(f"Total fund master codes: {len(fund_codes)}")
print(f"Total NAV history codes: {len(nav_codes)}")
print(f"Matched scheme codes: {len(matched_codes)}")
print(f"Missing scheme codes: {len(missing_codes)}")
print(f"Extra NAV codes: {len(extra_codes)}")

if missing_codes:
    print("\nCodes missing from NAV history:")
    print(sorted(missing_codes))
else:
    print("\nAll fund master scheme codes exist in NAV history!")

# Save detailed validation report
validation = fund_master[["amfi_code", "scheme_name"]].copy()
validation["nav_available"] = validation["amfi_code"].isin(nav_codes)

Path("reports").mkdir(exist_ok=True)
validation.to_csv("reports/scheme_code_validation.csv", index=False)

print("\nValidation report saved to reports/scheme_code_validation.csv")
