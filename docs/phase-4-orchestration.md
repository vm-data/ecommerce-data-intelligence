# Phase 4 — Data Transformation & Orchestration

## Overview

Phase 4 introduces dbt Core for data transformation and Apache Airflow
for workflow orchestration in the Olist E-Commerce Data Intelligence
Platform.

The objective is to build a repeatable pipeline connecting source
validation, PostgreSQL ingestion, raw-data validation, and dbt
transformations.

## Architecture

The project uses the following architecture:

- **Apache Airflow 3.4.0:** Workflow orchestration.
- **Python project environment:** Isolated `.venv` containing ingestion,
  storage, and dbt dependencies.
- **Airflow environment:** Separate virtual environment at
  `~/.venvs/ecommerce-airflow`.
- **PostgreSQL 17:** Relational warehouse.
- **PGSTY Silo:** S3-compatible object storage for raw source files.
- **dbt Core:** SQL-based transformations and data quality tests.
- **SQLite:** Airflow metadata database for local development.

Airflow executes project scripts and dbt commands as subprocesses.
This keeps Airflow dependencies isolated from project dependencies
and avoids adding another Docker service.

## Pipeline DAG

DAG ID: `ecommerce_data_pipeline`

Schedule: Manual trigger (`schedule=None`)

Maximum concurrent DAG runs: 1

The DAG contains four sequential tasks:

1. `validate_source_files`
   - Executes `scripts/run_ingestion.py`.
   - Validates the expected local Olist CSV files.
   - Generates ingestion metadata.

2. `load_raw_tables`
   - Executes `scripts/load_raw_data.py`.
   - Loads the nine datasets into PostgreSQL's `raw` schema.
   - Replaces existing table contents before loading.

3. `validate_raw_tables`
   - Executes `scripts/validate_raw_tables.py`.
   - Checks that all nine expected raw tables exist.
   - Checks that every table contains rows.
   - Reports individual and total row counts.

4. `build_dbt_models`
   - Executes `dbt build`.
   - Builds staging, intermediate, and mart models.
   - Runs the configured dbt data quality tests.

## Data validation

The raw layer contains nine tables:

- customers
- geolocation
- order_items
- order_payments
- order_reviews
- orders
- products
- sellers
- product_category_name_translation

The validated dataset contains 1,550,922 rows.

## Running Airflow locally

Activate the dedicated Airflow environment:

```bash
source ~/.venvs/ecommerce-airflow/bin/activate
```

Configure Airflow:

```bash
export AIRFLOW_HOME="$HOME/.local/share/airflow/ecommerce-data-intelligence"
export AIRFLOW__CORE__DAGS_FOLDER="$HOME/ecommerce-data-intelligence/airflow/dags"
```

Start Airflow:

```bash
airflow standalone
```

Open the web interface:

http://localhost:8080

The DAG is manually triggered. It does not run on a recurring schedule.

## Important operational considerations

- Keep the Airflow and project Python environments separate.
- PostgreSQL and Silo continue running through the existing Docker Compose
  configuration.
- The raw loader truncates and reloads each raw table.
- Each table load is transactional individually; the complete nine-table
  load is not one global transaction.
- Do not blindly retry a failed raw-loading task. Inspect the affected
  tables and task logs first.
- SQLite is suitable for this local development setup, not production
  Airflow deployments.
- The pipeline currently reads source CSVs from the local project
  directory. It does not download them from Silo during execution.

## Phase 4 outcome

The dbt transformation layer and analytical marts have been built and
validated. Airflow successfully orchestrated source validation, raw
loading, raw-table validation, and dbt transformation in one pipeline.

This completes the core implementation of Phase 4.
