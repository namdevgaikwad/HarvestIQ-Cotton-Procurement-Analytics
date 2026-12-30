import json
import re
from pathlib import Path

from duckdb import df
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = ROOT / "data" / "analytical" / "procurement_base.csv"
OUTPUT_DIR = ROOT / "data" / "analytical"

OUTPUT_FILE = OUTPUT_DIR / "procurement_adjustments.csv"
SUMMARY_FILE = OUTPUT_DIR / "procurement_adjustments_summary.json"


def parse_moisture(value):
    """Parse numeric moisture while preserving ambiguous values."""

    if pd.isna(value):
        return None

    value = str(value).strip()

    if value.lower() == "high":
        return 12.0

    match = re.fullmatch(r"(\d+(?:\.\d+)?)\s*%?", value)

    if match:
        return float(match.group(1))

    return None


def parse_deduction(value, gross_qty_kg):
    """Convert recorded kg or percentage deduction into kg."""

    if pd.isna(value) or str(value).strip() == "":
        return None, "MISSING"

    value = str(value).strip()

    percent_match = re.fullmatch(
        r"(\d+(?:\.\d+)?)\s*%",
        value
    )

    if percent_match:
        percentage = float(percent_match.group(1))

        return gross_qty_kg * percentage / 100, "PERCENT"

    numeric_match = re.fullmatch(
        r"\d+(?:\.\d+)?",
        value
    )

    if numeric_match:
        return float(value), "KG"

    return None, "INVALID"


def main():

    print("Loading procurement base dataset...")

    df = pd.read_csv(INPUT_FILE)

    # Convert procurement quantity to kilograms
    df["GROSS_QTY_KG"] = df["QTY_QTL"] * 100

    # Standardize moisture
    df["MOISTURE_STANDARDIZED"] = (
        df["MOISTURE"].apply(parse_moisture)
    )

    df["FLAG_MOISTURE_ASSUMED"] = (
        df["MOISTURE"].astype("string").str.strip().str.lower() == "high"
    )

    df["FLAG_MISSING_MOISTURE"] = (
        df["MOISTURE"].isna()
        | df["MOISTURE"].astype("string").str.strip().eq("")
    )

    df["FLAG_INVALID_MOISTURE"] = (
    df["MOISTURE"].notna()
    & df["MOISTURE"].astype("string").str.strip().ne("")
    & df["MOISTURE_STANDARDIZED"].isna()
    )

# Calculate expected moisture deduction
# 1% deduction for every complete percentage point above 8%

    excess_moisture = (
    df["MOISTURE_STANDARDIZED"] - 8
).clip(lower=0).floordiv(1)

    df["EXPECTED_DEDUCTION_KG"] = (
    df["GROSS_QTY_KG"] * excess_moisture / 100
)

    df["FLAG_MOISTURE_REVIEW"] = (
    df["FLAG_MISSING_MOISTURE"]
    | df["FLAG_INVALID_MOISTURE"]
)

    # Convert recorded deductions
    results = df.apply(
        lambda row: parse_deduction(
            row["DEDUCTION_KG"],
            row["GROSS_QTY_KG"]
        ),
        axis=1
    )

    df["DEDUCTION_RECORDED_KG"] = [
        result[0] for result in results
    ]

    df["DEDUCTION_SOURCE_TYPE"] = [
        result[1] for result in results
    ]
    # Compare recorded and expected deductions

    df["DEDUCTION_VARIANCE_KG"] = (
    df["DEDUCTION_RECORDED_KG"]
    - df["EXPECTED_DEDUCTION_KG"]
    )

    # Net quantity only when deduction is available and valid
    df["NET_QTY_KG"] = (
        df["GROSS_QTY_KG"] - df["DEDUCTION_RECORDED_KG"]
    )
# Calculate expected net procurement quantity

    df["NET_QTY_EXPECTED_KG"] = (
    df["GROSS_QTY_KG"]
    - df["EXPECTED_DEDUCTION_KG"]
)
    df["FLAG_MISSING_DEDUCTION"] = (
        df["DEDUCTION_SOURCE_TYPE"] == "MISSING"
    )

    df["FLAG_INVALID_DEDUCTION"] = (
        df["DEDUCTION_SOURCE_TYPE"] == "INVALID"
    )

    # Flag deductions exceeding gross quantity
    df["FLAG_DEDUCTION_EXCEEDS_GROSS"] = (
        df["DEDUCTION_RECORDED_KG"] > df["GROSS_QTY_KG"]
    )
    df["FLAG_INVALID_NET_QTY"] = (
    df["NET_QTY_KG"] < 0
)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    df.to_csv(OUTPUT_FILE, index=False)

    summary = {
        "total_records": len(df),
        "moisture_assumed_high": int(
            df["FLAG_MOISTURE_ASSUMED"].sum()
        ),
        "missing_moisture": int(
            df["FLAG_MISSING_MOISTURE"].sum()
        ),
        "invalid_moisture": int(
            df["FLAG_INVALID_MOISTURE"].sum()
        ),
        "deduction_type_counts": (
            df["DEDUCTION_SOURCE_TYPE"]
            .value_counts()
            .to_dict()
        ),
        "missing_deduction": int(
            df["FLAG_MISSING_DEDUCTION"].sum()
        ),
        "invalid_deduction": int(
            df["FLAG_INVALID_DEDUCTION"].sum()
        ),
        "deduction_exceeds_gross": int(
            df["FLAG_DEDUCTION_EXCEEDS_GROSS"].sum()
        ),
        "output_file": str(OUTPUT_FILE)
    }

    SUMMARY_FILE.write_text(
        json.dumps(summary, indent=4),
        encoding="utf-8"
    )

    print("\nMOISTURE AND DEDUCTION SUMMARY")
    print(json.dumps(summary, indent=4))


if __name__ == "__main__":
    main()
