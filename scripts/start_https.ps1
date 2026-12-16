$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot

Push-Location $projectRoot

$previousHttps = $env:APP_HTTPS_ENABLED
$previousSecure = $env:SESSION_COOKIE_SECURE
$previousHost = $env:APP_HOST
$previousPort = $env:APP_PORT

try {
    $certificate = "certificates\localhost-cert.pem"
    $privateKey = "certificates\localhost-key.pem"
    $python = ".venv\Scripts\python.exe"

    if (-not (Test-Path $certificate)) {
        throw "TLS certificate is missing."
    }

    if (-not (Test-Path $privateKey)) {
        throw "TLS private key is missing."
    }

    if (-not (Test-Path $python)) {
        throw "Application virtual environment is missing."
    }

    $env:APP_HTTPS_ENABLED = "true"
    $env:SESSION_COOKIE_SECURE = "true"
    $env:APP_HOST = "127.0.0.1"
    $env:APP_PORT = "8000"

    Write-Host "Starting hardened HTTPS profile"
    Write-Host "URL: https://127.0.0.1:8000"
    Write-Host "Secure session cookies: Enabled"

    & $python -m uvicorn app.main:app `
        --host 127.0.0.1 `
        --port 8000 `
        --ssl-certfile $certificate `
        --ssl-keyfile $privateKey `
        --no-proxy-headers `
        --no-server-header

    if ($LASTEXITCODE -ne 0) {
        throw "HTTPS server exited with an error."
    }
}
finally {
    $env:APP_HTTPS_ENABLED = $previousHttps
    $env:SESSION_COOKIE_SECURE = $previousSecure
    $env:APP_HOST = $previousHost
    $env:APP_PORT = $previousPort

    Pop-Location
}
