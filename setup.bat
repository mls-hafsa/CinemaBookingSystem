@echo off
setlocal
cd /d "%~dp0"
if exist .venv-lumi\Scripts\python.exe goto install
where py >nul 2>&1
if errorlevel 1 (python -m venv .venv-lumi) else (py -3 -m venv .venv-lumi)
if errorlevel 1 goto fail
:install
.venv-lumi\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto fail
if exist web\dist\index.html goto done
pushd web
call npm ci && call npm run build
if errorlevel 1 goto fail
popd
:done
echo Ready. Run start.bat
pause
exit /b 0
:fail
echo Setup failed. See README.md
pause
exit /b 1
