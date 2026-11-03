# A3 — Sistema de Triagem Hospitalar

Projeto acadêmico de Estrutura de Dados, em fase de planejamento, para simular um sistema de triagem hospitalar com fila de prioridade, classificação de risco, monitoramento de tempos de referência (SLA), registro de atendimentos e histórico de eventos.

> **Status em 03/11/2026:** enunciado oficial analisado; implementação em etapas. Simulador acadêmico, sem uso clínico real. Apresentação: **24/11/2026**.

## Enunciado oficial

Python com orientação a objetos e interface **Streamlit**, mitigação ativa de starvation, auditoria SQL executável, UML e apresentação de 20 minutos. Veja [exigências, decisões e pendências](docs/enunciado-e-decisoes.md). O histórico de planejamento abaixo foi mantido como referência; as decisões atuais estão nesse documento.

## Desenvolvimento por etapas

- Domínio: `triagem/modelos.py` (classes, SLA e relógio) e `triagem/fila.py` (heap, FIFO e cota de justiça).
- Persistência: `triagem/banco.py` e `sql/schema.sql`, com estado e auditoria na mesma transação.
- Operações: `triagem/servico.py`, com cadastro, emergência, chamadas, ausência, reavaliação, atendimento, métricas e exportação SQL.
- Testes do núcleo, sem dependências externas: `python -m unittest discover -v`.
- Interface Streamlit será adicionada na próxima etapa.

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

