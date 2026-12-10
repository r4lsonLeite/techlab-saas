@echo off
REM Prepara e inicia o TechLab como um app local, acessível por outros PCs
REM da mesma rede. Uso: clique duas vezes em start.bat (ou rode no terminal)
cd /d "%~dp0"

echo == TechLab: preparando backend ==
cd backend
if not exist venv (
    python -m venv venv
)
call venv\Scripts\activate.bat
pip install -q -r requirements.txt
if errorlevel 1 goto :erro

echo == TechLab: preparando frontend ==
cd ..\frontend
if not exist node_modules (
    call npm install
    if errorlevel 1 goto :erro
)
call npm run build
if errorlevel 1 goto :erro

cd ..\backend\app

for /f "usebackq delims=" %%a in (`powershell -NoProfile -Command "(Get-NetIPAddress -AddressFamily IPv4 ^| Where-Object { $_.IPAddress -notlike '127.*' -and $_.IPAddress -notlike '169.*' } ^| Select-Object -First 1 -ExpandProperty IPAddress)"`) do set LANIP=%%a

echo.
echo ==================================================================
echo  TechLab rodando!
echo.
echo  Neste PC:            http://localhost:8000
if defined LANIP echo  De outro PC na rede: http://%LANIP%:8000
echo.
echo  Primeiro acesso -^> admin@techlab.local / admin123 (troque a senha)
echo ==================================================================
echo.

uvicorn main:app --host 0.0.0.0 --port 8000
goto :fim

:erro
echo.
echo Algo deu errado durante a preparacao. Veja a mensagem acima.
pause

:fim
