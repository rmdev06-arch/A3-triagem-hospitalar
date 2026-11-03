# Requisitos e rastreabilidade

Base: enunciado oficial de duas páginas recebido em 03/11/2026 e fluxograma integrado do Miro. O [registro preliminar](historico/requisitos-preliminares.md) foi preservado.

## Funcionais do fluxo

| ID | Requisito | Implementação e evidência |
|---|---|---|
| RF01 | ID único | SQLite AUTOINCREMENT; teste de 200 IDs |
| RF02 | Emergência imediata | P1 no cadastro e reavaliação; testes específicos |
| RF03 | Protocolo e classificação humana | Dez respostas, profissional e confirmação na UI; AppTest |
| RF04 | P1–P5 e SLA | PRIORIDADES e prazo_sla; fronteiras testadas |
| RF05 | Prioridade e chegada | Heap com desempate por ID; teste de ordenação |
| RF06 | Eventos SQL | Transação com estado, contador e fotografias; testes de rollback |
| RF07 | Posição e estimativa | painel e tabela Streamlit; percursos da interface |
| RF08 | SLA, alerta e reavaliação | fragmento de 5 s e monitorar; teste sem duplicações |
| RF09 | Mudar risco após avaliação humana | reavaliar exige profissional e justificativa |
| RF10 | Espera prolongada sem promoção clínica | alerta e cota administrativa; P5 preservado |
| RF11 | Chamada e uma repetição | iniciar/registrar_ausencia; duas tentativas e intervalo |
| RF12 | Início/fim, espera, histórico e métricas | ciclo completo e dump restaurado |

Todos os RF estão implementados no simulador. Emergência é informada pela avaliação humana; não há detecção automática de sintomas. Pulseira é registro vinculado ao ID, sem impressão física.

## Exigências oficiais

| Exigência | Situação |
|---|---|
| Python POO e Streamlit | Implementado e testado |
| Mitigação ativa de starvation | Cota demonstrada; proteções e limites documentados |
| Espera real comparada ao SLA | Implementado, incluindo registro das violações |
| Entrada/saída em SQL executável | schema.sql e output/sql/logs.sql com restauração verificada |
| Relatório técnico | docs/relatorio-tecnico.md |
| UML completo e dicionário | docs/arquitetura/classes.md e docs/dicionario.md |
| README e commits incrementais | Etapas publicadas com testes e diário |
| Repositório público | Pendente do grupo; estava privado na consulta inicial |
| Commits distribuídos entre membros | Pendente de contribuições reais; não foram simulados autores |
| Apresentação 3+7+10 e domínio individual | Roteiro e guia entregues; ensaio e arguição dependem do grupo |

## Escolhas do projeto

SQLite, heap reconstruído, uma vaga regular, limiar de alerta 80%, rechamada em 2 min, renovação de reavaliação em 5 min e cota após 3 chamadas são escolhas explícitas. SLAs 0/10/60/120/180 vêm do Miro, não do PDF. Validar parâmetros e política com o professor.

## Aceitação verificada

1. P1 inicia sem aguardar na fila regular.
2. A seleção regular respeita prioridade, chegada e ID.
3. A cota muda a seleção e mantém risco clínico.
4. P2 e P3 em risco bloqueiam a exceção administrativa.
5. Reavaliação/ausência preservam chegada e não relaxam prazo.
6. Segunda ausência encerra; não existe terceira tentativa.
7. Estado e auditoria são atômicos, inclusive com falha simulada.
8. Duas sessões não chamam simultaneamente para a mesma vaga.
9. Reinício recupera fila/controle, e o dump pode ser restaurado.
10. A interface demonstra cadastro, atendimento, justiça e SQL.

Resultados e limites em [validação](evidencias/validacao.md).

