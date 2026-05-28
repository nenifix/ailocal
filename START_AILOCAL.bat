@echo off
REM ailocal - One-Click Launcher
REM Double-click this file to start ailocal

echo.
echo ================================
echo   Starting ailocal...
echo ================================
echo.

set "AILocal_CONFIG=%~dp0config"
set "HERMES_HOME=%AILocal_CONFIG%"

if exist "%HERMES_HOME%\.env" (
    for /f "usebackq tokens=1,2 delims==" %%a in ("%HERMES_HOME%\.env") do (
        if not "%%a"=="#" (
            set "%%a=%%b"
        )
    )
)

hermes gateway run

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] ailocal failed to start.
    echo Make sure:
    echo   1. Ollama or LM Studio is running
    echo   2. Your Telegram token is set in config\.env
    echo   3. ailocal is installed: pip install -e .
    echo.
    pause
)
