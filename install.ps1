# Install AgentConsumer package and Antigravity skills on Windows
$ErrorActionPreference = "Stop"

python -m pip install -e .

$SkillsTarget = Join-Path $HOME ".gemini\config\skills"
New-Item -ItemType Directory -Force -Path $SkillsTarget | Out-Null

Get-ChildItem -Path ".\skills" -Directory | ForEach-Object {
    $dest = Join-Path $SkillsTarget $_.Name
    Copy-Item -Path $_.FullName -Destination $dest -Recurse -Force
    Write-Host "Installed skill: $($_.Name) -> $dest"
}

Write-Host "`nDone! Set your profile with:"
Write-Host "  agentconsumer profile --currency IDR --wage 150000 --budget 3000000 --cooling-off 500000"
