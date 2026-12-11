@echo off
setlocal
cd /d "%~dp0"

if exist ".\.venv\Scripts\python.exe" goto check_venv

py -3 -c "import pygame" >nul 2>nul
if %ERRORLEVEL%==0 goto launch_pyw

python -c "import pygame" >nul 2>nul
if %ERRORLEVEL%==0 goto launch_pythonw

echo Ambiente virtual nao encontrado. Criando .venv e instalando dependencias...
where py >nul 2>nul
if %ERRORLEVEL%==0 goto create_venv_py

where python >nul 2>nul
if %ERRORLEVEL%==0 goto create_venv_python

goto err_no_python

:create_venv_py
py -3 -m venv .venv
if %ERRORLEVEL% NEQ 0 goto err_venv
goto install_venv

:create_venv_python
python -m venv .venv
if %ERRORLEVEL% NEQ 0 goto err_venv
goto install_venv

:check_venv
".\.venv\Scripts\python.exe" -c "import pygame" >nul 2>nul
if %ERRORLEVEL%==0 goto launch_venv

echo Dependencias ausentes na .venv. Instalando requirements.txt...
:install_venv
".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
if %ERRORLEVEL% NEQ 0 goto err_pip
".\.venv\Scripts\python.exe" -c "import pygame" >nul 2>nul
if %ERRORLEVEL% NEQ 0 goto err_pip

:launch_venv
if exist ".\.venv\Scripts\pythonw.exe" goto launch_venv_w
start "" ".\.venv\Scripts\python.exe" main.py
if %ERRORLEVEL% NEQ 0 goto err_launch
exit /b 0

:launch_venv_w
start "" ".\.venv\Scripts\pythonw.exe" main.py
if %ERRORLEVEL% NEQ 0 goto err_launch
exit /b 0

:launch_pyw
where pyw >nul 2>nul
if %ERRORLEVEL%==0 goto do_pyw
start "" py -3 main.py
if %ERRORLEVEL% NEQ 0 goto err_launch
exit /b 0
:do_pyw
start "" pyw -3 main.py
if %ERRORLEVEL% NEQ 0 goto err_launch
exit /b 0

:launch_pythonw
where pythonw >nul 2>nul
if %ERRORLEVEL%==0 goto do_pythonw
start "" python main.py
if %ERRORLEVEL% NEQ 0 goto err_launch
exit /b 0
:do_pythonw
start "" pythonw main.py
if %ERRORLEVEL% NEQ 0 goto err_launch
exit /b 0

:err_no_python
echo.
echo Python nao encontrado no sistema. Instale o Python 3.11+ e tente novamente.
pause
exit /b 1

:err_venv
echo.
echo Erro ao criar o ambiente virtual (.venv). Verifique sua instalacao do Python.
pause
exit /b 1

:err_pip
echo.
echo Erro ao instalar as dependencias de requirements.txt. Verifique sua conexao com a internet.
pause
exit /b 1

:err_launch
echo.
echo Erro ao iniciar Ataque a Horta. Verifique se o Python e as dependencias estao instalados.
pause
exit /b 1
