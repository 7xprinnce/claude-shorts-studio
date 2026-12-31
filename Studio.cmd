@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
if not exist ".venv\Scripts\python.exe" (
    call Setup.cmd auto
    if errorlevel 1 goto failed
)
if not exist "node_modules\remotion\package.json" (
    call Setup.cmd auto
    if errorlevel 1 goto failed
)
".venv\Scripts\python.exe" -u studio.py %*
if errorlevel 1 goto failed
if "%~1"=="" (
    start "" "%~dp0exports\the-wave-preview.mp4"
    pause
)
exit /b 0
:failed
if "%~1"=="" pause
exit /b 1
