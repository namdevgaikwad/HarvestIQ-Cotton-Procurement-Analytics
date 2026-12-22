from pathlib import Path
import pandas as pd
import logging

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

SOURCE_DIR = Path(
    r"D:\Logicveda\SCGP_kapas_purchases_Dec25_Nov26"
)

RAW_DIR = PROJECT_ROOT / "data" / "raw"

EXPECTED_COLUMNS = [
    "TXN_NO", "TXN_DATE", "TYPE", "PARTY_CODE",
    "PARTY_NAME", "MOBILE", "VILLAGE", "VARIETY",
    "GRADE", "QTY", "UNIT", "RATE", "AMOUNT",
    "MARKET", "PAY_DATE", "REMARKS", "MOISTURE",
    "DEDUCTION_KG"
]

# --------------------------------------------------
# LOGGING
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def parse_mixed_dates(series):

    values = series.astype("string").str.strip()

    # Identify ISO dates: YYYY-MM-DD
    iso_mask = values.str.match(
        r"^\d{4}-\d{2}-\d{2}$",
        na=False
    )

    parsed = pd.Series(
        pd.NaT,
        index=series.index,
        dtype="datetime64[ns]"
    )

    # Parse ISO dates without dayfirst
    parsed.loc[iso_mask] = pd.to_datetime(
        values.loc[iso_mask],
        format="%Y-%m-%d",
        errors="coerce"
    )

    # Parse other formats with dayfirst=True
    parsed.loc[~iso_mask] = pd.to_datetime(
        values.loc[~iso_mask],
        format="mixed",
        dayfirst=True,
        errors="coerce"
    )

    return parsed


def validate_columns(df, file_name):

    results = {}

    # 1. TXN_NO
    txn = df["TXN_NO"].astype("string").str.strip()
    results["TXN_NO"] = (
        txn.notna() & txn.ne("")
    )

    # 2. TXN_DATE
    txn_dates = parse_mixed_dates(df["TXN_DATE"])

    results["TXN_DATE"] = (
        txn_dates.notna()
        & txn_dates.between("2025-12-01", "2026-11-30")
    )

    # 3. TYPE
    results["TYPE"] = (
        df["TYPE"].notna()
        & df["TYPE"].astype("string").str.strip().ne("")
    )

    # 4-9. Optional text columns
    for column in [
        "PARTY_CODE", "PARTY_NAME", "VILLAGE",
        "VARIETY", "GRADE", "MARKET", "REMARKS"
    ]:
        values = df[column].dropna().astype("string")
        results[column] = pd.Series(
            values.str.strip().ne(""),
            index=values.index
        )

    # 10. MOBILE
    mobile = df["MOBILE"]
    mobile_numeric = pd.to_numeric(mobile, errors="coerce")
    results["MOBILE"] = (
        mobile.isna() | mobile_numeric.notna()
    )

    # 11. QTY
    qty = pd.to_numeric(df["QTY"], errors="coerce")
    qty_blank = df["QTY"].isna() | (df["QTY"].astype("string").str.strip() == "")
    results["QTY"] = qty_blank | (qty.notna() & (qty > 0))

    # 12. UNIT
    unit = df["UNIT"].astype("string").str.strip()
    results["UNIT"] = unit.notna() & unit.ne("")

    # 13. RATE
    rate = pd.to_numeric(df["RATE"], errors="coerce")
    rate_blank = df["RATE"].isna() | (df["RATE"].astype("string").str.strip() == "")
    results["RATE"] = rate_blank | (rate.notna() & (rate > 0))

    # 14. AMOUNT
    amount = pd.to_numeric(df["AMOUNT"], errors="coerce")
    amount_blank = df["AMOUNT"].isna() | (df["AMOUNT"].astype("string").str.strip() == "")
    results["AMOUNT"] = amount_blank | (amount.notna() & (amount >= 0))

    # 15. PAY_DATE (optional)
    pay_dates = parse_mixed_dates(df["PAY_DATE"])

    results["PAY_DATE"] = (
        df["PAY_DATE"].isna() | pay_dates.notna()
    ) & (
        pay_dates.isna()
        | txn_dates.isna()
        | (pay_dates >= txn_dates)
    )

    # 16-17. Mixed-format fields
    for column in ["MOISTURE", "DEDUCTION_KG"]:
        values = df[column].dropna().astype("string")
        results[column] = pd.Series(
            values.str.strip().ne(""),
            index=values.index
        )

    # Print one result for every column
    print(f"\nCOLUMN VALIDATION: {file_name}")
    print("-" * 55)

    for column, valid in results.items():
        failed = int((~valid).sum())
        status = "PASS" if failed == 0 else "FAIL"

        print(
            f"{column:<18} {status:<6} "
            f"Issues: {failed}"
        )

    return results


