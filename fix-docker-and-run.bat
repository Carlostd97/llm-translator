@echo off
echo ================================================
echo Docker DNS Fix and Build Script
echo ================================================
echo.

echo Step 1: Stopping all containers...
docker-compose down
if %ERRORLEVEL% NEQ 0 (
    echo Warning: Could not stop containers. They may not be running.
)
echo.

echo Step 2: Cleaning Docker build cache...
echo This may take a few minutes...
docker builder prune -af
if %ERRORLEVEL% NEQ 0 (
    echo Warning: Could not clean build cache.
)
echo.

echo Step 3: Removing unused Docker resources...
docker system prune -f
echo.

echo ================================================
echo IMPORTANT: Configure Docker Desktop DNS
echo ================================================
echo.
echo Please follow these steps:
echo 1. Open Docker Desktop (check system tray)
echo 2. Click Settings (gear icon)
echo 3. Go to "Docker Engine" section
echo 4. Add this line to the JSON config:
echo    "dns": ["8.8.8.8", "8.8.4.4", "1.1.1.1"]
echo 5. Click "Apply & Restart"
echo.
echo Example configuration:
echo {
echo   "dns": ["8.8.8.8", "8.8.4.4", "1.1.1.1"],
echo   "builder": { "gc": { "enabled": true } }
echo }
echo.
pause
echo.

echo Step 4: Testing Docker connectivity...
echo Testing DNS resolution...
docker run --rm busybox nslookup google.com
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: DNS resolution failed!
    echo Please ensure Docker Desktop DNS is configured correctly.
    echo See DOCKER_FIX.md for detailed instructions.
    pause
    exit /b 1
)
echo DNS test passed!
echo.

echo Step 5: Building Docker image...
echo This may take 5-10 minutes depending on your internet speed...
echo.
docker-compose build --no-cache
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ================================================
    echo BUILD FAILED!
    echo ================================================
    echo.
    echo Possible solutions:
    echo 1. Check if Docker Desktop DNS is configured (see above)
    echo 2. Check your internet connection
    echo 3. Try using the alternative Dockerfile:
    echo    - Rename Dockerfile to Dockerfile.debian
    echo    - Rename Dockerfile.alternative to Dockerfile
    echo    - Run this script again
    echo.
    echo 4. Or run locally without Docker:
    echo    - Run: python -m venv venv
    echo    - Run: venv\Scripts\activate
    echo    - Run: pip install -r requirements.txt
    echo    - Run: cd src ^&^& streamlit run app.py
    echo.
    echo See DOCKER_FIX.md for more troubleshooting steps.
    pause
    exit /b 1
)
echo.

echo ================================================
echo BUILD SUCCESSFUL!
echo ================================================
echo.

echo Step 6: Starting application...
echo.
echo The application will be available at:
echo http://localhost:8501
echo.
echo Press Ctrl+C to stop the application
echo.
docker-compose up

echo.
echo Application stopped.
pause
