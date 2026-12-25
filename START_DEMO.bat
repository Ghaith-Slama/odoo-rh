@echo off
echo ============================================
echo STARTING ODOO FOR DEMO
echo ============================================
echo.

echo Starting Docker containers...
docker-compose up -d

echo.
echo Waiting 30 seconds for Odoo to start...
timeout /t 30 /nobreak

echo.
echo ============================================
echo DEMO READY!
echo ============================================
echo.
echo Open browser: http://localhost:8069
echo Login: admin / admin
echo Navigate: HR Management -^> Dashboard
echo.
echo Press any key to view container status...
pause

docker ps

echo.
echo Press any key to close...
pause