# --------------------------------------------------
# INGESTION
# --------------------------------------------------

def ingest_data():

    RAW_DIR.mkdir(parents=True, exist_ok=True)

    csv_files = sorted(SOURCE_DIR.glob("*.csv"))

    if len(csv_files) != 12:
        raise ValueError(
            f"Expected 12 monthly CSV files, but found {len(csv_files)}"
        )

    logging.info(f"Verified source files: {len(csv_files)}")

    if not csv_files:
        raise FileNotFoundError("No CSV files found.")

    all_data = []

    pay_date_review_reports = []


    # Store duplicate and test rows for review

    review_reports = []

    for file in csv_files:

        logging.info(f"Reading: {file.name}")

        try:
            df = pd.read_csv(file)
        except Exception as e:
            raise RuntimeError(
                f"Unable to read file {file.name}: {e}"
            ) from e

        if df.empty:
            raise ValueError(
                f"Empty CSV file detected: {file.name}"
            )

        # Schema validation
        actual_columns = list(df.columns)

        missing_columns = [
            col for col in EXPECTED_COLUMNS
            if col not in actual_columns
        ]

        extra_columns = [
            col for col in actual_columns
            if col not in EXPECTED_COLUMNS
        ]

        if missing_columns or extra_columns:
            raise ValueError(
                f"Schema mismatch in {file.name}\n"
                f"Missing columns: {missing_columns}\n"
                f"Extra columns: {extra_columns}"
            )

        if actual_columns != EXPECTED_COLUMNS:
            raise ValueError(
                f"Column order mismatch in {file.name}"
            )

        logging.info(f"Schema validated: {file.name}")

        validation_results = validate_columns(df, file.name)

        # Collect PAY_DATE validation failures

        pay_date_failed_mask = ~validation_results["PAY_DATE"]

        if pay_date_failed_mask.any():

            pay_date_review_df = df.loc[
                pay_date_failed_mask
            ].copy()

            # Add reason for each failed row
            pay_date_review_df["REVIEW_REASON"] = (
                "PAY_DATE is invalid or earlier than TXN_DATE"
            )

            # Add source information
            pay_date_review_df["SOURCE_FILE"] = file.name
            pay_date_review_df["SOURCE_MONTH"] = file.stem.replace(
                "SCGP_kapas_", ""
            )

            # Remove personal information
            pay_date_review_df = pay_date_review_df.drop(
                columns=["PARTY_NAME", "MOBILE"]
            )

            pay_date_review_reports.append(
                pay_date_review_df
            )

            logging.info(
                f"PAY_DATE failures in {file.name}: "
                f"{len(pay_date_review_df)}"
            )

        # Identify duplicate transaction IDs
        duplicate_mask = df["TXN_NO"].duplicated(keep=False)

        # Identify TEST or DEMO placeholder records
        test_mask = df["PARTY_NAME"].astype("string").str.contains(
            r"\b(?:test|demo)\b",
            case=False,
            na=False
        )

        # Select rows that need manual review
        review_mask = duplicate_mask | test_mask

        if review_mask.any():

            review_df = df.loc[review_mask].copy()

            # Add a clear reason for every flagged row
            reasons = pd.Series("", index=df.index, dtype="string")

            reasons.loc[duplicate_mask] = (
                "Repeated TXN_NO within source file"
            )

            reasons.loc[test_mask] = (
                reasons.loc[test_mask].apply(
                    lambda x: (
                        f"{x}; TEST/DEMO placeholder in PARTY_NAME"
                        if x else "TEST/DEMO placeholder in PARTY_NAME"
                    )
                )
            )

            review_df["REVIEW_REASON"] = reasons.loc[
                review_df.index
            ].values

            # Add source information
            review_df["SOURCE_FILE"] = file.name
            review_df["SOURCE_MONTH"] = file.stem.replace(
                "SCGP_kapas_", ""
            )

            # Remove personal information from the review report
            review_df = review_df.drop(
                columns=["PARTY_NAME", "MOBILE"]
            )

            review_reports.append(review_df)

            logging.info(
                f"Rows flagged for review in {file.name}: "
                f"{len(review_df)}"
            )

        # Source metadata
        df["SOURCE_FILE"] = file.name

        df["SOURCE_MONTH"] = file.stem.replace(
            "SCGP_kapas_", ""
        )

        all_data.append(df)

        logging.info(
            f"Loaded {len(df)} records from {file.name}"
        )

    # Combine monthly datasets
    combined_df = pd.concat(
        all_data,
        ignore_index=True
    )

    # Export raw consolidated data
    # Export duplicate and test row review report

    REPORTS_DIR = PROJECT_ROOT / "reports"
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    review_file = REPORTS_DIR / "duplicate_and_test_row_review.csv"

    if review_reports:
        review_df = pd.concat(review_reports, ignore_index=True)
    else:
        # Create an empty report with column headers if no rows need review
        review_df = pd.DataFrame(columns=[
            col for col in combined_df.columns
            if col not in ["PARTY_NAME", "MOBILE"]
        ] + ["REVIEW_REASON"])

    review_df.to_csv(review_file, index=False)

    logging.info(
        f"Duplicate and test row review report saved: {review_file}"
    )
    logging.info(
        f"Total rows flagged for review: {len(review_df)}"
    )

    # Export PAY_DATE validation failure report
    pay_date_review_file = (
        REPORTS_DIR / "pay_date_validation_failures.csv"
    )

    if pay_date_review_reports:
        pay_date_review_df = pd.concat(
            pay_date_review_reports,
            ignore_index=True
        )
    else:
        pay_date_review_df = pd.DataFrame(
            columns=[
                col for col in combined_df.columns
                if col not in ["PARTY_NAME", "MOBILE"]
            ] + ["REVIEW_REASON"]
        )

    pay_date_review_df.to_csv(
        pay_date_review_file,
        index=False
    )

    logging.info(
        f"PAY_DATE validation failure report saved: "
        f"{pay_date_review_file}"
    )

    logging.info(
        f"Total PAY_DATE failures: {len(pay_date_review_df)}"
    )

    output_file = RAW_DIR / "raw_client_purchases.csv"

    combined_df.to_csv(
        output_file,
        index=False
    )

    # Ingestion summary
    summary = pd.DataFrame([
        {
            "total_source_files": len(csv_files),
            "total_records": len(combined_df),
            "total_columns": len(combined_df.columns),
            "output_file": str(output_file)
        }
    ])

    summary_file = RAW_DIR / "ingestion_summary.csv"

    summary.to_csv(
        summary_file,
        index=False
    )

    logging.info("=" * 50)
    logging.info("INGESTION COMPLETED")
    logging.info(f"Total files: {len(csv_files)}")
    logging.info(f"Total records: {len(combined_df)}")
    logging.info(f"Output: {output_file}")
    logging.info("=" * 50)


if __name__ == "__main__":
    ingest_data()
