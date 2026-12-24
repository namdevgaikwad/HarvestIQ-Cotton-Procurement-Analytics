# HarvestIQ – Project Verdict

## 1. Project Overview

HarvestIQ is a cotton procurement data processing and analytics project designed to consolidate, validate, standardize, and prepare procurement and market benchmark data for downstream analysis.

## 2. Completed Deliverables

- Raw monthly CSV ingestion
- SHA-256 source file integrity verification
- Per-file ingestion logging
- Source-to-output row reconciliation
- Procurement staging dataset
- Procurement base dataset
- Procurement adjustment dataset
- Rajkot APMC benchmark integration
- Gondal APMC benchmark integration
- Combined market benchmark dataset
- Data quality and duplicate review reports

## 3. Final Validation Results

| Validation | Result |
|---|---:|
| Monthly source files | 12 |
| Successfully loaded files | 12 |
| Source records | 4,235 |
| Loaded records | 4,235 |
| Checksum matches | 12/12 |
| Set-aside records | 0 |
| Staging records | 4,235 |
| Procurement base records | 3,870 |
| Procurement adjustment records | 3,870 |
| Combined market benchmarks | 442 |

## 4. Repeatability Verification

The raw ingestion pipeline was executed again.

The SHA-256 hash of the generated raw dataset was identical before and after execution.

**Result:** Repeatable ingestion confirmed.

## 5. Data Quality and Processing Notes

- Monthly source files were loaded successfully.
- No source-to-output row-count discrepancies were observed.
- Sales records were excluded from the downstream procurement dataset.
- Unit standardization and procurement adjustments were handled in the processing workflow.
- Rajkot and Gondal benchmark datasets were integrated.

## 6. Known Limitations

- Market benchmark coverage is not complete for every procurement transaction.
- Some market records do not have exact-date benchmark matches.
- Procurement adjustment fields may contain assumptions or missing source information.
- Downstream dataset counts have been checked, but a complete downstream regeneration test remains to be documented.

## 7. Final Verdict

The raw ingestion and integrity verification stages have passed the recorded validation checks.

The main procurement datasets and combined market benchmark dataset are present and their record counts have been verified.

The project is ready for final documentation and stakeholder review, subject to final downstream freshness verification and review of outstanding data quality limitations.

---

**Project:** HarvestIQ – Cotton Procurement Analytics  
**Phase:** Phase 1 – Data Processing  
**Verdict:** Core ingestion validation passed; final downstream verification pending.