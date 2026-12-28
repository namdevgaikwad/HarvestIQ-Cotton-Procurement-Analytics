# HarvestIQ — Technical Design Document

**Project:** Cotton Procurement Analytics  
**Client:** Saurashtra Cotton Ginning and Pressing Pvt. Ltd.  
**Location:** Gondal, Rajkot, Gujarat  
**Release:** 1.0  
**Document status:** Draft — Pending Client Approval  
**Data period:** December 2025 – November 2026  
**Reconciliation basis:** 12 monthly CSV files supplied in `SCGP_kapas_purchases_Dec25_Nov26.zip`  
**Last updated:** 18 December 2026

---

## Document Control

| Attribute | Details |
|---|---|
| Document | HarvestIQ Technical Design Document |
| Repository | `HarvestIQ-Cotton-Procurement-Analytics` |
| Primary source dataset | `SCGP_kapas_purchases_Dec25_Nov26.zip` |
| Source format | Monthly CSV exports |
| Source files reviewed | 12 of 12 |
| Source records reviewed | 4,235 |
| Approval status | Pending client review |


## 1. Project Overview

### 1.1 Background

HarvestIQ is a cotton procurement analytics solution designed to help Saurashtra Cotton Ginning and Pressing Pvt. Ltd. understand and monitor its kapas procurement operations. The factory's monthly transaction exports contain purchase and sales activity, party references, quantities, rates, grades, moisture readings, deductions and payment information.

The solution will consolidate these records, preserve source traceability, validate data quality and provide reliable procurement and market insights through an interactive dashboard.

### 1.2 Objectives

- Consolidate the twelve monthly source files for the period December 2025 to November 2026.
- Standardize transaction dates, transaction types, quantity units, rates, grades and moisture fields.
- Reconcile source records against processed records at monthly and row level.
- Analyze procurement quantity, value, rates, grade mix and purchasing trends.
- Assess recorded moisture and deduction values against approved business rules.
- Compare factory purchase rates with suitable public market benchmarks.
- Analyze payment delays where reliable payment dates are available.
- Present validated business measures through a Streamlit dashboard.

### 1.3 Scope

**Included in Release 1.0**

- Source-file inventory, ingestion and preservation.
- Data cleaning, standardization and validation.
- Row-level and monthly reconciliation reporting.
- Public market data integration, subject to source and market mapping verification.
- Procurement, moisture and payment analysis, subject to data availability and approved rules.
- Streamlit dashboard and data-quality documentation.

**Excluded from Release 1.0**

- Cotton price and market-arrival forecasting.
- Bale stock analysis.
- Batch-level ginning out-turn calculations.

Forecasting may be considered in a future release.

### 1.4 Expected Deliverables

| Deliverable | Description |
|---|---|
| Raw source archive | Original monthly files preserved unchanged |
| Standardized dataset | Validated and standardized analytical records |
| Reconciliation report | Monthly totals, transaction-ID duplication and row-level processing audit |
| Data quality report | Missing values, invalid values, exceptions and corrective actions |
| Analytical data model | Purchase, party, market, calendar and public-price tables |
| Streamlit dashboard | Interactive procurement and market analysis |
| Technical documentation | Processing rules, assumptions, limitations and execution instructions |

## 2. Data Sources and Source Inventory

### 2.1 Client Transaction Data

The supplied archive contains twelve monthly CSV files. All twelve were readable during this review.

| Source month | File name | Source rows |
|---|---|---:|
| Dec 2025 | `SCGP_kapas_2025_12.csv` | 563 |
| Jan 2026 | `SCGP_kapas_2026_01.csv` | 685 |
| Feb 2026 | `SCGP_kapas_2026_02.csv` | 532 |
| Mar 2026 | `SCGP_kapas_2026_03.csv` | 326 |
| Apr 2026 | `SCGP_kapas_2026_04.csv` | 195 |
| May 2026 | `SCGP_kapas_2026_05.csv` | 131 |
| Jun 2026 | `SCGP_kapas_2026_06.csv` | 86 |
| Jul 2026 | `SCGP_kapas_2026_07.csv` | 124 |
| Aug 2026 | `SCGP_kapas_2026_08.csv` | 228 |
| Sep 2026 | `SCGP_kapas_2026_09.csv` | 321 |
| Oct 2026 | `SCGP_kapas_2026_10.csv` | 461 |
| Nov 2026 | `SCGP_kapas_2026_11.csv` | 583 |
| **Total** | **12 files** | **4,235** |

