@echo off
echo ===================================================
echo 🚀 SOUGUI.TN - AUTOMATED GITHUB PUSH
echo ===================================================
echo.

:: Initialisation Git
git init

:: Ajout des fichiers
echo [+] Ajout des fichiers...
git add .

:: Premier Commit
echo [+] Creation du commit...
git commit -m "🚀 FINAL RELEASE: Full-stack AI E-Commerce Ecosystem with Complete MLOps Pipeline and Documentation"

:: Branche principale
echo [+] Configuration de la branche main...
git branch -M main

:: Configuration du Remote
echo [+] Configuration du repository distant...
git remote remove origin >nul 2>&1
git remote add origin https://github.com/mohbenkhebbab/-Industrial-Grade-AI-E-Commerce-Ecosystem.git

:: Push
echo.
echo ===================================================
echo 📤 ENVOI VERS GITHUB... (Une authentification peut etre demandee)
echo ===================================================
git push -u origin main

echo.
echo Finalise ! Verifiez votre repository sur GitHub.
pause
