@echo off
rem Windows: double-click to open the app. It needs Python 3.10 or later and installs nothing.
setlocal
cd /d "%~dp0"
set "PYTHONPATH=%~dp0"
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" -m brb_interface %*
  goto end
)
where py >nul 2>nul && (
  py -3 -m brb_interface %*
  goto end
)
where python >nul 2>nul && (
  python -m brb_interface %*
  goto end
)
echo Python was not found. Install it from https://www.python.org/downloads/ and try again.
pause
exit /b 1
:end
if errorlevel 1 pause