### 2.2 Source Schema

The monthly exports share the following 18-column schema:

| Column | Description / intended use |
|---|---|
| `TXN_NO` | Source transaction identifier |
| `TXN_DATE` | Transaction date |
| `TYPE` | Transaction type / activity |
| `PARTY_CODE` | Party identifier |
| `PARTY_NAME` | Party name; restricted from analytical outputs |
| `MOBILE` | Mobile number; personal information |
| `VILLAGE` | Party village |
| `VARIETY` | Cotton variety |
| `GRADE` | Recorded grade |
| `QTY` | Transaction quantity |
| `UNIT` | Quantity unit (`Kg`, `Man` or `Qtl`) |
| `RATE` | Recorded transaction rate |
| `AMOUNT` | Recorded transaction amount |
| `MARKET` | Recorded market / procurement location |
| `PAY_DATE` | Payment date, where recorded |
| `REMARKS` | Free-text transaction remarks |
| `MOISTURE` | Recorded moisture value or text |
| `DEDUCTION_KG` | Recorded deduction value; unit/meaning requires validation |

### 2.3 Public Market Data

| Attribute | Planned source / treatment |
|---|---|
| Public data source | Agmarknet |
| Access interface | CEDA, where available |
| Commodity | Cotton / Kapas, subject to source mapping |
| State | Gujarat |
| Initial market scope | Rajkot and Gondal APMCs |
| Expected fields | Minimum, maximum and modal prices; arrivals |
| Current status | Availability, historical coverage and market identifiers require verification |

Missing market observations must not be replaced with zero or values from unrelated markets. Market-to-purchase comparisons must only be performed after the benchmark market and price-selection rules are approved.

## 3. Data Processing Architecture

### 3.1 Processing Layers

| Layer | Responsibilities | Required controls |
|---|---|---|
| Raw | Preserve the original monthly files and metadata | Read-only source archive; original filenames and row positions retained |
| Staging | Normalize fields, parse dates and numeric values, identify missing data and duplicates | Original values retained; validation issues logged |
| Analytical | Publish approved, standardized datasets for reporting | Documented business rules; privacy controls; reproducible outputs |

### 3.2 Processing Workflow

```text
12 Monthly Source CSV Files
          |
          v
     Raw Data Layer
          |
          v
      File Inventory
          |
          v
     Staging / Parsing
          |
          v
  Standardization & Validation
          |
          v
 Duplicate and Exception Review
          |
          v
  Row-Level Reconciliation
          |
          v
  Approved Analytical Tables
          |
          v
 Business Measures / DuckDB
          |
          v
    Streamlit Dashboard
```

### 3.3 Reproducibility Requirements

- Original source files must remain unchanged.
- Each staged row must retain its source filename and source row number.
- Corrections must be implemented through documented code rules.
- Each exclusion must have a reason and an audit reference.
- Identical inputs and code versions should produce consistent outputs.
- Automated validation tests should run as part of pull-request checks.

## 4. Proposed Analytical Data Model

Final field definitions and relationships must be verified against the source data and approved business rules.

### 4.1 Purchases / Transactions

| Field | Description |
|---|---|
| `transaction_id` | Internal unique identifier |
| `source_file` | Original monthly source file |
| `source_row_number` | Original row position |
| `source_txn_no` | Original `TXN_NO` |
| `transaction_date` | Parsed transaction date |
| `transaction_type` | Standardized source transaction type |
| `party_id` | Anonymized party code |
| `village` | Village, where available |
| `variety` | Standardized variety |
| `grade` | Standardized grade |
| `original_quantity` | Source `QTY` |
| `original_unit` | Source `UNIT` |
| `quantity_kg` | Standardized quantity in kilograms |
| `quantity_quintal` | Standardized quantity in quintals |
| `original_rate` | Source `RATE` |
| `standardized_rate` | Approved rate per quintal |
| `amount` | Source transaction amount |
| `moisture_value` | Parsed numeric moisture, if interpretable |
| `recorded_deduction` | Original `DEDUCTION_KG` value |
| `processing_status` | Loaded, Corrected or Excluded |
| `exception_reason` | Documented validation or processing issue |

