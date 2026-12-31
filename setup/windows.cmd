@echo off
rem Prepares Ollama for the page of BRB, the Behavioral Reliability Benchmark.
rem
rem   1. If Ollama is not on this computer, its own installer is downloaded from ollama.com and started.
rem   2. The address of the page is added to the setting OLLAMA_ORIGINS, so that Ollama answers the page.
rem   3. Ollama is started again, because it reads this setting only at the start.
rem
rem Nothing else is changed, and nothing needs the rights of an administrator.
rem To take it back: remove the address from the environment variable OLLAMA_ORIGINS and start Ollama again.

setlocal EnableExtensions DisableDelayedExpansion
set "PAGE=__PAGE__"
rem Windows' own tools first: other programs bring a "find" or "curl" that works in another way.
set "PATH=%SystemRoot%\System32;%SystemRoot%\System32\WindowsPowerShell\v1.0;%PATH%"
title BRB prepares Ollama

set "APP=%LOCALAPPDATA%\Programs\Ollama"
if not exist "%APP%\ollama.exe" for /f "delims=" %%F in ('where ollama.exe 2^>nul') do set "APP=%%~dpF"
if exist "%APP%\ollama.exe" goto allow

echo Downloading Ollama from ollama.com. This is about 2 GB.
set "SETUP=%TEMP%\OllamaSetup.exe"
curl.exe -fL --retry 5 -C - -o "%SETUP%" https://ollama.com/download/OllamaSetup.exe
if errorlevel 1 goto failed
powershell -NoProfile -Command "$s = Get-AuthenticodeSignature $env:SETUP; if ($s.Status -ne 'Valid' -or $s.SignerCertificate.Subject -notmatch 'O=Ollama Inc') { exit 1 }"
if errorlevel 1 (
  echo The downloaded file is not signed by Ollama, so it is not started.
  del "%SETUP%"
  goto failed
)
echo Installing Ollama ...
"%SETUP%" /VERYSILENT /NORESTART /SUPPRESSMSGBOXES
if errorlevel 1 goto failed
del "%SETUP%"

:allow
set "OLD="
for /f "tokens=2,*" %%A in ('reg query HKCU\Environment /v OLLAMA_ORIGINS 2^>nul ^| find "OLLAMA_ORIGINS"') do set "OLD=%%B"
if not defined OLD set "OLD=%OLLAMA_ORIGINS%"
set "NEW=%PAGE%"
if defined OLD set "NEW=%OLD%,%PAGE%"
if defined OLD echo ,%OLD%, | find /i ",%PAGE%," >nul && set "NEW=%OLD%"
setx OLLAMA_ORIGINS "%NEW%" >nul || goto failed
set "OLLAMA_ORIGINS=%NEW%"

echo Starting Ollama ...
taskkill /f /im "ollama app.exe" >nul 2>nul
taskkill /f /im ollama.exe >nul 2>nul
if exist "%APP%\ollama app.exe" (start "" "%APP%\ollama app.exe") else (start "Ollama" /min "%APP%\ollama.exe" serve)

for /l %%N in (1,1,30) do (
  curl.exe -fs -o nul -H "Origin: %PAGE%" http://127.0.0.1:11434/api/version && goto ready
  ping -n 2 127.0.0.1 >nul
)
echo Ollama does not answer yet. Please start it from the Start menu.
goto failed

:ready
echo.
echo Done. Go back to the page of BRB: it goes on by itself.
ping -n 6 127.0.0.1 >nul
exit /b 0

:failed
echo.
echo This did not work. You can also install Ollama from https://ollama.com/download
echo and add %PAGE% to the environment variable OLLAMA_ORIGINS.
pause
exit /b 1
