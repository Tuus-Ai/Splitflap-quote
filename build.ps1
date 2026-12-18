# 打包 Splitflap-quote → dist/Splitflap-quote.exe
# 用法：powershell -ExecutionPolicy Bypass -File .\build.ps1
$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
Set-Location $root

$env:PYTHONDONTWRITEBYTECODE = "1"

python -m PyInstaller --onefile --windowed `
  --name "Splitflap-quote" `
  --icon (Join-Path $root "assets\icon.ico") `
  --distpath (Join-Path $root "dist") `
  --workpath (Join-Path $root "build") `
  --specpath (Join-Path $root "build") `
  "quote_widget.py"

if ($LASTEXITCODE -ne 0) {
    Remove-Item -Recurse -Force (Join-Path $root "build") -ErrorAction SilentlyContinue
    Remove-Item -Force (Join-Path $root "dist\Splitflap-quote.exe") -ErrorAction SilentlyContinue
    throw "PyInstaller 失败（exe 可能正在运行，先关掉再打包）"
}

Write-Host "完成 -> dist\Splitflap-quote.exe"