Sales transactions must be retained as a separately identifiable activity. They must not be included in purchase-only measures.

### 4.2 Supporting Tables

| Table | Purpose |
|---|---|
| `Parties` | Anonymized party codes and non-sensitive reference attributes |
| `Brokers` | Broker reference information, where identifiable |
| `Markets` | Market names, districts and verified external identifiers |
| `Calendar` | Date, week, month, quarter and financial-year attributes |
| `DailyPublicPrices` | Daily market prices and arrivals with source metadata |
| `ReconciliationAudit` | Source row, processing status, correction/exclusion reason and processed record reference |

### 4.3 Privacy Design

`PARTY_NAME` and `MOBILE` are present in the source files. They must be excluded from analytical outputs, dashboard views, logs and public reports. Use source party codes or generated anonymized identifiers for analysis. Access to the original files must be restricted to authorized personnel.

## 5. Data Validation and Reconciliation Report

### 5.1 Reconciliation Method

The supplied archive was inspected at source level. The review verified file availability, row counts, schema consistency, transaction identifiers, transaction types, units, date parsing and selected missing-value indicators.

The following definitions apply:

- **Source rows:** All data rows read from a monthly CSV, excluding the header.
- **Distinct transaction IDs:** Number of unique non-null `TXN_NO` values.
- **Duplicate excess rows:** Source rows in excess of distinct transaction IDs (`Source rows − Distinct transaction IDs`).
- **Purchase-type records:** Rows with `TYPE` equal to `Purchase`, `PUR` or `Kapas Kharidi`.
- **Sales-type records:** Rows with `TYPE` equal to `Sale`, `Seed Sale` or `Lint Sale`.

> The purchase/sales grouping above is a source-level classification based on the observed values. It should be confirmed against the client's transaction taxonomy before production use.

### 5.2 Executive Reconciliation Summary

| Reconciliation metric | Observed result |
|---|---:|
| Monthly files expected | 12 |
| Monthly files readable | 12 |
| Total source rows | 4,235 |
| Distinct `TXN_NO` values | 4,168 |
| Transaction IDs appearing more than once | 64 |
| Duplicate excess rows | 67 |
| Purchase-type records | 3,870 |
| Sales-type records | 365 |
| Unparseable transaction dates | 0 |
| Transaction dates outside their source month | 0 |

The 4,235 source rows reconcile arithmetically to 4,168 distinct transaction identifiers plus 67 duplicate excess rows. This is an identifier-level comparison only; it is not a final processed-row reconciliation.

### 5.3 Monthly Source Reconciliation

| Month | Source rows | Distinct transaction IDs | Duplicate excess rows | Purchase-type rows | Sales-type rows |
|---|---:|---:|---:|---:|---:|
| Dec 2025 | 563 | 558 | 5 | 510 | 53 |
| Jan 2026 | 685 | 681 | 4 | 638 | 47 |
| Feb 2026 | 532 | 524 | 8 | 493 | 39 |
| Mar 2026 | 326 | 318 | 8 | 299 | 27 |
| Apr 2026 | 195 | 190 | 5 | 176 | 19 |
| May 2026 | 131 | 123 | 8 | 120 | 11 |
| Jun 2026 | 86 | 80 | 6 | 80 | 6 |
| Jul 2026 | 124 | 120 | 4 | 114 | 10 |
| Aug 2026 | 228 | 224 | 4 | 208 | 20 |
| Sep 2026 | 321 | 316 | 5 | 290 | 31 |
| Oct 2026 | 461 | 456 | 5 | 415 | 46 |
| Nov 2026 | 583 | 578 | 5 | 527 | 56 |
| **Total** | **4,235** | **4,168** | **67** | **3,870** | **365** |

### 5.4 Transaction Type Distribution

| Source `TYPE` value | Rows | Treatment proposed |
|---|---:|---|
| Kapas Kharidi | 1,300 | Purchase activity |
| Purchase | 1,286 | Purchase activity |
| PUR | 1,284 | Purchase activity |
| Seed Sale | 136 | Sales activity; separate from purchases |
| Sale | 127 | Sales activity; separate from purchases |
| Lint Sale | 102 | Sales activity; separate from purchases |
| **Total** | **4,235** | |

The three purchase labels should be mapped to one standardized purchase category only after confirming they have equivalent business meaning. Sales labels should remain separately classified.

### 5.5 Quantity Unit Distribution

