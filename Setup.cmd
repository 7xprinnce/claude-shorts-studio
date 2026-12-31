@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
if exist ".venv\Scripts\python.exe" goto packages
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
    "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" -m venv .venv
) else (
    where py >nul 2>&1
    if errorlevel 1 (
        python -m venv .venv
    ) else (
        py -3 -m venv .venv
    )
)
if not exist ".venv\Scripts\python.exe" (
    echo Install 64-bit Python 3.12, then try again.
    goto failed
)
:packages
if exist "unpack.py" (
    ".venv\Scripts\python.exe" unpack.py
    if errorlevel 1 goto failed
)
where npm.cmd >nul 2>&1
if errorlevel 1 (
    echo Install Node.js with npm, then try again.
    goto failed
)
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check --only-binary=pocketsphinx -r requirements.txt
if errorlevel 1 goto failed
call npm.cmd ci --no-fund --no-audit
if errorlevel 1 goto failed
".venv\Scripts\python.exe" studio.py doctor
if errorlevel 1 goto failed
echo Ready. Open this folder in Claude Code or double-click Studio.cmd to make The Wave.
if "%~1"=="" pause
exit /b 0
:failed
echo Setup stopped. Read the message above, fix the issue and try again.
if "%~1"=="" pause
exit /b 1
