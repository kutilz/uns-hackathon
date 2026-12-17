@echo off
title PUSAT BOOTH DIGESTRA - jangan ditutup
cd /d "%~dp0"
set NODE=node
if exist "%~dp0node.exe" set NODE="%~dp0node.exe"
start "" /min cmd /c "timeout /t 2 /nobreak >nul & start http://localhost:8080/ & start http://localhost:8080/laptop"
:ulang
%NODE% server.js 8080
echo.
echo Server berhenti. Dinyalakan lagi 3 detik lagi. Tutup jendela ini untuk berhenti.
timeout /t 3 /nobreak >nul
goto ulang