| Source unit | Rows | Share of source rows |
|---|---:|---:|
| Man | 2,537 | 59.9% |
| Qtl | 1,270 | 30.0% |
| Kg | 428 | 10.1% |
| **Total** | **4,235** | **100.0%** |

The source uses three quantity units. Standardized quantity measures must convert all supported units to a common base while retaining the original quantity and unit.

### 5.6 Missing-Value Profile

| Field | Missing rows | Missing share |
|---|---:|---:|
| `PARTY_CODE` | 162 | 3.8% |
| `MOBILE` | 978 | 23.1% |
| `VILLAGE` | 365 | 8.6% |
| `MARKET` | 1,291 | 30.5% |
| `PAY_DATE` | 346 | 8.2% |
| `REMARKS` | 1,784 | 42.1% |
| `MOISTURE` | 838 | 19.8% |
| `DEDUCTION_KG` | 1,028 | 24.3% |

Missing values are not automatically errors. Their impact depends on the measure being calculated. For example, missing payment dates limit payment-delay analysis, while missing moisture or deduction values limit transaction-level moisture reconciliation.

### 5.7 Duplicate Transaction Review

| Duplicate review metric | Result |
|---|---:|
| Transaction IDs appearing more than once | 64 |
| Rows associated with those IDs | 131 |
| Duplicate excess rows | 67 |
| Repeated IDs with identical non-source field values | 53 |
| Repeated IDs with conflicting field values | 11 |

The 11 conflicting transaction identifiers require manual or rule-based review before any record is excluded or merged. A repeated transaction number must not automatically be treated as an erroneous duplicate; legitimate repeated activity and source-system reuse must be considered.

### 5.8 Date and Numeric Validation

| Validation check | Result |
|---|---|
| Transaction date parsing | All 4,235 dates parsed successfully |
| Transaction date range | 1 December 2025 – 30 November 2026 |
| Source-month alignment | No transaction dates fell outside their corresponding source month |
| Quantity parsing | All 4,235 quantity values were numeric |
| Rate parsing | All 4,235 rate values were numeric |
| Amount parsing | All 4,235 amount values were numeric |
| Positive-value check | No zero or negative quantity, rate or amount values observed |

`PAY_DATE` was missing in 346 rows. The remaining populated payment-date values were parseable in the source review. Payment dates extend through December 2026, so the payment-date reporting window is not necessarily identical to the transaction reporting window.

### 5.9 Processing Status Reconciliation — Pending

The source archive does not contain pipeline-generated processing statuses. Therefore, the final `Loaded`, `Corrected` and `Excluded` counts cannot be derived from source CSVs alone.

The production pipeline must generate the following report after processing:

| Month | Source rows | Loaded | Corrected | Excluded | Reconciliation difference |
|---|---:|---:|---:|---:|---:|
| Dec 2025 | 563 | Pending | Pending | Pending | Pending |
| Jan 2026 | 685 | Pending | Pending | Pending | Pending |
| Feb 2026 | 532 | Pending | Pending | Pending | Pending |
| Mar 2026 | 326 | Pending | Pending | Pending | Pending |
| Apr 2026 | 195 | Pending | Pending | Pending | Pending |
| May 2026 | 131 | Pending | Pending | Pending | Pending |
| Jun 2026 | 86 | Pending | Pending | Pending | Pending |
| Jul 2026 | 124 | Pending | Pending | Pending | Pending |
| Aug 2026 | 228 | Pending | Pending | Pending | Pending |
| Sep 2026 | 321 | Pending | Pending | Pending | Pending |
| Oct 2026 | 461 | Pending | Pending | Pending | Pending |
| Nov 2026 | 583 | Pending | Pending | Pending | Pending |
| **Total** | **4,235** | **Pending** | **Pending** | **Pending** | **Pending** |

**Required control formula**

`Source Rows = Loaded Rows + Corrected Rows + Excluded Rows`

`Reconciliation Difference = Source Rows − (Loaded + Corrected + Excluded)`

The reconciliation difference must equal zero for every month before a processing run is accepted. Each source row must have exactly one final processing status.

### 5.10 Reconciliation Actions

