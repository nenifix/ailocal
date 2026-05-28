# ailocal - Launcher (PowerShell)
# Telegram-only + Local LLM (Ollama / LM Studio)

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  ailocal - AI Agent (Local LLM Edition)" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
try {
    $pyVersion = python --version 2>&1
    Write-Host "[OK] $pyVersion" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Python 3.11+ is required but not found." -ForegroundColor Red
    Write-Host "Install Python from https://www.python.org/downloads/"
    Read-Host "Press Enter to exit"
    exit 1
}

# Check if ailocal is installed
try {
    $version = hermes --version 2>&1
    Write-Host "[OK] ailocal installed: $version" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] ailocal is not installed." -ForegroundColor Red
    Write-Host ""
    Write-Host "Install it first:"
    Write-Host "  cd C:\Users\ai9\Desktop\ailocal"
    Write-Host "  pip install -e ."
    Read-Host "Press Enter to exit"
    exit 1
}

# Load .env file
$envFile = "C:\Users\ai9\Desktop\ailocal\config\.env"
if (Test-Path $envFile) {
    Write-Host "[INFO] Loading environment..." -ForegroundColor Yellow
    Get-Content $envFile | ForEach-Object {
        $line = $_.Trim()
        if ($line -and -not $line.StartsWith("#")) {
            if ($line -match '^(\w+)=(.*)$') {
                $name = $Matches[1]
                $value = $Matches[2].Trim('"').Trim("'")
                [Environment]::SetEnvironmentVariable($name, $value, "Process")
            }
        }
    }
}

# Check for Telegram token
if (-not $env:TELEGRAM_BOT_TOKEN -or $env:TELEGRAM_BOT_TOKEN -eq "your_telegram_bot_token_here") {
    Write-Host "[ERROR] TELEGRAM_BOT_TOKEN is not set or is still the placeholder!" -ForegroundColor Red
    Write-Host ""
    Write-Host "1. Get a bot token from @BotFather on Telegram"
    Write-Host "2. Edit C:\Users\ai9\Desktop\ailocal\config\.env"
    Write-Host "   and set: TELEGRAM_BOT_TOKEN=your_actual_token"
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "[OK] TELEGRAM_BOT_TOKEN is set" -ForegroundColor Green

# Check Ollama
try {
    $response = Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -TimeoutSec 5 -UseBasicParsing
    Write-Host "[OK] Ollama is running" -ForegroundColor Green
} catch {
    Write-Host "[WARN] Ollama does not appear to be running on localhost:11434" -ForegroundColor Yellow
    Write-Host "       Start Ollama or switch to LM Studio in config.yaml" -ForegroundColor Yellow
    Write-Host ""
}

# Set AILOCAL_HOME and launch
$env:AILOCAL_HOME = "C:\Users\ai9\Desktop\ailocal\config"

Write-Host ""
Write-Host "Starting ailocal gateway..." -ForegroundColor Cyan
Write-Host ""

hermes gateway run
