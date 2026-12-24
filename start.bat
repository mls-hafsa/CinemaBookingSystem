@echo off
cd /d "%~dp0"
if not exist .venv-lumi\Scripts\python.exe call setup.bat
if errorlevel 1 exit /b 1
.venv-lumi\Scripts\python.exe run.py
if errorlevel 1 pause
