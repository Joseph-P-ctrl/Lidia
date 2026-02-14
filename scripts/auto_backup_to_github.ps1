param(
  [int]$IntervalSeconds = 30,
  [string]$Branch = "main"
)

$ErrorActionPreference = "Continue"
$projectRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
Set-Location $projectRoot

Write-Host "Auto-backup activo en $projectRoot"
Write-Host "Intervalo: $IntervalSeconds segundos | Rama: $Branch"

while ($true) {
  try {
    $status = git status --porcelain
    if ($LASTEXITCODE -ne 0) {
      Write-Host "No se pudo leer el estado git. Reintentando..."
      Start-Sleep -Seconds $IntervalSeconds
      continue
    }

    if ($status) {
      $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
      git add -A | Out-Null
      git commit -m "chore: auto backup $timestamp" | Out-Null

      if ($LASTEXITCODE -eq 0) {
        git pull --rebase origin $Branch | Out-Null
        if ($LASTEXITCODE -ne 0) {
          Write-Host "[$timestamp] No se pudo hacer rebase automático. Revisa conflictos." -ForegroundColor Yellow
        } else {
          git push origin $Branch | Out-Null
          if ($LASTEXITCODE -eq 0) {
            Write-Host "[$timestamp] Cambios guardados en GitHub." -ForegroundColor Green
          } else {
            Write-Host "[$timestamp] Falló el push a GitHub." -ForegroundColor Red
          }
        }
      }
    }
  } catch {
    Write-Host "Error en auto-backup: $($_.Exception.Message)" -ForegroundColor Red
  }

  Start-Sleep -Seconds $IntervalSeconds
}
