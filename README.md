# Data-Engineering

# 1.Retail Banking Medallion Lakehouse Pipeline (PySpark & Delta Lake)

End-to-end batch ETL pipeline implementing a **Bronze → Silver → Gold** lakehouse architecture for retail banking transaction data, complete with data quality quarantine routing, POPIA-aligned ID masking, Star Schema dimensional modeling, and automated `pytest` + GitHub Actions checks.

## Architecture Overview
- **Bronze Layer:** Raw CSV ingestion into Delta Lake tables with `_batch_id`, `_source_system`, and `_ingested_at` audit columns.
- **Silver Layer:** Deduplication, strict data typing, South African ID masking, and automated data quality checks that route invalid rows to a `quarantine/transactions_invalid` Delta table.
- **Gold Layer:** Star Schema (`dim_customer`, `dim_branch`, `fact_transactions`) partitioned by `txn_date` for downstream BI/analytics reporting.

## Quickstart
1. Ensure **Java 17** and **Python 3.10+** are installed.
2. Install packages:
   ```bash
   pip install -r requirements.txt
# 2.Automated Data Quality & Governance Framework (Python, Pytest & CI/CD)

A Test-Driven Development (TDD) data validation and governance engine that enforces schema contracts, checks non-null and domain rules, isolates bad records into a quarantine audit log, records run metrics, and runs automatically in GitHub Actions.

## Quickstart
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
# 3.Real-Time Payment Stream & Reconciliation Engine

Simulates real-time payment stream events and external switch settlements, runs SQL-based reconciliation rules to isolate missing settlements, amount mismatches, and unmatched items, and logs settlement SLA metrics for operational support.

## Quickstart
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
