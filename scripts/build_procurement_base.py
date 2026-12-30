import json
from pathlib import Path

from duckdb import df
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = ROOT / "data" / "staging" / "purchases_staging.csv"
OUTPUT_DIR = ROOT / "data" / "analytical"

OUTPUT_FILE = OUTPUT_DIR / "procurement_base.csv"
SUMMARY_FILE = OUTPUT_DIR / "procurement_base_summary.json"


PROCUREMENT_TYPES = [
    "Kapas Kharidi",
    "Purchase",
    "PUR"
]


def main():

    print("Loading staging dataset...")

    df = pd.read_csv(INPUT_FILE)

    original_count = len(df)

    # Standardize transaction type for filtering
    df["TYPE"] = df["TYPE"].astype("string").str.strip()

    # Keep procurement transactions only
    procurement = df[
    df["TYPE"].isin(PROCUREMENT_TYPES)
    ].copy()

    # Exclude identified TEST/DEMO placeholder records
    placeholder_count = int(
    procurement["FLAG_PLACEHOLDER_PARTY"]
    .fillna(False)
    .sum()
    )

    procurement = procurement[
    ~procurement["FLAG_PLACEHOLDER_PARTY"].fillna(False)
    ].copy()

    # Preserve original values
    procurement["QTY_ORIGINAL"] = procurement["QTY"]
    procurement["UNIT_ORIGINAL"] = procurement["UNIT"]
    procurement["RATE_ORIGINAL"] = procurement["RATE"]
    procurement["TYPE_ORIGINAL"] = procurement["TYPE"]

    # Convert quantity and rate to numeric
    procurement["QTY"] = pd.to_numeric(
        procurement["QTY"], errors="coerce"
    )

    procurement["RATE"] = pd.to_numeric(
        procurement["RATE"], errors="coerce"
    )

    # Standardize quantity into quintals
    unit_factors = {
        "Kg": 0.01,
        "Man": 0.2,
        "Qtl": 1.0
    }

    procurement["UNIT"] = procurement["UNIT"].astype("string").str.strip()

    procurement["QTY_QTL"] = (
        procurement["QTY"]
        * procurement["UNIT"].map(unit_factors)
    )

    # Standardize rate into rupees per quintal
    procurement["RATE_PER_QTL"] = procurement["RATE"].where(
        procurement["RATE"] >= 3000,
        procurement["RATE"] * 5
    )

    # Record the original rate basis
    procurement["RATE_BASIS"] = procurement["RATE"].apply(
        lambda x: (
            "Per Man" if pd.notna(x) and x < 3000
            else "Per Qtl" if pd.notna(x)
            else "Missing"
        )
    )

    # Identify records needing review
    procurement["FLAG_INVALID_UNIT"] = (
        procurement["UNIT"].notna()
        & ~procurement["UNIT"].isin(unit_factors)
    )

    procurement["FLAG_MISSING_QTY"] = procurement["QTY"].isna()
    procurement["FLAG_MISSING_RATE"] = procurement["RATE"].isna()

    procurement["TRANSACTION_CATEGORY"] = "Procurement"

    # Remove personal information from analytical output
    procurement = procurement.drop(
        columns=["PARTY_NAME", "MOBILE"],
        errors="ignore"
    )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    procurement.to_csv(OUTPUT_FILE, index=False)

    summary = {
        "source_records": original_count,
        "procurement_records": len(procurement),
        "excluded_records": original_count - len(procurement),
        "quantity_unit": "Quintal",
        "rate_unit": "INR per Quintal",
        "placeholder_records_excluded": placeholder_count,
        "rate_conversion_rule": {
            "below_3000": "Multiply by 5",
            "3000_or_above": "Keep unchanged"
            
        },
        "invalid_unit_records": int(
            procurement["FLAG_INVALID_UNIT"].sum()
        ),
        "missing_quantity_records": int(
            procurement["FLAG_MISSING_QTY"].sum()
        ),
        "missing_rate_records": int(
            procurement["FLAG_MISSING_RATE"].sum()
        ),
        "output_file": str(OUTPUT_FILE)
    }

    SUMMARY_FILE.write_text(
        json.dumps(summary, indent=4),
        encoding="utf-8"
    )

    print("\nPROCUREMENT TRANSFORMATION SUMMARY")
    print(json.dumps(summary, indent=4))


if __name__ == "__main__":
    main()
