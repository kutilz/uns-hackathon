@echo off
rem Sekali saja per laptop: izinkan HP, iPad, dan alat membuka port 8080 di laptop ini.
net session >nul 2>&1
if errorlevel 1 (
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)
powershell -NoProfile -Command "Remove-NetFirewallRule -DisplayName 'DIGESTRA booth 8080' -ErrorAction SilentlyContinue; New-NetFirewallRule -DisplayName 'DIGESTRA booth 8080' -Direction Inbound -Protocol TCP -LocalPort 8080 -Action Allow -Profile Any | Out-Null"
if errorlevel 1 (echo GAGAL) else (echo Berhasil. Hapus setelah acara: Remove-NetFirewallRule -DisplayName "DIGESTRA booth 8080")
pause
