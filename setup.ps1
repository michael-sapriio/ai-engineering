# Windows bootstrap. Run from repo root in PowerShell:  .\setup.ps1
$ErrorActionPreference = "Stop"

if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    Write-Host "Installing uv..."
    powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
    Write-Host "Restart PowerShell, then re-run .\setup.ps1"
    exit 0
}

uv sync --all-packages
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
uv run pre-commit install
uv run pytest
Write-Host "Setup complete."
