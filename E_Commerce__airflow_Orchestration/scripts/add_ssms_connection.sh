#!/bin/bash
# Description: Add MSSQL connection to Airflow
# Author: Antigravity

# --- CONFIGURATION ---
CONN_ID="ssms_dwh"
CONN_TYPE="mssql"
# For WSL2, using the Windows hostname or the IP of the host is required.
# 'localhost' may not work depending on your SQL Server configuration.
CONN_HOST="GEORGE\MSSQLSERVER03"
CONN_SCHEMA="DWH_Artisanat"
CONN_LOGIN="sa3"
CONN_PASSWORD="sa@123"  # ⚠️ UPDATE THIS
CONN_PORT="1433"
CONN_EXTRA='{"instance": "MSSQLSERVER03"}'
# ---------------------

PROJECT_DIR=$(pwd)
export AIRFLOW_HOME="${PROJECT_DIR}/airflow_home"
source venv/bin/activate

echo "🔗 Adding Airflow Connection: ${CONN_ID}..."

# Delete if exists first to avoid error on rerun
airflow connections delete "$CONN_ID" || true

airflow connections add "$CONN_ID" \
    --conn-type "$CONN_TYPE" \
    --conn-host "$CONN_HOST" \
    --conn-login "$CONN_LOGIN" \
    --conn-password "$CONN_PASSWORD" \
    --conn-schema "$CONN_SCHEMA" \
    --conn-port "$CONN_PORT" \
    --conn-extra "$CONN_EXTRA"

echo "✅ Connection '${CONN_ID}' added successfully."
echo "💡 Tip: You can test this in the Airflow UI under Admin -> Connections."
