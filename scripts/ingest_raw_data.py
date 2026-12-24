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

    if not csv_files:
        raise FileNotFoundError("No CSV files found.")

    all_data = []
    checksum_records = []

    # Process monthly source files
    for file in csv_files:

        logging.info(f"Reading: {file.name}")

        # Calculate SHA-256 checksum
        checksum = calculate_checksum(file)

        checksum_records.append({
            "source_file": file.name,
            "sha256_checksum": checksum
        })

        logging.info(f"SHA-256: {checksum}")

        df = pd.read_csv(file)

        # Schema validation
        if list(df.columns) != EXPECTED_COLUMNS:
            raise ValueError(
                f"Schema mismatch detected in {file.name}"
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

    # Export consolidated raw data
    combined_df.to_csv(
        OUTPUT_FILE,
        index=False
    )

    # Export checksum report
    checksum_df = pd.DataFrame(checksum_records)

    checksum_file = RAW_DIR / "source_checksums.csv"

    checksum_df.to_csv(
        checksum_file,
        index=False
    )

    # Ingestion summary
    summary = pd.DataFrame([{
        "total_source_files": len(csv_files),
        "total_records": len(combined_df),
        "total_columns": len(combined_df.columns),
        "output_file": str(OUTPUT_FILE)
    }])

    summary_file = RAW_DIR / "ingestion_summary.csv"

    summary.to_csv(
        summary_file,
        index=False
    )

    logging.info("=" * 50)
    logging.info("INGESTION COMPLETED")
    logging.info(f"Total files: {len(csv_files)}")
    logging.info(f"Total records: {len(combined_df)}")
    logging.info(f"Checksum report: {checksum_file}")
    logging.info(f"Output: {OUTPUT_FILE}")
    logging.info("=" * 50)


if __name__ == "__main__":
    ingest_data()
