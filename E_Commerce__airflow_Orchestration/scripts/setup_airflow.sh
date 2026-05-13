#!/bin/bash
# Description: Fixed Setup for Apache Airflow on WSL/Ubuntu
set -e

AIRFLOW_VERSION="2.10.4"
PYTHON_VERSION=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
CONSTRAINT_URL="https://raw.githubusercontent.com/apache/airflow/constraints-${AIRFLOW_VERSION}/constraints-${PYTHON_VERSION}.txt"
PROJECT_DIR=$(pwd)
export AIRFLOW_HOME="${PROJECT_DIR}/airflow_home"

echo "🚀 Starting Airflow Fix (Target: ${AIRFLOW_VERSION}, Python: ${PYTHON_VERSION})"

# 1. System Dependencies
sudo apt-get update
sudo apt-get install -y --no-install-recommends unixodbc-dev openjdk-11-jdk-headless python3-venv

# 2. Virtual Environment
echo "🐍 Rebuilding virtual environment..."
rm -rf venv
python3 -m venv venv
source venv/bin/activate

# 3. Targeted Installation
echo "📥 Installing Airflow with strict constraints..."
pip install --upgrade pip
# We force SQLAlchemy < 1.5 to avoid the conflict you saw
pip install "SQLAlchemy<1.5" 
pip install "apache-airflow==${AIRFLOW_VERSION}" --constraint "${CONSTRAINT_URL}"
pip install "apache-airflow-providers-microsoft-mssql"

# 4. Initialize using full path to binary
echo "🗄️ Initializing Airflow Database..."
mkdir -p "${AIRFLOW_HOME}"
./venv/bin/airflow db init

# 5. Create Admin User
./venv/bin/airflow users create \
    --username admin --firstname admin --lastname admin \
    --role Admin --email admin@example.com --password admin

echo "✅ Setup Complete!"
echo "👉 Run './scripts/start_airflow.sh' to begin."

