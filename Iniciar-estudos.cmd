@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Crie o ambiente Python seguindo o README.md antes de iniciar.
    pause
    exit /b 1
)
echo Estudos do grupo: http://localhost:8502/
".venv\Scripts\python.exe" -m streamlit run estudar.py --server.address 127.0.0.1 --server.port 8502 --server.headless false
pause
