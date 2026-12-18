$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectRoot
$Python = Join-Path (Split-Path -Parent $ProjectRoot) ".venv\Scripts\python.exe"
if (-not (Test-Path $Python)) { throw "Existing virtual environment not found at: $Python" }
& $Python -m streamlit run src/app.py
