# HarvestIQ – Data Pipeline Documentation

## 1. Architecture Overview

The HarvestIQ pipeline transforms raw cotton procurement and market benchmark files into structured datasets for analytics.

### Processing flow

```text
12 Monthly Source CSV Files
          |
          v
   Raw Data Ingestion
          |
          v
 SHA-256 Integrity Checks
          |
          v
   Raw Consolidated Data
          |
          v
   Staging Processing
          |
          v
  Procurement Base Data
          |
          v
 Procurement Adjustments
          |
          v
 Market Benchmark Processing
          |
          v
 Combined Analytical Outputs
          |
          v
 Quality Reports
```

## 2. Input Data

### Client procurement data

Location: `data/raw/source_monthly/`

Contains 12 monthly CSV files covering December 2025 to November 2026.

### Market benchmark data

- `data/raw/rajkot_apmc_historical_data.csv`
- `data/raw/Gondal_APMC_Cotton_Data.csv`

## 3. Raw Ingestion and Integrity Verification

Script: `scripts/ingest_raw_data.py`

Responsibilities:

- Read monthly source CSV files.
- Calculate SHA-256 checksums.
- Verify source file integrity before and after reading.
- Validate expected source columns.
- Record per-file loading statistics.
- Reconcile source and loaded row counts.
- Combine monthly files into a consolidated dataset.

### Generated outputs

| File | Purpose |
|---|---|
| `data/raw/raw_client_purchases.csv` | Consolidated raw dataset |
| `data/raw/load_log.csv` | Per-file loading details |
| `data/raw/checksum_log.csv` | SHA-256 verification results |
| `data/raw/ingestion_summary.csv` | Overall ingestion summary |

### Verified ingestion statistics

- Source files: 12
- Source records: 4,235
- Loaded records: 4,235
- Checksum matches: 12
- Set-aside records: 0

## 4. Staging Processing

Script: `scripts/create_staging_data.py`

Output:

`data/staging/purchases_staging.csv`

Purpose:

- Prepare consolidated procurement data.
- Apply staging-level transformations.
- Add standardized processing metadata.

Verified record count: 4,235.

## 5. Procurement Base Processing

Script: `scripts/build_procurement_base.py`

Output:

`data/analytical/procurement_base.csv`

Purpose:

- Build the structured procurement dataset.
- Standardize relevant procurement fields.
- Prepare records for downstream analysis.

Verified record count: 3,870.

## 6. Procurement Adjustments

Script: `scripts/build_procurement_adjustments.py`

Output:

`data/analytical/procurement_adjustments.csv`

Purpose:

- Process procurement adjustment information.
- Handle moisture and deduction-related fields.
- Preserve relevant adjustment information for analytical calculations.

Verified record count: 3,870.

## 7. Market Benchmark Integration

### Rajkot

Processing script: `scripts/process_market_benchmarks.py`

Output:

`data/analytical/rajkot_market_benchmarks.csv`

Documented benchmark records: 285.

### Gondal

Processing is incorporated into the market benchmark workflow.

### Combined benchmark output

Script: `scripts/process_all_market_benchmarks.py`

Output:

`data/analytical/market_benchmarks.csv`

Combined records: 442.

- Rajkot: 285
- Gondal: 157

## 8. Data Quality Reports

Important report files:

- `reports/data_quality_report.json`
- `reports/data_quality_summary.json`
- `reports/duplicate_transaction_review.csv`
- `reports/combined_benchmark_coverage.csv`
- `reports/benchmark_coverage_summary.json`
- `reports/rajkot_unmatched_dates.csv`
- `reports/gondal_unmatched_dates.csv`

These reports support data quality review, duplicate investigation, and benchmark coverage analysis.

## 9. Running the Pipeline

Activate the project virtual environment:

```powershell
.\venv\Scripts\Activate.ps1
```

Run the processing scripts in the following order:

```powershell
python scripts/ingest_raw_data.py
python scripts/create_staging_data.py
python scripts/build_procurement_base.py
python scripts/build_procurement_adjustments.py
python scripts/process_market_benchmarks.py
python scripts/process_all_market_benchmarks.py
python scripts/generate_data_quality_report.py
```

Note: Run the downstream processing stages when their upstream inputs have changed. Review script-specific dependencies before execution.

## 10. Final Validation

The raw ingestion stage passed:

- 12/12 successful source file loads.
- 12/12 SHA-256 checksum matches.
- 4,235 source and loaded records.
- Identical before-and-after output SHA-256 hashes.

The downstream dataset record counts were also checked.

A full downstream regeneration and freshness verification should be completed before treating every output as final.

---

**Project:** HarvestIQ – Cotton Procurement Analytics  
**Phase:** Phase 1 – Data Processing  
**Documentation Status:** Initial final documentation