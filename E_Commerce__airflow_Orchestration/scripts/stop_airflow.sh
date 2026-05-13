#!/bin/bash
# Description: Shutdown all Airflow processes
# Author: Antigravity

echo "🛑 Stopping Airflow..."

# Logic to find and kill airflow processes
PIDS=$(ps aux | grep "airflow" | grep -v grep | awk '{print $2}')

if [ -z "$PIDS" ]; then
    echo "ℹ️ No Airflow processes found."
else
    echo "Stopping PIDs: $PIDS"
    kill $PIDS
    sleep 2
    # Force kill if still running
    PIDS_REMAINING=$(ps aux | grep "airflow" | grep -v grep | awk '{print $2}')
    if [ ! -z "$PIDS_REMAINING" ]; then
        echo "⚠️ Force stopping remaining processes: $PIDS_REMAINING"
        kill -9 $PIDS_REMAINING
    fi
    echo "✅ Airflow stopped."
fi
