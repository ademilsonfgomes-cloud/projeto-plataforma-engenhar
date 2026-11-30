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
