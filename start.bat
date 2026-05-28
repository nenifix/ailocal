@echo off
REM ailocal - Launcher
REM Telegram-only + Local LLM (Ollama / LM Studio)

echo.
echo ============================================
echo   ailocal - AI Agent (Local LLM Edition)
echo ============================================
echo.

REM Check Python
python --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python 3.11+ is required but not found.
    echo Install Python from https://www.python.org/downloads/
    pause
    exit /b 1
)

REM Check if ailocal is installed
hermes --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] ailocal is not installed.
    echo.
    echo Install it first:
    echo   cd C:\Users\ai9\Desktop\ailocal
    echo   pip install -e .
    echo.
    pause
    exit /b 1
)

REM Load .env file
set AILOCAL_HOME=C:\Users\ai9\Desktop\ailocal\config
if exist "%AILOCAL_HOME%\.env" (
    echo [INFO] Loading environment...
    for /f "usebackq tokens=1,2 delims==" %%a in ("%AILOCAL_HOME%\.env") do (
        if not "%%a"=="#" (
            set "%%a=%%b"
        )
    )
)

REM Check for Telegram token
if not defined TELEGRAM_BOT_TOKEN (
    echo [ERROR] TELEGRAM_BOT_TOKEN is not set!
    echo.
    echo 1. Get a bot token from @BotFather on Telegram
    echo 2. Edit C:\Users\ai9\Desktop\ailocal\config\.env
    echo    and set: TELEGRAM_BOT_TOKEN=your_token_here
    echo.
    pause
    exit /b 1
)

echo [OK] TELEGRAM_BOT_TOKEN is set

REM Check Ollama
echo [INFO] Checking Ollama connection...
curl -s http://localhost:11434/api/tags >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo [OK] Ollama is running
) else (
    echo [WARN] Ollama does not appear to be running on localhost:11434
    echo        Start Ollama or switch to LM Studio in config.yaml
    echo.
)

echo.
echo Starting ailocal gateway...
echo.

hermes gateway run

pause
