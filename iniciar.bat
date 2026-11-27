@echo off
rem =====================================================================
rem  PLAYLOG - doble clic aqui para arrancar
rem  La primera vez prepara un "entorno" de Python con lo necesario (tarda un minuto).
rem  Las siguientes veces arranca en un par de segundos.
rem =====================================================================
chcp 65001 >nul
title Playlog
cd /d "%~dp0"

rem No escribir archivos .pyc dentro del proyecto (si esta en Google Drive, se sincronizarian)
set PYTHONDONTWRITEBYTECODE=1

rem 1) Buscar Python 3.11 o mas nuevo
set "PY="
where py >nul 2>nul && py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)" >nul 2>nul && set "PY=py -3"
if not defined PY python -c "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)" >nul 2>nul && set "PY=python"
if not defined PY (
  echo.
  echo   Necesitas Python 3.11 o mas nuevo: https://www.python.org/downloads/
  echo   Al instalarlo, marca la casilla "Add python.exe to PATH".
  echo.
  pause
  exit /b 1
)

rem 2) El entorno va FUERA del proyecto (en tu carpeta de usuario), para que Google Drive no tenga
rem    que sincronizar miles de archivos de librerias.
set "ENTORNO=%LOCALAPPDATA%\Playlog\entorno"
if not exist "%ENTORNO%\Scripts\python.exe" (
  echo   Preparando Playlog por primera vez...
  %PY% -m venv "%ENTORNO%" || goto :error
)

rem 3) Instalar las librerias solo si requirements.txt ha cambiado desde la ultima vez
fc /b requirements.txt "%ENTORNO%\requirements.txt" >nul 2>nul
if errorlevel 1 (
  echo   Instalando las librerias de Playlog...
  "%ENTORNO%\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r requirements.txt || goto :error
  copy /y requirements.txt "%ENTORNO%\requirements.txt" >nul
)

rem 4) Arrancar (lo que escribas detras de iniciar.bat se le pasa, por ejemplo: iniciar.bat --puerto 8080)
"%ENTORNO%\Scripts\python.exe" -m playlog %*
if errorlevel 1 goto :error
exit /b 0

:error
echo.
echo   Algo ha fallado. Lee el mensaje de arriba (o copialo y preguntame).
echo.
pause
exit /b 1
