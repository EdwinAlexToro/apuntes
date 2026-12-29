@echo off
chcp 65001 >nul
cd /d "%~dp0"
tailscale serve off
echo Servicio Tailscale Serve detenido. Cierra tambien la ventana de "Iniciar Apuntes.bat" si sigue abierta.
echo.
pause
