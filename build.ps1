# 打包 Splitflap-quote → dist/Splitflap-quoteV2.0.exe
# 用法：powershell -ExecutionPolicy Bypass -File .\build.ps1
$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
Set-Location $root

$env:PYTHONDONTWRITEBYTECODE = "1"

python -m PyInstaller --onefile --windowed `
  --name "Splitflap-quoteV2.0" `
  --icon (Join-Path $root "assets\icon.ico") `
  --add-data "$(Join-Path $root 'pet\assets');pet\assets" `
  --add-data "$(Join-Path $root 'pet\web');pet\web" `
  --collect-all pywebview `
  --collect-all clr_loader `
  --collect-all pythonnet `
  --distpath (Join-Path $root "dist") `
  --workpath (Join-Path $root "build") `
  --specpath (Join-Path $root "build") `
  "splitflap_quote.py"

if ($LASTEXITCODE -ne 0) {
    Remove-Item -Recurse -Force (Join-Path $root "build") -ErrorAction SilentlyContinue
    Remove-Item -Force (Join-Path $root "dist\Splitflap-quoteV2.0.exe") -ErrorAction SilentlyContinue
    throw "PyInstaller 失败（exe 可能正在运行，先关掉再打包）"
}

Write-Host "完成 -> dist\Splitflap-quoteV2.0.exe"
