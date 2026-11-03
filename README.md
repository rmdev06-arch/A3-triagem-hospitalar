# A3 — Sistema de Triagem Hospitalar

Projeto acadêmico de Estrutura de Dados, em fase de planejamento, para simular um sistema de triagem hospitalar com fila de prioridade, classificação de risco, monitoramento de tempos de referência (SLA), registro de atendimentos e histórico de eventos.

> **Status em 03/11/2026:** simulador funcional com Streamlit, SQLite e testes automatizados. Materiais finais de estudo em preparação. Simulador acadêmico, sem uso clínico real. Apresentação: **24/11/2026**.

## Enunciado oficial

Python com orientação a objetos e interface **Streamlit**, mitigação ativa de starvation, auditoria SQL executável, UML e apresentação de 20 minutos. Veja [exigências, decisões e pendências](docs/enunciado-e-decisoes.md). O histórico de planejamento abaixo foi mantido como referência; as decisões atuais estão nesse documento.

## Desenvolvimento por etapas

- Domínio: `triagem/modelos.py` (classes, SLA e relógio) e `triagem/fila.py` (heap, FIFO e cota de justiça).
- Persistência: `triagem/banco.py` e `sql/schema.sql`, com estado e auditoria na mesma transação.
- Operações: `triagem/servico.py`, com cadastro, emergência, chamadas, ausência, reavaliação, atendimento, métricas e exportação SQL.
- Testes do núcleo, sem dependências externas: `python -m unittest discover -v`.
- Interface: `app.py`, com fila, cadastro, emergência, reavaliação, histórico e download SQL. Cenários em `triagem/cenarios.py`.

## Executar o Streamlit

Use Python 3.12 ou superior (validado em 3.14.7). No terminal, dentro da pasta do projeto:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

Abra o endereço local mostrado no terminal, normalmente `http://localhost:8501`. A interface inicia em **Demonstração**, com dados fictícios e relógio controlado. A opção **Operação local** usa o relógio real e salva em `data/triagem.db`. Os cenários da demonstração ficam em bases separadas; preparar um cenário cria uma nova base.

Para verificar o projeto: `.venv\Scripts\python.exe -m unittest discover -v` (28 testes nesta etapa). Para gerar o exemplo auditado: `.venv\Scripts\python.exe -m exemplos.demonstracao`.

## Objetivo
Modelar o fluxo de entrada, classificação, espera e atendimento de pacientes, considerando a prioridade definida por profissional habilitado e a ordem de chegada como critério de desempate.

## Planejamento no Miro
[Consultar fluxograma integrado e diagramas de apoio](https://miro.com/app/board/uXjVHkZ_DIw=/). O acesso depende das permissões do quadro.

## Documentação
- [Fluxogramas e decisões visuais](docs/fluxogramas/README.md)
- [Arquitetura e decisões técnicas pendentes](docs/arquitetura/README.md)
- [Requisitos preliminares](docs/requisitos.md)
- [Diário de desenvolvimento](docs/diario-de-desenvolvimento.md)

## Tecnologias previstas
- **Python:** linguagem principal pretendida.
- **Banco SQL:** previsto para persistir registros de triagem e atendimento; tecnologia específica ainda não definida.
- **Git e GitHub:** versionamento, histórico e colaboração.

## Regras previstas
- Prioridades de P1 (emergência, atendimento imediato) a P5 (não urgente).
- Monitoramento do SLA de acordo com a prioridade, sem limite universal de 30 minutos.
- Reavaliação clínica diante de alertas de espera.
- Sinalização de espera prolongada, sem reclassificação clínica automática.
- Registro de chamadas, ausências, atendimento e métricas.

**Pendente:** validar os tempos de referência, a política anti-starvation e os requisitos técnicos com o enunciado da disciplina.

## Próximas etapas
1. Conferir o enunciado oficial da A3.
2. Definir arquitetura, estruturas de dados e modelo SQL.
3. Implementar o sistema em Python.
4. Criar testes, revisar a documentação e preparar a entrega.

## Histórico
As decisões de planejamento são registradas em [diário de desenvolvimento](docs/diario-de-desenvolvimento.md). Cada mudança no repositório é registrada por um commit.

## Colaboração
Os integrantes e a divisão de responsabilidades serão definidos e registrados após validação do escopo.

