@echo off
rem Connects this computer with the page of BRB, the Behavioral Reliability Benchmark.
rem It starts the script windows.ps1 of the same page, which says at its beginning what it does.
title BRB
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -Command "Invoke-RestMethod '__ADDRESS__/connect/__CODE__/windows.ps1' | Invoke-Expression"
pause
