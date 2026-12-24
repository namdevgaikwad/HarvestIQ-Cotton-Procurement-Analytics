import json
from pathlib import Path

import pandas as pd


# Project paths
ROOT_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = ROOT_DIR / "data/raw/rajkot_apmc_historical_data.csv"
OUTPUT_FILE = ROOT_DIR / "data/analytical/rajkot_market_benchmarks.csv"
SUMMARY_FILE = ROOT_DIR / "data/analytical/rajkot_market_benchmarks_summary.json"


def main():

    print("\n========== MARKET BENCHMARK PROCESSING ==========")

    # 1. Load source data
    df = pd.read_csv(INPUT_FILE)
    source_records = len(df)

    print(f"Source records: {len(df)}")

    # 2. Validate required columns
    required_columns = [
        "State",
        "District",
        "Market",
        "Commodity",
        "Variety",
        "Arrival_Date",
        "Min_Price",
        "Max_Price",
        "Modal_Price",
        "Arrivals_Metric_Tonnes",
    ]

    missing_columns = [
        col for col in required_columns if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(f"Missing columns: {missing_columns}")

    # 3. Parse arrival dates
    df["Arrival_Date"] = pd.to_datetime(
        df["Arrival_Date"], errors="coerce"
    )

    if df["Arrival_Date"].isna().any():
        raise ValueError("Invalid arrival dates found.")

    # 4. Filter project period
    start_date = "2025-12-01"
    end_date = "2026-11-30"

    df = df[
        (df["Arrival_Date"] >= start_date)
        & (df["Arrival_Date"] <= end_date)
    ].copy()

    print(f"Records in project period: {len(df)}")

    # 5. Validate market identity
    valid_market = (
        df["State"].str.strip().str.lower().eq("gujarat")
        & df["District"].str.strip().str.lower().eq("rajkot")
        & df["Market"].str.strip().str.lower().eq("rajkot")
        & df["Commodity"].str.strip().str.lower().eq("cotton")
    )

    if not valid_market.all():
        raise ValueError("Unexpected market or commodity records found.")

    # 6. Validate prices
    price_columns = [
        "Min_Price",
        "Max_Price",
        "Modal_Price",
    ]

    for col in price_columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    if df[price_columns].isna().any().any():
        raise ValueError("Missing or invalid benchmark prices found.")

    if (df[price_columns] <= 0).any().any():
        raise ValueError("Non-positive benchmark prices found.")

    invalid_price_range = (
        (df["Min_Price"] > df["Max_Price"])
        | (df["Modal_Price"] < df["Min_Price"])
        | (df["Modal_Price"] > df["Max_Price"])
    )

    if invalid_price_range.any():
        raise ValueError("Invalid minimum, maximum or modal price relationship.")

    # 7. Check duplicates
    duplicate_count = df.duplicated(
        subset=["Arrival_Date", "Variety"]
    ).sum()

    if duplicate_count > 0:
        raise ValueError(f"{duplicate_count} duplicate records found.")

    # 8. Sort records
    df = df.sort_values(
        by=["Arrival_Date", "Variety"]
    ).reset_index(drop=True)

    # 9. Save processed dataset
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    df.to_csv(OUTPUT_FILE, index=False, date_format="%Y-%m-%d")

    # 10. Generate summary
    summary = {
        "source_records": source_records,
        "processed_records": len(df),
        "date_range_start": start_date,
        "date_range_end": end_date,
        "unique_dates": int(df["Arrival_Date"].nunique()),
        "varieties": df["Variety"].unique().tolist(),
        "market": "Rajkot APMC",
        "commodity": "Cotton",
        "price_unit": "INR per Quintal",
        "duplicate_records": int(duplicate_count),
        "missing_prices": int(df[price_columns].isna().sum().sum()),
        "output_file": str(OUTPUT_FILE),
        "validation_status": "PASSED",
    }

    with open(SUMMARY_FILE, "w") as file:
        json.dump(summary, file, indent=4)

    print("\n========== PROCESSING SUMMARY ==========")
    print(json.dumps(summary, indent=4))

    print("\nMarket benchmark dataset created successfully!")


if __name__ == "__main__":
    main()
