@echo off
set "PROJECT_ROOT=%~dp0"
cd /d "%PROJECT_ROOT%"
echo Starting Esprit-PI E-Commerce Project...

:: 1. Start Angular Frontend
echo Starting Angular Frontend...
cd /d "%PROJECT_ROOT%angular-frontend"
start cmd /k "npm start"

:: 2. Start Django Backoffice
echo Starting Django Backoffice...
cd /d "%PROJECT_ROOT%django_backoffice"
start cmd /k "python manage.py runserver 8001"

:: 3. Start Streamlit Dashboard
echo Starting Streamlit Dashboard...
cd /d "%PROJECT_ROOT%"
start cmd /k "streamlit run app.py"

:: 4. Start MLOps API (Port 8000)
echo Starting MLOps API...
cd /d "%PROJECT_ROOT%mlops_workshop"
start cmd /k "python api.py"

:: 5. Start Airflow/Docker (Optional)
echo Starting Airflow/Docker Orchestration...
cd /d "%PROJECT_ROOT%E_Commerce__airflow_Orchestration"
start cmd /k "docker-compose up"

cd /d "%PROJECT_ROOT%"
echo All services are launching in separate windows.
pause

echo All services are launching in separate windows.
pause