| Priority | Finding | Required action |
|---|---|---|
| High | 11 repeated transaction IDs have conflicting values | Review source rows and determine correct treatment |
| High | Three labels represent purchase activity | Confirm equivalence and standardize transaction types |
| High | Multiple quantity units are present | Apply verified unit conversions and retain source units |
| High | Moisture and deduction fields are frequently missing or textual | Normalize interpretable values and flag unresolved entries |
| Medium | 346 payment dates are missing | Confirm whether payment analysis should exclude these rows or use another source |
| Medium | 1,291 market values are missing | Confirm whether market is optional or required for specific analyses |
| Medium | Party codes are missing in 162 rows | Determine an approved anonymization and party-matching approach |

## 6. Business Measures and Calculation Standards

All calculations must use validated records and centralized business-rule implementations.

### 6.1 Procurement Measures

| Measure | Definition |
|---|---|
| Total purchase quantity | Purchase quantity standardized in quintals |
| Total purchase value | Sum of purchase transaction amounts, subject to amount validation |
| Weighted average purchase rate | `SUM(Quantity × Rate) / SUM(Quantity)` using compatible units |
| Daily / weekly purchase volume | Purchase quantity grouped by transaction date or week |
| Grade-wise purchase rate | Purchase rate grouped by approved grade categories |
| Party / village analysis | Purchase volume grouped by anonymized party code or village |

Sales transactions must not be included in purchase quantity or purchase-rate measures.

### 6.2 Quantity and Rate Conversion

| Rule | Current interpretation | Status |
|---|---|---|
| 1 Man | 20 kg | Confirm against client records |
| 1 Quintal | 100 kg | Standard conversion |
| 1 Man | 0.2 Quintal | Derived conversion |
| Rate below ₹3,000 | Potentially recorded per Man; multiply by 5 to obtain rate per Quintal | Pending client confirmation |
| Rate ₹3,000 or above | Potentially recorded per Quintal | Pending client confirmation |

Original quantity, unit and rate must be retained. Ambiguous records must be flagged rather than silently converted.

### 6.3 Moisture Analysis and Normalization

The client has confirmed that transactions must be compared with market prices using a common moisture basis.

**Client-confirmed rules:**

1. Records with numeric moisture values must retain their original recorded moisture percentage.
2. Records with moisture recorded as `High` must be assigned a moisture value of 12%.
3. Every record assigned 12% due to the `High` label must carry a separate exception flag, such as `moisture_assumed_high = True`.
4. Original moisture values must be preserved for traceability.

**Common moisture comparison basis:**

- All purchase rates and market benchmark rates must be normalized to a common moisture comparison basis of 12%.
- Records containing High moisture must be assigned 12% and flagged.
- Original moisture values must be preserved.

**Weight deduction treatment:**

A deduction recorded as `1%` must be interpreted as 1% of the transaction weight.

`Deduction Weight = Gross Purchase Weight × 1 / 100`

`Net Purchase Weight = Gross Purchase Weight − Deduction Weight`

The recorded deduction and calculated deduction must be stored separately.

Transactions with missing, invalid or ambiguous moisture values must be flagged rather than silently assigned a value.

### 6.4 Market Price Comparison

HarvestIQ will compare factory procurement rates against the appropriate public APMC market benchmark.

**Client-confirmed market selection rules:**

| Purchase Location | Benchmark Market |
|---|---|
| Gondal Yard | Gondal APMC |
| Gate Purchases | Rajkot APMC |

The benchmark market must be selected using the recorded purchase location.

**Broker transaction treatment:**

- Broker purchases must follow the same market-comparison methodology as other purchases.
- Broker commission of 1% is paid separately and is not part of the procurement rate.
- Broker commission must not be added to the recorded purchase rate when calculating market price differences.
- Where commission information is available, it may be retained separately for reference and audit purposes.

**Benchmarking calculations:**

`Price Difference = Normalized Factory Purchase Rate − Normalized Market Benchmark Rate`

`Financial Difference = Price Difference × Comparable Purchase Quantity`

Both factory purchase rates and public market prices must be expressed in compatible units and on the same approved moisture basis.

The market price selection methodology (modal price or grade-specific price) remains subject to clarification.

Missing market observations must not be replaced with unrelated market prices.

### 6.5 Payment Analysis

`Payment Delay (Days) = Payment Date − Transaction Date`

The source contains 346 missing payment dates. Payment-delay measures must report coverage and must not treat missing dates as zero-day delays.

Potential measures include average and median payment delay, pending payment count and outstanding payment value, subject to the availability of reliable payment status and amount data.

