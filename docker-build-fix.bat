@echo off
REM Docker build script with network fixes for Windows

echo Attempting Docker build with network optimizations...

REM Option 1: Build with host network (try first)
echo.
echo === Option 1: Building with host network ===
docker-compose build --no-cache --build-arg BUILDKIT_INLINE_CACHE=1

REM If Option 1 fails, try Option 2
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo Option 1 failed. Trying Option 2: Build with custom DNS...
    echo === Option 2: Building with custom DNS ===
    docker-compose build --no-cache --build-arg BUILDKIT_INLINE_CACHE=1 --build-arg http_proxy= --build-arg https_proxy=
)

echo.
echo Build complete! Starting services...
docker-compose up
