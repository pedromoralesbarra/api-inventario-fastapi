@echo off
cd /d "%~dp0"
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
echo.
echo Servidor finalizado. Presiona una tecla para cerrar esta ventana.
pause > nul
