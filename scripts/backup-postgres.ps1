# Daily PostgreSQL Backup Script (Windows)
$ErrorActionPreference = "Stop"
$backupDir = Join-Path $PSScriptRoot "..\backups"
New-Item -ItemType Directory -Force -Path $backupDir | Out-Null
$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$outFile = Join-Path $backupDir "handtoyou_$timestamp.sql"

docker exec handtoyou-postgres pg_dump -U postgres handtoyou > $outFile
Write-Host "✅ PostgreSQL backup saved to: $outFile"
