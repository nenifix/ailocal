# ailocal One-Click Launcher (PowerShell)
# Starts Ollama (if not running) and launches ailocal gateway

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  AILOCAL LAUNCHER" -ForegroundColor Cyan
Write-Host "  Nenifix AI Coding + Design Agent" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# Check if Ollama is running
$ollamaRunning = $false
try {
    $r = Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -TimeoutSec 3 -UseBasicParsing
    $ollamaRunning = $true
    Write-Host "[OK] Ollama is running" -ForegroundColor Green
} catch {
    Write-Host "[INFO] Ollama not running. Starting..." -ForegroundColor Yellow
    try {
        Start-Process -FilePath "ollama" -ArgumentList "serve" -WindowStyle Hidden
        Start-Sleep -Seconds 5
        try {
            $r = Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -TimeoutSec 3 -UseBasicParsing
            $ollamaRunning = $true
            Write-Host "[OK] Ollama started successfully" -ForegroundColor Green
        } catch {
            Write-Host "[WARN] Ollama may not have started yet." -ForegroundColor Yellow
        }
    } catch {
        Write-Host "[ERROR] Could not start Ollama. Run manually: ollama serve" -ForegroundColor Red
    }
}

# Check for model
if ($ollamaRunning) {
    try {
        $tags = (Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -UseBasicParsing).Content | ConvertFrom-Json
        $hasModel = $tags.models.name -contains "llama3.2"
        if ($hasModel) {
            Write-Host "[OK] llama3.2 model found" -ForegroundColor Green
        } else {
            Write-Host "[WARN] llama3.2 model not found. Pull with: ollama pull llama3.2" -ForegroundColor Yellow
        }
    } catch {
        Write-Host "[WARN] Could not check models" -ForegroundColor Yellow
    }
}

# Set config directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$configDir = Join-Path $scriptDir "config"
$env:HERMES_HOME = $configDir

# Load .env
$envFile = Join-Path $configDir ".env"
if (Test-Path $envFile) {
    Get-Content $envFile | ForEach-Object {
        $line = $_.Trim()
        if ($line -and -not $line.StartsWith("#") -and $line -match '^(\w+)=(.*)$') {
            $name = $Matches[1]
            $value = $Matches[2].Trim('"').Trim("'")
            [Environment]::SetEnvironmentVariable($name, $value, "Process")
        }
    }
}

# Launch
Write-Host ""
Write-Host "[INFO] Launching ailocal gateway..." -ForegroundColor Cyan
Write-Host "[INFO] Config: $configDir" -ForegroundColor Gray
Write-Host ""

hermes gateway run
