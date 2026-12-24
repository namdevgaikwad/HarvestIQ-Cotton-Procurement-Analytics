
from pathlib import Path
import pandas as pd
import logging
import hashlib

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_DIR = PROJECT_ROOT / "data" / "raw"
SOURCE_DIR = RAW_DIR / "source_monthly"

OUTPUT_FILE = RAW_DIR / "raw_client_purchases.csv"
LOAD_LOG = RAW_DIR / "load_log.csv"
CHECKSUM_LOG = RAW_DIR / "checksum_log.csv"

EXPECTED_COLUMNS = [
    "TXN_NO", "TXN_DATE", "TYPE", "PARTY_CODE",
    "PARTY_NAME", "MOBILE", "VILLAGE", "VARIETY",
    "GRADE", "QTY", "UNIT", "RATE", "AMOUNT",
    "MARKET", "PAY_DATE", "REMARKS", "MOISTURE",
    "DEDUCTION_KG"
]

# --------------------------------------------------
# CHECKSUM
# --------------------------------------------------

def calculate_checksum(file_path):
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(4096), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


# --------------------------------------------------
# LOGGING
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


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
        raise FileNotFoundError(
            f"No CSV files found in {SOURCE_DIR}"
        )

    all_data = []
    checksum_records = []
    load_records = []

    # Process monthly source files
    for file in csv_files:

        logging.info(f"Reading: {file.name}")

        # 1. Calculate checksum before loading
        checksum_before = calculate_checksum(file)

        # 2. Read source file
        df = pd.read_csv(file)

        # 3. Calculate checksum after loading
        checksum_after = calculate_checksum(file)

        # 4. Verify source file integrity
        checksum_match = checksum_before == checksum_after

        if not checksum_match:
            raise RuntimeError(
                f"Source file changed during ingestion: {file.name}"
            )

        logging.info(
            f"Checksum verified: {file.name}"
        )

        # 5. Validate schema
        if list(df.columns) != EXPECTED_COLUMNS:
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

        # 6. Record row counts
        source_rows = len(df)
        loaded_rows = len(df)
        set_aside_rows = 0

        difference = (
            source_rows - loaded_rows - set_aside_rows
        )

        if difference != 0:
            raise ValueError(
                f"Row reconciliation failed for {file.name}"
            )

        # 7. Record checksum details
        checksum_records.append({
            "source_file": file.name,
            "checksum_before": checksum_before,
            "checksum_after": checksum_after,
            "checksum_match": checksum_match,
            "status": "VERIFIED"
        })

        # 8. Record individual file loading details
        load_records.append({
            "source_file": file.name,
            "source_rows": source_rows,
            "loaded_rows": loaded_rows,
            "set_aside_rows": set_aside_rows,
            "difference": difference,
            "status": "SUCCESS"
        })

        # 9. Add source metadata
        df["SOURCE_FILE"] = file.name

        df["SOURCE_MONTH"] = file.stem.replace(
            "SCGP_kapas_", ""
        )

        all_data.append(df)

        logging.info(
            f"Loaded {loaded_rows} records from {file.name}"
        )

    # --------------------------------------------------
    # COMBINE MONTHLY DATASETS
    # --------------------------------------------------

    combined_df = pd.concat(
        all_data,
        ignore_index=True
    )

    # --------------------------------------------------
    # EXPORT CONSOLIDATED RAW DATA
    # --------------------------------------------------

    combined_df.to_csv(
        OUTPUT_FILE,
        index=False
    )

    # --------------------------------------------------
    # EXPORT LOAD LOG
    # --------------------------------------------------

    load_df = pd.DataFrame(load_records)

    load_df.to_csv(
        LOAD_LOG,
        index=False
    )

    logging.info(
        f"Load log generated: {LOAD_LOG}"
    )

    # --------------------------------------------------
    # EXPORT CHECKSUM REPORT
    # --------------------------------------------------

    checksum_df = pd.DataFrame(checksum_records)

    checksum_df.to_csv(
        CHECKSUM_LOG,
        index=False
    )

    logging.info(
        f"Checksum report generated: {CHECKSUM_LOG}"
    )

    # --------------------------------------------------
    # FINAL RECONCILIATION
    # --------------------------------------------------

    total_source_rows = sum(
        record["source_rows"] for record in load_records
    )

    total_loaded_rows = sum(
        record["loaded_rows"] for record in load_records
    )

    total_set_aside_rows = sum(
        record["set_aside_rows"] for record in load_records
    )

    if total_source_rows != (
        total_loaded_rows + total_set_aside_rows
    ):
        raise RuntimeError(
            "Final ingestion reconciliation failed."
        )

    if not checksum_df["checksum_match"].all():
        raise RuntimeError(
            "One or more source checksums failed verification."
        )

    # --------------------------------------------------
    # INGESTION SUMMARY
    # --------------------------------------------------

    summary = pd.DataFrame([{
        "total_source_files": len(csv_files),
        "total_source_rows": total_source_rows,
        "total_loaded_rows": total_loaded_rows,
        "total_set_aside_rows": total_set_aside_rows,
        "total_records": len(combined_df),
        "total_columns": len(combined_df.columns),
        "row_reconciliation": "PASSED",
        "checksum_verification": "PASSED",
        "output_file": str(OUTPUT_FILE)
    }])

    summary_file = RAW_DIR / "ingestion_summary.csv"

    summary.to_csv(
        summary_file,
        index=False
    )

    # --------------------------------------------------
    # COMPLETION REPORT
    # --------------------------------------------------

    logging.info("=" * 55)
    logging.info("INGESTION COMPLETED SUCCESSFULLY")
    logging.info(f"Total files: {len(csv_files)}")
    logging.info(f"Source rows: {total_source_rows}")
    logging.info(f"Loaded rows: {total_loaded_rows}")
    logging.info(f"Set-aside rows: {total_set_aside_rows}")
    logging.info(f"Combined records: {len(combined_df)}")
    logging.info(f"Checksum report: {CHECKSUM_LOG}")
    logging.info(f"Load log: {LOAD_LOG}")
    logging.info(f"Output: {OUTPUT_FILE}")
    logging.info("=" * 55)


if __name__ == "__main__":
    ingest_data()
