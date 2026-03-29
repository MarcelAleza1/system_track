@echo off
REM Script de démarrage rapide pour Windows

echo 🚀 Demarrage du Geolocation Tracking System...
echo.

REM Verifier Docker
where docker >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Docker n'est pas installe. Veuillez installer Docker et Docker Compose.
    pause
    exit /b 1
)

echo ✅ Docker detecte
echo.

REM Demarrer les services
echo 📦 Demarrage des services...
docker-compose up -d

REM Attendre le demarrage de PostgreSQL
echo ⏳ Attente du demarrage de PostgreSQL...
timeout /t 10

REM Initialiser la base de donnees
echo 🔧 Initialisation de la base de donnees...
docker-compose exec -T backend python init_db.py

echo.
echo ✅ Systeme demarré avec succes!
echo.
echo 🌐 Accédez à l'application:
echo    Frontend: http://localhost:5173
echo    Backend API: http://localhost:8000
echo    API Docs: http://localhost:8000/docs
echo.
echo 🔐 Identifiants de test:
echo    Username: admin
echo    Password: admin123
echo.
echo 📱 Numéros de téléphone à tester:
echo    +33612345678
echo    +33687654321
echo    +33645678901
echo.
echo ❌ Pour arreter: docker-compose down
echo.
pause
