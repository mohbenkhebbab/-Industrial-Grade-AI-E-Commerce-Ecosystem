#!/bin/bash
# Description: Start Airflow Webserver and Scheduler
# Author: Antigravity

PROJECT_DIR=$(pwd)
export AIRFLOW_HOME="${PROJECT_DIR}/airflow_home"

source venv/bin/activate

echo "🚀 Starting Airflow Webserver..."
./venv/bin/airflow webserver --port 8080 -D

echo "📅 Starting Airflow Scheduler..."
./venv/bin/airflow scheduler -D

echo "✅ Airflow processes started in background."
echo "🌐 Visit: http://localhost:8080"
echo "🪵 Logs are in ${AIRFLOW_HOME}/logs"
