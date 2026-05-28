@echo off
REM One-click installer for ailocal
REM Double-click to install

echo.
echo ================================
echo   AILOCAL INSTALLER
echo ================================
echo.

cd /d "%~dp0"

echo [STEP 1] Installing ailocal package...
pip install -e .
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Install failed. Try running as Administrator.
    pause
    exit /b 1
)

echo.
echo [STEP 2] Verifying...
ailocal help >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo [OK] ailocal command works!
) else (
    echo [WARN] Restart terminal if ailocal command not found.
)

echo.
echo ================================
echo   INSTALL COMPLETE
echo ================================
echo.
echo Run:  ailocal start
echo.
pause
