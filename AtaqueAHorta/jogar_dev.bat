@echo off
cd /d "%~dp0"

if exist ".\.venv\Scripts\pythonw.exe" (
    start "" ".\.venv\Scripts\pythonw.exe" main.py
    exit /b 0
)

where pyw >nul 2>nul
if %ERRORLEVEL%==0 (
    start "" pyw -3 main.py
    exit /b 0
)

where pythonw >nul 2>nul
if %ERRORLEVEL%==0 (
    start "" pythonw main.py
    exit /b 0
)

python main.py
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo Erro ao iniciar Ataque a Horta. Verifique se o Python e as dependencias estao instalados.
    pause
)
