from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime

with DAG(
    dag_id='test_airflow',
    start_date=datetime(2024, 1, 1),
    schedule_interval=None,
    catchup=False,
) as dag:
    tache = BashOperator(
        task_id='afficher_date',
        bash_command='echo "Airflow fonctionne, la date est $(date)"'
    )
    tache