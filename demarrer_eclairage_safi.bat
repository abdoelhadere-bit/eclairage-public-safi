@echo off
title Lancement - Eclairage Public Safi
chcp 65001 > nul
echo ==============================================================
echo    DEMARRAGE DU SYSTEME D'ECLAIRAGE PUBLIC - COMMUNE DE SAFI
echo ==============================================================
echo.

cd /d "%~dp0"

echo [1/2] Demarrage du Backend (FastAPI sur http://localhost:8005)...
start "Backend Safi EP" /min cmd /c "cd /d "%~dp0backend" && .\.venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8005"

timeout /t 2 /nobreak > nul

echo [2/2] Demarrage du Frontend (React sur http://localhost:3000)...
start "Frontend Safi EP" /min cmd /c "cd /d "%~dp0frontend" && pnpm run dev --host 0.0.0.0 --port 3000"

timeout /t 2 /nobreak > nul

echo.
echo ==============================================================
echo    APPLICATION PRETE !
echo    Ouverture automatique dans votre navigateur...
echo ==============================================================
echo.
echo Identifiants de connexion :
echo   - Utilisateur : admin
echo   - Mot de passe : SafiEclairage2026!
echo.

start http://localhost:3000
pause



