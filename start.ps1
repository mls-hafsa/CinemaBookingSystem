Set-Location $PSScriptRoot
if (!(Test-Path .\.venv-lumi\Scripts\python.exe)) {
    & .\setup.bat
    if ($LASTEXITCODE -ne 0) {exit 1}
}
& .\.venv-lumi\Scripts\python.exe run.py
