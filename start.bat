@echo off
setlocal
cd /d "%~dp0"

if not exist "venv\Scripts\python.exe" (
    echo [ERROR] Virtual environment not found at "%~dp0venv\Scripts\python.exe".
    pause
    exit /b 1
)

echo ============================================================
echo   Starting DASCAIN ^& InSync Local Server (Port 9000)
echo ============================================================
echo.
echo   Note: First startup takes ~60-90 seconds while Django loads.
echo   Once "Starting development server at http://127.0.0.1:9000/"
echo   appears below, open any of these in your browser:
echo.
echo     * DASCAIN Website : http://127.0.0.1:9000/
echo     * InSync Landing  : http://127.0.0.1:9000/insync
echo     * InSync Login    : http://127.0.0.1:9000/login
echo     * Django Admin    : http://127.0.0.1:9000/admin/
echo.
echo   Press Ctrl+C to stop the server.
echo ============================================================
echo.

.\venv\Scripts\python.exe manage.py runserver 9000
pause
