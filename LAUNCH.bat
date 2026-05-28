@echo off
REM ailocal One-Click Launcher
REM Starts Ollama (if not running) and launches ailocal gateway

echo.
echo ============================================
echo   AILOCAL LAUNCHER
echo   Nenifix AI Coding + Design Agent
echo ============================================
echo.

REM Check if Ollama is running
curl -s http://localhost:11434/api/tags >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo [OK] Ollama is running
) else (
    echo [INFO] Starting Ollama...
    start /B ollama serve
    echo [INFO] Waiting for Ollama to start...
    timeout /t 5 /nobreak >nul
    
    REM Check again
    curl -s http://localhost:11434/api/tags >nul 2>&1
    if %ERRORLEVEL% EQU 0 (
        echo [OK] Ollama started successfully
    ) else (
        echo [WARN] Ollama may not have started yet.
        echo [WARN] If ailocal fails, run manually: ollama serve
    )
)

REM Check for model
echo [INFO] Checking for llama3.2 model...
curl -s http://localhost:11434/api/tags 2>&1 | findstr "llama3.2" >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo [OK] llama3.2 model found
) else (
    echo [WARN] llama3.2 model not found.
    echo [WARN] Pull it with: ollama pull llama3.2
)

REM Set config directory
set "AILocal_HOME=%~dp0config"

REM Launch ailocal
echo.
echo [INFO] Launching ailocal gateway...
echo [INFO] Config: %AILocal_HOME%
echo.

hermes gateway run

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] ailocal failed to start.
    echo Make sure:
    echo   1. Ollama is running: ollama serve
    echo   2. Model is pulled: ollama pull llama3.2
    echo   3. Token is set in config\.env
    echo.
    pause
)
