@echo off
chcp 65001 >nul
title Engenhar CAD AI V6
cd /d "%~dp0"
where py >nul 2>nul && (set PY=py -3) || (set PY=python)
if not exist ".venv\Scripts\python.exe" (
  echo Preparando o programa pela primeira vez. Isso leva 1 ou 2 minutos...
  %PY% -m venv .venv || goto semPython
)
".venv\Scripts\python.exe" -m pip install -q --disable-pip-version-check -r requirements.txt || goto erroPip
if not exist "tools\libredwg\dwg2dxf.exe" (
  echo Baixando o leitor de DWG ^(LibreDWG^)...
  if not exist tools mkdir tools
  powershell -NoProfile -ExecutionPolicy Bypass -Command "$ProgressPreference='SilentlyContinue'; Invoke-WebRequest -Uri 'https://github.com/LibreDWG/libredwg/releases/download/0.13.3/libredwg-0.13.3-win64.zip' -OutFile 'tools\libredwg.zip'; Expand-Archive -Path 'tools\libredwg.zip' -DestinationPath 'tools\libredwg' -Force; Remove-Item 'tools\libredwg.zip'"
  if not exist "tools\libredwg\dwg2dxf.exe" echo Nao foi possivel baixar o leitor de DWG. O programa continua funcionando com DXF.
)
".venv\Scripts\python.exe" -m app.server
pause
exit /b

:semPython
echo.
echo Python nao encontrado. Instale o Python 3.11 ou mais novo em https://www.python.org/downloads/
echo (marque a opcao "Add python.exe to PATH" na instalacao) e abra este arquivo de novo.
pause
exit /b

:erroPip
echo.
echo Nao foi possivel instalar as bibliotecas. Verifique a internet e tente de novo.
pause
