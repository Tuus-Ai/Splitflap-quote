# 打包 Splitflap-quote → dist/Splitflap-quoteV2.0.exe
# 桌宠渲染是独立 Electron 子应用（pet-electron/dist/win-unpacked → 发行目录 pet-electron/），
# 主 exe 只含 Python 代码，不再打包 pywebview/pythonnet。
# 用法：powershell -ExecutionPolicy Bypass -File .\build.ps1
$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
Set-Location $root

$env:PYTHONDONTWRITEBYTECODE = "1"

python -m PyInstaller --onefile --windowed `
  --name "Splitflap-quoteV2.0" `
  --icon (Join-Path $root "assets\icon.ico") `
  --distpath (Join-Path $root "dist") `
  --workpath (Join-Path $root "build") `
  --specpath (Join-Path $root "build") `
  "splitflap_quote.py"

if ($LASTEXITCODE -ne 0) {
    Remove-Item -Recurse -Force (Join-Path $root "build") -ErrorAction SilentlyContinue
    Remove-Item -Force (Join-Path $root "dist\Splitflap-quoteV2.0.exe") -ErrorAction SilentlyContinue
    throw "PyInstaller 失败（exe 可能正在运行，先关掉再打包）"
}

# 桌宠 Electron 子应用：electron-builder 产物拷到 dist/pet-electron/
$petSrc = Join-Path $root "pet-electron\dist\win-unpacked"
$petDst = Join-Path $root "dist\pet-electron"
if (Test-Path $petSrc) {
    # 先确认没有残留桌宠进程占用文件；清空后按「内容」复制（Copy-Item 目录到已存在目录会嵌套子目录）
    Remove-Item -Recurse -Force $petDst -ErrorAction SilentlyContinue
    if (Test-Path $petDst) { throw "dist\pet-electron 被占用（先关掉桌宠/主程序再打包）" }
    New-Item -ItemType Directory -Path $petDst | Out-Null
    Copy-Item -Recurse -Force (Join-Path $petSrc '*') $petDst
    Write-Host "桌宠子应用 -> dist\pet-electron"
} else {
    Write-Warning "pet-electron/dist/win-unpacked 不存在：先跑 cd pet-electron; npx electron-builder --win dir"
}

Write-Host "完成 -> dist\Splitflap-quoteV2.0.exe + dist\pet-electron\"