## 7. Public Market Data Integration

### 7.1 Proposed Workflow

1. Confirm the commodity and public-source identifiers.
2. Verify Rajkot and Gondal APMC market mappings.
3. Define the historical date range and required fields.
4. Retrieve daily minimum, maximum and modal prices and arrivals where available.
5. Validate response schema, dates, units and market identity.
6. Store source metadata and extraction timestamps.
7. Report missing dates and market coverage separately.

### 7.2 Availability and Failure Handling

| Issue | Handling |
|---|---|
| Missing market date | Record a coverage gap; do not impute silently |
| Empty response | Log the missing observation and query parameters |
| Timeout | Retry according to configured policy |
| Invalid response | Flag the batch and prevent unvalidated publication |
| Incorrect market mapping | Hold affected records pending verification |
| Inconsistent price unit | Do not compare until standardized |

Public market extraction and historical coverage remain subject to verification. Market comparisons must be marked unavailable where a valid matching observation cannot be established.

## 8. Technology Architecture

### 8.1 Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| Programming | Python 3.11+ | Processing and pipeline execution |
| Data processing | Pandas / Polars | Cleaning and transformation |
| Validation | Pandera / Great Expectations | Data-quality checks |
| Storage | Parquet | Analytical data storage |
| Query engine | DuckDB | Analytical SQL |
| Dashboard | Streamlit | Interactive reporting |
| Version control | Git and GitHub | Source control and collaboration |
| CI/CD | GitHub Actions | Automated checks and testing |
| Containerization | Docker | Reproducible execution |

Final library selections must comply with the applicable project requirements.

### 8.2 Security and Privacy

- Keep original purchase files outside public version control.
- Exclude farmer names and mobile numbers from analytical outputs.
- Use anonymized identifiers wherever possible.
- Restrict access to source files to authorized team members.
- Prevent personal information from appearing in logs, screenshots and public reports.
- Keep secrets and credentials outside the repository.

## 9. Risks, Dependencies and Open Questions

### 9.1 Key Risks

| ID | Risk | Impact | Mitigation |
|---|---|---|---|
| R01 | Conflicting duplicate transaction IDs | High | Review the 11 conflicting IDs before deduplication |
| R02 | Ambiguous transaction-type labels | High | Confirm purchase and sales mappings |
| R03 | Mixed quantity and rate units | High | Validate conversion rules and preserve originals |
| R04 | Non-numeric or missing moisture values | High | Define approved parsing and exception handling |
| R05 | Missing or ambiguous deduction values | High | Confirm deduction meaning and calculation sequence |
| R06 | Missing public market observations | High | Publish coverage metrics and avoid unsupported substitution |
| R07 | Missing payment dates | Medium | Report payment-date coverage |
| R08 | Personal information exposure | High | Anonymization and access controls |

### 9.2 Pending Client Clarifications

The following items remain unresolved and require further client clarification or verification.

| No. | Clarification Required | Status |
|---|---|---|
| 1 | Are `Purchase`, `PUR` and `Kapas Kharidi` equivalent transaction types? | Pending |
| 2 | How should the 11 conflicting repeated transaction IDs be resolved? | Pending |
| 3 | Should the ₹3,000 rate-classification threshold apply to every transaction type and record? | Pending |
| 4 | Should the benchmark use modal prices for every grade or grade-specific minimum, modal or maximum prices? | Pending |
| 5 | Are payment dates and payment status reliable enough for payment-delay analysis? | Pending verification |
| 6 | 12%  moisture basis approved for market-price normalization | confirmed |
| 7 | What exact moisture-based rate-normalization formula should be applied? | Pending |

The following matters have already been clarified by the client and must be treated as confirmed business rules:

- All rates are standardized onto a single 12% moisture basis for comparison.
- `High` moisture is assigned 12% and flagged.
- Broker commission of 1% is excluded from the procurement rate.
- A `1%` deduction represents 1% of transaction weight.
- Gondal Yard purchases are benchmarked against Gondal APMC.
- Gate purchases are benchmarked against Rajkot APMC.

### 9.3 Implementation Dependencies

- Written confirmation of business rules that affect calculations.
- Verified public market identifiers and data coverage.
- A row-level processing audit generated by the pipeline.
- Approval of privacy and access controls.
- Client review of the reconciliation findings.

