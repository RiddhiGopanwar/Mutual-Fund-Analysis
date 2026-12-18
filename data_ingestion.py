import pandas as pd
from pathlib import Path

# Project directories
RAW_DIR = Path("data/raw")
REPORT_DIR = Path("reports")
REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Find all CSV files
csv_files = sorted(RAW_DIR.glob("*.csv"))

if not csv_files:
    print("No CSV files found in data/raw!")
    raise SystemExit(1)

print(f"\nTotal CSV datasets found: {len(csv_files)}")

quality_summary = []

# Load and inspect each dataset
for file in csv_files:
    print("\n" + "=" * 70)
    print(f"DATASET: {file.name}")
    print("=" * 70)

    try:
        try:
            df = pd.read_csv(file, low_memory=False, encoding="utf-8-sig")
        except UnicodeDecodeError:
            df = pd.read_csv(file, low_memory=False, encoding="cp1252")

        # Basic information
        print("\nShape (Rows, Columns):", df.shape)

        print("\nColumn Data Types:")
        print(df.dtypes)

        print("\nFirst 5 Rows:")
        print(df.head().to_string())

        # Data quality checks
        missing_values = int(df.isnull().sum().sum())
        duplicate_rows = int(df.duplicated().sum())

        print("\nMissing Values:", missing_values)
        print("Duplicate Rows:", duplicate_rows)

        print("\nMissing Values by Column:")
        print(df.isnull().sum())

        # Save quality information
        quality_summary.append({
            "file_name": file.name,
            "rows": df.shape[0],
            "columns": df.shape[1],
            "missing_values": missing_values,
            "duplicate_rows": duplicate_rows
        })

    except Exception as e:
        print(f"ERROR processing {file.name}: {e}")

# Export quality report
if quality_summary:
    report = pd.DataFrame(quality_summary)
    report.to_csv(REPORT_DIR / "data_quality_summary.csv", index=False)

    print("\n" + "=" * 70)
    print("FINAL DATA QUALITY SUMMARY")
    print("=" * 70)
    print(report.to_string(index=False))

    print("\nReport saved to: reports/data_quality_summary.csv")
