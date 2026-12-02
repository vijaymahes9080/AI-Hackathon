<#
.SYNOPSIS
Run Harbor v0.25.x nop (0.0) and oracle (1.0) Docker validation on all generated tasks.
Requires Docker running and harbor==0.25.* installed.
#>
param(
    [string]$TasksDir = "tasks",
    [string]$OutDir = "harbor_runs"
)

$ErrorActionPreference = "Stop"
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Error "Docker is not installed or not on PATH. Run local validation via: .\.venv\Scripts\taskfactory validate"
}

Get-ChildItem -Path $TasksDir -Directory | ForEach-Object {
    $taskPath = $_.FullName
    $taskName = $_.Name
    Write-Host "=== Validating $taskName (nop) ==="
    harbor run -p $taskPath -a nop -k 1 -o "$OutDir\$taskName\nop" --no-delete -y
    Write-Host "=== Validating $taskName (oracle) ==="
    harbor run -p $taskPath -a oracle -k 1 -o "$OutDir\$taskName\oracle" --no-delete -y
}
