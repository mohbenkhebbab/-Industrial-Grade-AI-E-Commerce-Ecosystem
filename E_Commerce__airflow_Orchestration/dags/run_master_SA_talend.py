from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime
import subprocess

def run_talend_script():
    job_dir = '/opt/airflow/scripts/Job_Master_Copy_0.1'
    result = subprocess.run(
        ['bash', '-c', f'cd {job_dir} && bash Job_Master_Copy_run.sh'],
        capture_output=True,
        text=True
    )
    if result.returncode != 0:
        raise Exception(f"Script failed with error: {result.stderr}\n{result.stdout}")
    print(result.stdout)

with DAG(
    dag_id='run_master_talend',
    start_date=datetime(2024, 1, 1),
    schedule_interval=None,
    catchup=False,
) as dag:

    lance_master = PythonOperator(
        task_id='master_job_talend',
        python_callable=run_talend_script,
    )