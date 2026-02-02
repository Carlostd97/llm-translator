# Docker Network Issues - Troubleshooting Guide

## Problem
Docker build fails with connection timeout errors when trying to download packages from Debian repositories.

## Solutions (Try in Order)

### Solution 1: Configure Docker Desktop DNS (RECOMMENDED)

1. **Open Docker Desktop Settings**
   - Right-click Docker Desktop icon in system tray
   - Click "Settings" or "Preferences"

2. **Navigate to Docker Engine**
   - Click "Docker Engine" in left sidebar

3. **Add DNS Configuration**
   - You'll see a JSON configuration file
   - Add or modify the `"dns"` line:
   ```json
   {
     "dns": ["8.8.8.8", "8.8.4.4", "1.1.1.1"],
     "builder": {
       "gc": {
         "enabled": true
       }
     }
   }
   ```

4. **Apply & Restart**
   - Click "Apply & Restart"
   - Wait for Docker to restart completely

5. **Clean Build**
   ```bash
   docker-compose down
   docker system prune -a --volumes
   docker-compose up --build
   ```

### Solution 2: Configure Windows Network Settings

If you're behind a corporate proxy or firewall:

1. **Check Windows DNS**
   ```cmd
   ipconfig /all
   ```
   Note your DNS servers

2. **Configure Docker to Use Host Network**
   - In Docker Desktop Settings
   - Go to "Resources" → "Network"
   - Enable "Use kernel networking for UDP"

3. **Add Proxy Settings (if applicable)**
   In Docker Desktop Settings → Resources → Proxies:
   - Enable manual proxy configuration
   - Add your corporate proxy details

### Solution 3: Alternative Dockerfile (Lightweight)

If network issues persist, use a pre-built base image that doesn't require building:

1. **Backup current Dockerfile**
   ```bash
   copy Dockerfile Dockerfile.backup
   ```

2. **Use Alternative Dockerfile** (see Dockerfile.alternative below)

### Solution 4: Build with Buildkit Network Mode

Try building with different network modes:

```bash
# Try host network mode
docker-compose build --build-arg BUILDKIT_INLINE_CACHE=1 --network=host

# Or build without compose
docker build --network=host -t llm-translator .
```

### Solution 5: Use Docker Build with Retry

Create a build script with retry logic:

```batch
@echo off
echo Attempting Docker build with retries...
set MAX_RETRIES=3
set RETRY_COUNT=0

:retry
set /a RETRY_COUNT+=1
echo Attempt %RETRY_COUNT% of %MAX_RETRIES%

docker-compose build
if %ERRORLEVEL% EQU 0 (
    echo Build successful!
    docker-compose up
    goto :end
)

if %RETRY_COUNT% LSS %MAX_RETRIES% (
    echo Build failed, retrying in 10 seconds...
    timeout /t 10
    goto :retry
)

echo Build failed after %MAX_RETRIES% attempts.
echo Please check your network connection and Docker settings.

:end
```

Save as `docker-build-retry.bat` and run it.

## Quick Test Commands

After applying fixes, test connectivity:

```bash
# Test Docker network connectivity
docker run --rm busybox ping -c 3 8.8.8.8

# Test DNS resolution
docker run --rm busybox nslookup deb.debian.org

# Test HTTP connectivity
docker run --rm curlimages/curl curl -I http://deb.debian.org
```

## Alternative: Run Locally Without Docker

If Docker issues persist, you can run the app locally:

```bash
# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
set OPENAI_API_KEY=your-key-here

# Run app
cd src
streamlit run app.py
```

Access at: http://localhost:8501

## Common Error Patterns

### Error: "dial tcp: connectex: A connection attempt failed"
- **Cause**: DNS resolution or firewall blocking
- **Fix**: Configure Docker DNS (Solution 1)

### Error: "403 Forbidden" or "404 Not Found"
- **Cause**: Repository mirror issues
- **Fix**: Try different Debian mirror or use Alpine base

### Error: "timeout waiting for connection"
- **Cause**: Corporate firewall or proxy
- **Fix**: Configure proxy settings (Solution 2)

## Support

If none of these solutions work:
1. Check Windows Firewall settings
2. Check antivirus software blocking Docker
3. Verify Docker Desktop is fully updated
4. Try running Docker Desktop as Administrator
5. Consider using WSL2 backend for Docker Desktop
