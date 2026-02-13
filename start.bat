@echo off
REM Script de démarrage pour Windows - AIAFS Monitor V1.0

echo.
echo ======================================
echo AIAFS Monitor V1.0 - Demarage Windows
echo ======================================
echo.

REM Vérifier si Python est installé
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERREUR] Python n'est pas installé ou non dans le PATH
    exit /b 1
)

REM Vérifier si Node.js est installé
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERREUR] Node.js n'est pas installé ou non dans le PATH
    exit /b 1
)

REM Démarrer le backend dans une nouvelle fenêtre
echo Demarrage du Backend FastAPI...
start "AIAFS Monitor - Backend" cmd /k "cd backend && python app.py"
timeout /t 3 /nobreak

REM Démarrer le frontend dans une nouvelle fenêtre
echo Demarrage du Frontend React...
start "AIAFS Monitor - Frontend" cmd /k "cd frontend && npm start"

echo.
echo ======================================
echo Services demarres avec succes!
echo ======================================
echo.
echo API: http://localhost:8000
echo Docs API: http://localhost:8000/api/docs
echo Frontend: http://localhost:3000
echo.
echo Fermer les fenêtres de terminal pour arrêter les services
echo.
pause
