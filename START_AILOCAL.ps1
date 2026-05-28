# ailocal - One-Click Launcher
# Double-click or run: .\START_AILOCAL.ps1

Write-Host ""
Write-Host "================================" -ForegroundColor Cyan
Write-Host "  Starting ailocal..." -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$configDir = Join-Path $scriptDir "config"
$env:HERMES_HOME = $configDir

$envFile = Join-Path $env:HERMES_HOME ".env"
if (Test-Path $envFile) {
    Get-Content $envFile | ForEach-Object {
        $line = $_.Trim()
        if ($line -and -not $line.StartsWith("#") -and $line -match '^(\w+)=(.*)$') {
            $name = $Matches[1]
            $value = $Matches[2].Trim('"').Trim("'")
            [Environment]::SetEnvironmentVariable($name, $value, "Process")
        }
    }
    Write-Host "[OK] Environment loaded" -ForegroundColor Green
}

if (-not $env:TELEGRAM_BOT_TOKEN -or $env:TELEGRAM_BOT_TOKEN -match "YOUR|your|placeholder") {
    Write-Host "[ERROR] TELEGRAM_BOT_TOKEN not set!" -ForegroundColor Red
    Write-Host "Run setup_wizard.py first or edit config\.env manually." -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

try {
    $r = Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -TimeoutSec 3 -UseBasicParsing
    $models = ($r.Content | ConvertFrom-Json).models
    Write-Host "[OK] Ollama running - $($models.Count) model(s) available" -ForegroundColor Green
    $models | Select-Object -First 3 | ForEach-Object { Write-Host "     - $($_.name)" }
} catch {
    try {
        $r = Invoke-WebRequest -Uri "http://localhost:1234/v1/models" -TimeoutSec 3 -UseBasicParsing
        Write-Host "[OK] LM Studio running" -ForegroundColor Green
    } catch {
        Write-Host "[WARN] No local LLM detected on localhost:11434 or :1234" -ForegroundColor Yellow
        Write-Host "       Start Ollama or LM Studio first!" -ForegroundColor Yellow
        Write-Host ""
        $cont = Read-Host "Continue anyway? [y/N]"
        if ($cont -ne "y") { exit 1 }
    }
}

Write-Host ""
Write-Host "Launching ailocal gateway..." -ForegroundColor Cyan
Write-Host ""

hermes gateway run
