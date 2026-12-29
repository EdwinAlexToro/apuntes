@echo off
chcp 65001 >nul
cd /d "%~dp0"
where python >nul 2>nul || (echo No se encontro Python en el PATH. & pause & exit /b 1)
where tailscale >nul 2>nul || echo Aviso: Tailscale no esta en el PATH; comprueba su instalacion.
echo Activando Tailscale Serve en el puerto 8123...
tailscale serve --bg 8123
if errorlevel 1 (
  echo.
  echo ATENCION: Tailscale Serve no esta activado en tu tailnet.
  echo Activalo en https://login.tailscale.com/f/serve
  echo y vuelve a ejecutar este archivo.
  echo.
  pause
  exit /b 1
)
echo.
python sync_server.py
echo.
pause
