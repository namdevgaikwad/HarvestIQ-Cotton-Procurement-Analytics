# HarvestIQ – Week 3 task 3 Technical Progress Report

## Market Data and Clean Tables

**Project:** HarvestIQ – Cotton Procurement Analytics
**Organization:** LogicVeda Technologies
**Client:** Saurashtra Cotton Ginning and Pressing Pvt. Ltd.
**Reporting Period:** 26 December 2026 – 1 January 2027
**Technology:** Python, SQL and DuckDB
**Status:** Implementation and initial SQL validation completed

---

## 1. Executive Summary

During Week 3, the primary objective was to establish a documented SQL-based foundation for procurement data analysis and market-channel integration.

The work focused on creating and executing SQL scripts in DuckDB to prepare clean procurement tables and integrate Gondal market-channel classification.

The implementation also included reviewing SQL measure definitions to ensure that business measures such as price gap and payment delay are defined centrally rather than unnecessarily duplicated across SQL files.

Two SQL scripts were successfully executed against the project DuckDB database. The execution completed without errors, and the expected procurement tables and Gondal integration views were available afterward.

---

## 2. Objectives

The key objectives for Week 3 were:

1. Create documented SQL files for procurement data cleaning.
2. Build clean procurement tables using DuckDB.
3. Integrate Gondal yard and gate procurement channels through SQL views.
4. Review business measure definitions to avoid duplicate calculations.
5. Verify successful SQL execution and database object creation.

---

## 3. Work Completed

### 3.1 SQL-Based Procurement Cleaning

**File:** `sql/01_clean_transactions.sql`

A dedicated SQL script was used to establish the procurement cleaning layer.

The script creates the following tables:

- `source_procurement`: Stores the procurement source data loaded into the SQL processing layer.
- `cleaned_procurement`: Stores the output of the SQL cleaning and transformation logic.

The SQL file includes header comments describing its purpose and implementation.

Both tables were successfully created in DuckDB.

### 3.2 Gondal Market-Channel Integration

**File:** `sql/gondal_yard_gate_split.sql`

A separate SQL script was implemented to support Gondal procurement channel integration.

It creates two analytical views:

- `v_gondal_yard_gate_split`: Provides the Gondal yard and gate procurement split.
- `v_gondal_channel_summary`: Provides a summary of procurement across the identified channels.

This separation allows procurement activity to be analyzed by channel without unnecessarily duplicating the underlying procurement records.

The script was successfully executed in DuckDB, and both views were created.

### 3.3 Centralized Business Measure Review

**File:** `sql/client_measures.sql`

The existing client-measures SQL file was reviewed without modifying its contents.

The review covered the following business measures:

| Requirement | Business measure                          |
| ----------- | ----------------------------------------- |
| R12         | Moisture-adjusted purchase price          |
| R13         | Price gap against market benchmark        |
| R14         | Payment delay in days                     |
| R15         | Purchase volume by week and village       |
| R16–R17     | Moisture deduction and deduction variance |

A repository-wide SQL definition search was performed to check the number of table definitions associated with these measures.

Each listed measure had one corresponding SQL table definition.

This supports centralized measure implementation and reduces the risk of inconsistent calculations across different SQL files.

**Note:** The client-measures SQL file was reviewed but was not executed as part of this Week 3 execution. Its existing implementation was preserved.

---

## 4. DuckDB Execution and Results

The two SQL scripts were executed sequentially using Python and the DuckDB database connection.

**Database:** `data/harvestiq.duckdb`

### Execution results

| SQL file                     | Execution result |
| ---------------------------- | ---------------- |
| `01_clean_transactions.sql`  | Successful       |
| `gondal_yard_gate_split.sql` | Successful       |

Both scripts completed without SQL execution errors.

### Database objects verified

The following objects were visible in the DuckDB database after execution:

| Database object            | Type       |
| -------------------------- | ---------- |
| `source_procurement`       | Base Table |
| `cleaned_procurement`      | Base Table |
| `raw_client_purchases`     | Base Table |
| `set_aside_rows`           | Base Table |
| `v_gondal_yard_gate_split` | View       |
| `v_gondal_channel_summary` | View       |

### Procurement record counts

| Table                 | Records |
| --------------------- | ------: |
| `source_procurement`  |   3,859 |
| `cleaned_procurement` |   3,859 |

The matching record counts confirm that the SQL execution retained the same number of records in the source and cleaned procurement tables.

This count comparison alone does not establish that every individual cleaning rule has passed detailed data-quality validation.

---

## 5. Acceptance Criteria Review

The Week 3 task specified three primary acceptance criteria.

| Acceptance criterion                                                     | Result             | Evidence                               |
| ------------------------------------------------------------------------ | ------------------ | -------------------------------------- |
| Clean tables are built through documented SQL files with header comments | Completed          | SQL files reviewed                     |
| Each business measure is defined in one place                            | Completed          | SQL definition search                  |
| SQL execution creates clean DuckDB tables without errors                 | Execution verified | Both SQL scripts executed successfully |

**Build-command clarification:** The two SQL scripts were executed directly through Python. A separate centralized build command was not identified in the repository during this review. Therefore, execution through a dedicated build command has not been independently verified.

---

## 6. Files and Components Involved

| Repository component             | Purpose                              |
| -------------------------------- | ------------------------------------ |
| `sql/01_clean_transactions.sql`  | Procurement cleaning                 |
| `sql/gondal_yard_gate_split.sql` | Gondal channel integration           |
| `sql/client_measures.sql`        | Centralized client business measures |
| `data/harvestiq.duckdb`          | DuckDB analytical database           |

The existing client-measures SQL implementation was preserved. No unnecessary changes were made to that file.

---

## 7. Technical Outcome

The Week 3 implementation established the following:

1. Documented SQL scripts are available for procurement cleaning and Gondal channel integration.
2. Procurement source and cleaned tables were successfully created in DuckDB.
3. Gondal yard/gate analytical views were successfully created.
4. Business measure definitions were reviewed for duplicate table definitions.
5. SQL execution was completed without errors.
6. Existing client-measures implementation was preserved.

---

## 8. Conclusion

Week 3 established an important part of the HarvestIQ analytical data foundation.

The procurement cleaning and Gondal market-channel SQL scripts were successfully executed, and the expected database objects were created.

The review of centralized business measure definitions also provided evidence that the identified client measures have individual SQL definitions rather than duplicated table definitions.

The direct SQL execution and initial database checks are complete. Verification through a centralized build command remains outstanding if that is required by the project acceptance process.

**Overall conclusion:** The core SQL implementation and initial execution checks for the Week 3 Market Data and Clean Tables task have been completed successfully.
