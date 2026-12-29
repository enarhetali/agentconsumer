param(
    [string]$Message = "Update AgentConsumer and extension package"
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "1. Running unit tests..." -ForegroundColor Cyan
python -m unittest discover -s tests -v

Write-Host "`n2. Packaging agentconsumer-extension.zip..." -ForegroundColor Cyan
python -c "import zipfile; from pathlib import Path; ext=Path('extension'); zf=zipfile.ZipFile('agentconsumer-extension.zip','w',zipfile.ZIP_DEFLATED); [zf.write(p,p.relative_to(ext)) for p in sorted(ext.rglob('*')) if p.is_file()]; zf.close()"

Write-Host "`n3. Pushing to GitHub..." -ForegroundColor Cyan
git add .
git commit -m $Message
git push

Write-Host "`nDone! GitHub & agentconsumer-extension.zip are up to date." -ForegroundColor Green
