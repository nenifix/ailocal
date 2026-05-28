# ailocal installer for Windows (PowerShell)
# Run as Administrator: .\install.ps1

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  AILOCAL INSTALLER" -ForegroundColor Cyan
Write-Host "  Nenifax AI Agent" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
try {
    $pyVersion = python --version 2>&1
    Write-Host "[OK] $pyVersion" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Python 3.11+ not found." -ForegroundColor Red
    Write-Host "Install from https://www.python.org/downloads/"
    Write-Host "Make sure to check 'Add Python to PATH'"
    Read-Host "Press Enter to exit"
    exit 1
}

# Get script directory
$AILocal_DIR = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "[INFO] Installing from: $AILocal_DIR" -ForegroundColor Yellow
Write-Host ""

# Install
Set-Location $AILocal_DIR
& python -m pip install -e .

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "[ERROR] Installation failed." -ForegroundColor Red
    Write-Host "Try: cd $AILocal_DIR; pip install -e ."
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "[OK] ailocal installed!" -ForegroundColor Green
Write-Host ""

# Verify
try {
    & ailocal help 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[OK] ailocal command is available!" -ForegroundColor Green
    }
} catch {
    Write-Host "[WARN] ailocal command not found in PATH. Restart terminal." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  INSTALLATION COMPLETE" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Commands:"
Write-Host "  ailocal start      Start the gateway"
Write-Host "  ailocal chat       Interactive chat"
Write-Host "  ailocal status     Gateway status"
Write-Host "  ailocal config     Show config"
Write-Host "  ailocal telemetry  Show telemetry"
Write-Host "  ailocal doctor     Run diagnostics"
Write-Host "  ailocal setup      Run setup wizard"
Write-Host "  ailocal help       Show all commands"
Write-Host ""
