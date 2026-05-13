import os
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.providers.common.sql.operators.sql import SQLExecuteQueryOperator
from airflow.utils.task_group import TaskGroup

# Base directory for Talend jobs
DAG_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_TALEND_PATH = os.path.join(os.path.dirname(DAG_DIR), "talend_jobs")
JAVA_HOME_ENV = os.environ.copy()

def on_failure_callback(context):
    """
    Phase 4: Audit Callback
    Logs a specialized audit event when a task fails.
    """
    ti = context.get('task_instance')
    task_id = ti.task_id
    dag_id = ti.dag_id
    error_msg = context.get('exception')
    print(f"🚨 [AUDIT ALERT] Task '{task_id}' in DAG '{dag_id}' FAILED.")
    print(f"📝 Error Details: {error_msg}")

default_args = {
    'owner': 'khaled',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
    'on_failure_callback': on_failure_callback,
}

with DAG(
    'talend_etl_pipeline',
    default_args=default_args,
    description='Auditable ETL pipeline for Talend Jobs (Copy -> Dim -> FACT)',
    schedule_interval='0 2 * * *',
    start_date=datetime(2026, 4, 1),
    catchup=False,
    template_searchpath=[BASE_TALEND_PATH],
    tags=['talend', 'audit', 'dwh'],
) as dag:

    # 1. Phase 3: Idempotency - Pre-Audit & Clean
    # Checks state and then cleans to ensure no duplicates
    audit_pre_check = SQLExecuteQueryOperator(
        task_id='audit_pre_check_count',
        conn_id='ssms_dwh',
        sql="SELECT COUNT(*) as initial_count FROM FACT_ACTIVITE;",
        do_xcom_push=True,
    )

    clean_fact_table = SQLExecuteQueryOperator(
        task_id='clean_fact_table',
        conn_id='ssms_dwh',
        # Corrected: Use 'Date_PK' and 'Date' columns as found in Talend metadata
        sql="DELETE FROM FACT_ACTIVITE WHERE FK_Date IN (SELECT Date_PK FROM Dim_Date WHERE Date = '{{ ds }}');",
    )

    # 2. Phase 2 & 4: Workflow with Task Group (Visual Audit)
    with TaskGroup(group_id='talend_execution_layer') as talend_jobs:
        
        copy_task = BashOperator(
            task_id='run_job_master_copy',
            bash_command=f'{BASE_TALEND_PATH}/Job_Master_Copy/Job_Master_Copy_run.sh ',
            cwd=f'{BASE_TALEND_PATH}/Job_Master_Copy',
            env=JAVA_HOME_ENV,
        )

        dim_task = BashOperator(
            task_id='run_job_master_dimension',
            bash_command=f'{BASE_TALEND_PATH}/job_Master_Dimension/job_Master_Dimension_run.sh ',
            cwd=f'{BASE_TALEND_PATH}/job_Master_Dimension',
            env=JAVA_HOME_ENV,
        )

        fact_task = BashOperator(
            task_id='run_job_master_fact',
            bash_command=f'{BASE_TALEND_PATH}/job_Master_FACT/job_Master_FACT_run.sh ',
            cwd=f'{BASE_TALEND_PATH}/job_Master_FACT',
            env=JAVA_HOME_ENV,
        )

        copy_task >> dim_task >> fact_task

    # 3. Phase 4: Data Quality Audit (Post-Load Integrity)
    audit_post_check = SQLExecuteQueryOperator(
        task_id='audit_post_load_integrity',
        conn_id='ssms_dwh',
        sql="SELECT COUNT(*) FROM FACT_ACTIVITE WHERE FK_Date IS NOT NULL;",
    )

    # 4. Phase 5: Trigger n8n ML Pipeline
    trigger_n8n_ml_pipeline = BashOperator(
        task_id='trigger_n8n_ml_pipeline',
        # Call the n8n production webhook URL
        bash_command='curl -X POST http://n8n:5678/webhook/ml-trigger',
    )

    # Dependencies: Pre-Audit -> Clean -> Processing -> Post-Audit -> Trigger
    audit_pre_check >> clean_fact_table >> talend_jobs >> audit_post_check >> trigger_n8n_ml_pipeline
