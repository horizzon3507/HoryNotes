@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" horyhours_notes.py %*
    exit /b %errorlevel%
)
py -3 horyhours_notes.py %*
exit /b %errorlevel%
