import os
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.utils.task_group import TaskGroup

# Base directory for Talend jobs (relative to project root)
DAG_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_TALEND_PATH = os.path.join(os.path.dirname(DAG_DIR), "talend_jobs")
JAVA_HOME_ENV = os.environ.copy()
# ---------------------

default_args = {
    'owner': 'khaled',
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    'talend_etl_granular',
    default_args=default_args,
    description='Granular ETL pipeline using TaskGroups for better monitoring',
    schedule_interval='@daily',
    start_date=datetime(2026, 4, 1),
    catchup=False,
    tags=['talend', 'granular'],
) as dag:

    with TaskGroup("staging_layer", tooltip="Raw Data Copy Tasks") as staging:
        copy_job = BashOperator(
            task_id='run_copy_master',
            bash_command=f'{BASE_TALEND_PATH}/Job_Master_Copy/Job_Master_Copy_run.sh ',
            cwd=f'{BASE_TALEND_PATH}/Job_Master_Copy',
            env=JAVA_HOME_ENV,
        )

    with TaskGroup("dimension_layer", tooltip="DWH Dimension Loading") as dimensions:
        dim_job = BashOperator(
            task_id='run_dim_master',
            bash_command=f'{BASE_TALEND_PATH}/job_Master_Dimension/job_Master_Dimension_run.sh ',
            cwd=f'{BASE_TALEND_PATH}/job_Master_Dimension',
            env=JAVA_HOME_ENV,
        )

    with TaskGroup("fact_layer", tooltip="DWH Fact Loading") as facts:
        fact_job = BashOperator(
            task_id='run_fact_master',
            bash_command=f'{BASE_TALEND_PATH}/job_Master_FACT/job_Master_FACT_run.sh ',
            cwd=f'{BASE_TALEND_PATH}/job_Master_FACT',
            env=JAVA_HOME_ENV,
        )

    # Cross-group dependencies
    staging >> dimensions >> facts

