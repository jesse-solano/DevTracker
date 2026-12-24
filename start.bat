@echo off
setlocal
cd /d "%~dp0"
title DevTracker

if not exist "venv\Scripts\python.exe" (
    echo No se encontro el entorno virtual.
    echo Crea venv e instala las dependencias siguiendo README.md.
    exit /b 1
)

echo Iniciando DevTracker...
echo Aplicacion: http://127.0.0.1:8000
echo Documentacion API: http://127.0.0.1:8000/docs
echo Presiona Ctrl+C para detener el servidor.
echo.

"venv\Scripts\python.exe" -m uvicorn main:app --reload

endlocal
