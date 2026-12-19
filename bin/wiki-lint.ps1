param([switch]$Strict)
$ErrorActionPreference = "Stop"
Write-Host "Running OpenLLM-Wiki Lint..." -ForegroundColor Cyan
node "$PSScriptRoot/wiki-lint.mjs"
exit $LASTEXITCODE
