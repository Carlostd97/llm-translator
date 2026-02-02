@echo off
echo ============================================
echo Building and Running LLM Translator
echo ============================================
echo.

echo Cleaning up...
docker-compose down

echo.
echo Building Docker image (this may take 5-10 minutes)...
docker-compose build

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ============================================
    echo BUILD FAILED!
    echo ============================================
    echo.
    echo Please make sure you configured Docker Desktop DNS:
    echo 1. Open Docker Desktop Settings
    echo 2. Go to Docker Engine
    echo 3. Add this configuration:
    echo    {
    echo      "dns": ["8.8.8.8", "8.8.4.4"]
    echo    }
    echo 4. Click Apply ^& Restart
    echo 5. Run this script again
    echo.
    echo See DOCKER_FIX.md for more details
    pause
    exit /b 1
)

echo.
echo ============================================
echo BUILD SUCCESSFUL!
echo ============================================
echo.
echo Starting application...
echo Access it at: http://localhost:8501
echo.
echo Press Ctrl+C to stop
echo.
docker-compose up
