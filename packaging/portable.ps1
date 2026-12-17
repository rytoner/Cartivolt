# Build Cartivolt2.exe with Python 3.13 x64 and requirements-windows.txt
param([string]$Python = "python")

$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)

$version = & $Python -c "from carthage.version import VERSION; print(VERSION)"
if ($LASTEXITCODE) { throw "couldn't read the version" }
Write-Host "Building Cartivolt $version"

& $Python packaging/icon.py
if ($LASTEXITCODE) { throw "icon failed" }

& $Python -m PyInstaller packaging/carthage_main.py --onefile --name Cartivolt21 --noconsole --noconfirm --paths . `
    --icon packaging/Cartivolt.ico `
    --add-data "LICENSE;." --add-data "THIRD_PARTY_NOTICES.md;." --add-data "carthage/qml;carthage/qml" `
    --add-data "carthage/assets;carthage/assets" `
    --hidden-import PySide6.QtQuick3D --hidden-import PySide6.QtMultimedia `
    --hidden-import PySide6.QtSvg --hidden-import PySide6.QtQuickControls2 `
    --exclude-module PySide6.QtWebEngineQuick --exclude-module PySide6.QtWebEngineCore --collect-submodules carthage
if ($LASTEXITCODE) { throw "PyInstaller failed" }

