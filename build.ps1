$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
if (-not (Test-Path '.venv/Scripts/python.exe')) {
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'Could not create the build environment.' }
}
& '.venv/Scripts/python.exe' -m pip install -r requirements-build.txt
if ($LASTEXITCODE -ne 0) { throw 'Could not install build dependencies.' }
& '.venv/Scripts/python.exe' -m PyInstaller --noconfirm --clean --onefile --windowed --name QuickBookmarkLauncher main.py
if ($LASTEXITCODE -ne 0) { throw 'Executable build failed.' }
Write-Output 'Executable created in dist/QuickBookmarkLauncher.exe'
