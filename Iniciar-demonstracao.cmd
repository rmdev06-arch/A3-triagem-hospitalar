@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Crie o ambiente Python seguindo o README.md antes de iniciar.
    pause
    exit /b 1
)
echo Link da proposta: http://localhost:8501/?demonstracao=proposta
echo Mantenha esta janela aberta durante a demonstracao.
".venv\Scripts\python.exe" -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501 --server.headless false
pause
