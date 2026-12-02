from pathlib import Path
import subprocess

import pendulum
from airflow.sdk import dag, task


PROJECT_ROOT = Path(__file__).resolve().parents[2]

PROJECT_PYTHON = PROJECT_ROOT / ".venv" / "bin" / "python"
PROJECT_DBT = PROJECT_ROOT / ".venv" / "bin" / "dbt"

DBT_PROJECT_DIR = PROJECT_ROOT / "dbt" / "ecommerce_analytics"


def run_project_command(command):
    """Execute a command using the project's isolated environment."""
    subprocess.run(
        [str(part) for part in command],
        cwd=PROJECT_ROOT,
        check=True,
    )


@dag(
    dag_id="ecommerce_data_pipeline",
    description="Validate, load, and transform the Olist e-commerce dataset",
    schedule=None,
    start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
    catchup=False,
    max_active_runs=1,
    default_args={
        "owner": "data-engineering",
        "retries": 0,
    },
    tags=["olist", "ingestion", "dbt"],
)
def ecommerce_data_pipeline():

    @task
    def validate_source_files():
        run_project_command([
            PROJECT_PYTHON,
            "scripts/run_ingestion.py",
        ])

    @task
    def load_raw_tables():
        run_project_command([
            PROJECT_PYTHON,
            "scripts/load_raw_data.py",
        ])

    @task
    def validate_raw_tables():
        run_project_command([
            PROJECT_PYTHON,
            "scripts/validate_raw_tables.py",
        ])

    @task
    def build_dbt_models():
        run_project_command([
            PROJECT_DBT,
            "build",
            "--project-dir",
            DBT_PROJECT_DIR,
        ])

    source_validation = validate_source_files()
    raw_loading = load_raw_tables()
    raw_validation = validate_raw_tables()
    dbt_build = build_dbt_models()

    source_validation >> raw_loading >> raw_validation >> dbt_build


ecommerce_data_pipeline()
