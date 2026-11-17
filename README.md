# A3 — Triagem Hospitalar

Simulador acadêmico em Python e Streamlit: cadastro, classificação humana P1–P5, fila de prioridade, SLA, reavaliação, ausência e histórico em SQLite. Use somente dados fictícios.

## Executar

Com Python 3.14 instalado, na pasta do projeto:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

Com o ambiente preparado, também é possível abrir `Iniciar-demonstracao.cmd`.
Acesse http://localhost:8501/. O aplicativo usa somente operação local, com relógio real e registros persistidos em `data/triagem.db`.

## Estrutura e principais arquivos

- `app.py`: telas e navegação.
- `triagem/modelos.py`: paciente, prioridades, configuração e relógios.
- `triagem/fila.py`: seleção por prioridade, chegada e cota de justiça.
- `triagem/servico.py`: cadastro, chamada, atendimento e reavaliação.
- `triagem/exportacao.py`: relatório Excel com pacientes e histórico.
- `triagem/banco.py`: persistência e auditoria SQL.
- `triagem/interface.py` e `triagem/cenarios.py`: elementos visuais e cenários de demonstração.
- `assets/`, `static/` e `.streamlit/`: aparência e configuração.
- `sql/schema.sql`: estrutura do banco; `sql/logs.sql`: exemplo executável com dados fictícios, para restaurar em banco vazio.
- `data/`: bancos locais, não versionados.
- `tests/`: testes do programa; `.github/`: automação dos testes.
- `docs/`: relatório técnico, dicionário e diagrama de classes exigidos na entrega.

## Testar

```powershell
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Fluxograma de referência: [Miro](https://miro.com/app/board/uXjVHkZ_DIw=/).
Apresentação final: 24/11/2026.

A exportação Excel bloqueia edição de células e alteração da estrutura das abas. Os filtros continuam disponíveis. Essa proteção não torna a cópia baixada inviolável; os registros oficiais permanecem no banco do aplicativo.