## 10. First Implementation Slice and Acceptance Criteria

### 10.1 Scope

1. Inventory all twelve monthly source files.
2. Load all 4,235 source rows while retaining file and row lineage.
3. Standardize transaction dates, types, units and numeric fields.
4. Review duplicate transaction identifiers, especially the 11 conflicting IDs.
5. Generate source-to-output monthly reconciliation.
6. Produce a data-quality exception report.
7. Process one agreed public market data slice after market mapping is verified.

### 10.2 Acceptance Criteria

| ID | Acceptance criterion | Expected result |
|---|---|---|
| AC01 | Source inventory | All 12 files identified and readable |
| AC02 | Source row count | 4,235 source rows accounted for |
| AC03 | Row traceability | Every staged row retains source file and row number |
| AC04 | Processing status | Every source row has exactly one status |
| AC05 | Reconciliation | Monthly difference equals zero |
| AC06 | Duplicate review | Duplicate and conflicting IDs documented and dispositioned |
| AC07 | Validation | Missing, invalid and ambiguous values reported |
| AC08 | Privacy | Names and mobile numbers excluded from analytical outputs |
| AC09 | Market integration | One approved market-data slice validated |
| AC10 | Auditability | Corrections and exclusions traceable to source rows |

### 10.3 Approval Gate

Development beyond the agreed first implementation slice remains subject to client review and written approval. Changes to approved business rules or scope must be documented before implementation.

## 11. Document Approval and Change Management

### 11.1 Review Status

| Activity | Status |
|---|---|
| Technical design preparation | Draft prepared |
| Source-level reconciliation | Completed for supplied archive |
| Client review | Pending |
| Written client approval | Pending |
| Approval date | To be recorded |

### 11.2 Change Management

All client-requested changes must be documented with their expected impact, effort and risk. Approved decisions affecting calculations, source treatment or dashboard measures must be reflected in this document and the repository decision log.

## 12. Decision Log

| ID | Date | Topic | Confirmed Rule | Approved By |
|---|---|---|---|---|
| D01 | 18 Dec 2026 | Moisture basis & `High` | All rates are put on one **12% moisture basis** for comparison (superseding the earlier 8% draft). Rows marked `High` moisture use **12%** and are flagged (`moisture_assumed_high = True`). | Hetal Patel |
| D02 | 18 Dec 2026 | Broker purchases | Use the same market-comparison methodology as farmer purchases. The **1% broker commission** is not part of the price and is excluded from the rate. | Hetal Patel |
| D03 | 18 Dec 2026 | `1%` deduction | Treat `"1%"` in `DEDUCTION_KG` as **1% of weight** (`Gross Purchase Weight × 1 / 100`). | Hetal Patel |
| D04 | 18 Dec 2026 | Benchmark APMC mapping | Use **Gondal APMC** for purchases at the **Gondal yard**, and **Rajkot APMC** for **gate purchases**. | Hetal Patel | D05 | 20 Dec 2026 | Quantity Unit Standard & Anonymization | Standard clean unit: `quintal` (`1 man = 20 kg = 0.2 quintal`, `1 kg = 0.01 quintal`, `1 quintal = 100 kg`). Other source units (`Man`, `Kg`, `Qtl`) map to `quintal`; farmer IDs use `F001+` codes with no PII in logs/repo. | Kunal Tiwari |
---

## 13. Client Measures Implementation Mapping (Week 3)

| Measure / Requirement | SQL File | Output Table(s) / Column(s) | Notes |
|---|---|---|---|
| Moisture-adjusted pricing & deduction check (R12, R16–R17) | `sql/client_measures.sql` | `measure_r12_moisture_adjusted` (`deduction_variance_kg`) | Follows D01 (12% basis & `moisture_assumed_high`), D03, and D05 |
| Market price gap & total cost vs benchmark (R13) | `sql/client_measures.sql` | `measure_r13_rajkot_gap`, `measure_r13_weekly_summary` | Uses D04 location-to-APMC mapping (Gondal Yard vs Gate) |
| Payment delays (R14) | `sql/client_measures.sql` | `measure_r14_payment_delays` | Excludes missing `PAY_DATE` rows from delay math |
| Volume by week & village (R15) | `sql/client_measures.sql` | `measure_r15_volume_week_village` | Masked farmer/party codes only |

**End of Document**
