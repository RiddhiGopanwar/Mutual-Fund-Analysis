import requests
import pandas as pd
from pathlib import Path
from datetime import datetime

SCHEME_CODES = {
    "HDFC Top 100 Direct": 125497,
    "SBI Bluechip": 119551,
    "ICICI Bluechip": 120503,
    "Nippon Large Cap": 118632,
    "Axis Bluechip": 119092,
    "Kotak Bluechip": 120841
}

RAW_DIR = Path("data/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)

all_nav_data = []

for fund_name, scheme_code in SCHEME_CODES.items():

    url = f"https://api.mfapi.in/mf/{scheme_code}"

    print(f"\nFetching: {fund_name} ({scheme_code})")

    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()

        result = response.json()
        nav_records = result.get("data", [])

        if not nav_records:
            print("No NAV records found.")
            continue

        df = pd.DataFrame(nav_records)

        df["scheme_code"] = scheme_code
        df["fund_name"] = fund_name

        df["date"] = pd.to_datetime(
            df["date"], format="%d-%m-%Y", errors="coerce"
        )

        df["nav"] = pd.to_numeric(df["nav"], errors="coerce")

        df = df.dropna(subset=["date", "nav"])

        all_nav_data.append(df)

        print(f"Successfully fetched {len(df)} NAV records.")

    except requests.RequestException as error:
        print(f"API request failed: {error}")

    except (ValueError, KeyError) as error:
        print(f"Data processing failed: {error}")

if all_nav_data:
    combined_df = pd.concat(all_nav_data, ignore_index=True)

    output_file = RAW_DIR / "live_nav_all_funds.csv"
    combined_df.to_csv(output_file, index=False)

    print("\n" + "=" * 60)
    print("LIVE NAV FETCH SUMMARY")
    print("=" * 60)

    print(combined_df.groupby("fund_name").size())

    print(f"\nTotal NAV records: {len(combined_df)}")
    print(f"Saved to: {output_file}")

else:
    print("\nNo NAV data was successfully fetched.")
