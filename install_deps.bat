@echo off
cd /d "%~dp0"
echo Installing dependencies for Esprit-PI E-Commerce Project...

:: 1. Root Python Deps
echo Installing root Python dependencies...
python -m pip install -r requirements.txt

:: 2. Angular Deps (with cleanup)
echo Installing Angular dependencies...
cd angular-frontend
if exist node_modules (
    echo Cleaning old node_modules...
    rmdir /s /q node_modules
)
npm install
cd ..

:: 3. Django Migrations
echo Running Django migrations...
cd django_backoffice
python manage.py migrate
cd ..

echo Installation complete! You can now run start_all.bat.
pause
