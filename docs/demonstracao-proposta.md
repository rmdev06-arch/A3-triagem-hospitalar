# Proposta ao professor — terça-feira, 10/11/2026

A entrega final está prevista para 24/11/2026. Este encontro apresenta a proposta e recolhe a avaliação do professor. A sequência abaixo é uma sugestão de cinco minutos, ajustável ao tempo que ele conceder.

## Preparar a demonstração

Os roteiros ficam no aplicativo de estudos, em `http://localhost:8502/`, iniciado por `Iniciar-estudos.cmd`. Ao mostrar o sistema ao professor, apresente a aba da porta 8501.

1. No computador do projeto, abra `Iniciar-demonstracao.cmd` se o aplicativo estiver desligado.
2. Abra [a proposta no Streamlit](http://localhost:8501/?demonstracao=proposta). Uma nova sessão prepara seis pacientes fictícios, com cinco na fila e um P1 em atendimento imediato.
3. Se quiser começar de novo na mesma sessão, abra **Controles da demonstração**, escolha **Prioridades e emergência** e clique em **Preparar cenário em nova base**.
4. Deixe acessíveis o [Miro](https://miro.com/app/board/uXjVHkZ_DIw=/) e o [GitHub](https://github.com/rmdev06-arch/A3-triagem-hospitalar).

O endereço localhost funciona no computador em que o Streamlit está rodando. Para apresentar em outra máquina, prepare nela o ambiente descrito no README. Os cenários usam relógio controlado, portanto a espera avança pelos comandos da demonstração.

## Sequência sugerida

| Tempo | Mostrar | Explicar |
|---|---|---|
| 0–1 min | Fluxograma no Miro | Recepção, avaliação humana, emergência, fila, atendimento, reavaliação e histórico. |
| 1–2 min | Fila de espera já preenchida | P2 aparece primeiro e pacientes da mesma prioridade respeitam chegada e ID. O P1 está em Atendimentos. |
| 2–3 min | Chamar próximo paciente → Compareceu: iniciar atendimento → Finalizar atendimento | Selecione a finalização do P2. Escreva “Paciente fictício consultado, orientações e documentos entregues.” e confirme. Leia o texto em Histórico e SQL. |
| 3–4 min | Preparar Justiça sob fluxo P3 → abrir Atalho de apresentação → executar quatro atendimentos simulados | A ordem é 2, 3, 4, 1. O paciente 1 continua P5 e recebe a cota administrativa após três chamadas. |
| 4–5 min | Histórico e SQL → Baixar auditoria SQL | As ações e os estados da fila ficam registrados. Mostre quais regras precisam da validação do professor. |

No cenário de justiça, o P5 já está atrasado por construção. Isso permite mostrar a cota e o alerta. A proteção de P2 e P3 em risco pode impedir a aplicação da cota sob fluxo crítico contínuo.

## Fala de abertura

“Nossa proposta é um simulador de triagem hospitalar com fila de prioridade. O profissional informa o risco de P1 a P5. O sistema organiza a espera, acompanha os prazos e registra os atendimentos em SQLite. Também implementamos uma regra para reduzir o adiamento dos pacientes de menor prioridade e queremos validar essa escolha com o professor.”

## Se o professor pedir mais

- **SLA e reavaliação** começa com um P2 aos oito minutos, em risco. Avance três minutos para mostrar atraso e registre uma reavaliação com justificativa.
- **Ausência e rechamada** começa com uma chamada pendente. Em Atendimentos, registre ausência. Avance dois minutos, volte à fila, faça nova chamada e registre a segunda ausência.
- **Cadastro e risco** mostra a separação entre emergência imediata e cadastro regular, protocolo e pulseiras coloridas.

## Pontos para validar com o professor

- Adequação do cenário hospitalar e da arquitetura Python, Streamlit e SQLite à disciplina.
- Política de cota após três chamadas e proteção das prioridades críticas.
- Parâmetros didáticos assumidos a partir do planejamento, incluindo prazos, alerta aos 80%, uma vaga regular e rechamada após dois minutos.
- Expectativas para a apresentação final, evidências de autoria do grupo e momento de tornar o repositório público.

O enunciado e as decisões estão em `docs/enunciado-e-decisoes.md`. Registre as respostas do professor antes de mudar os requisitos.

## Preparação para perguntas

Antes do encontro, explique de memória o caminho cadastro → fila → chamada → presença → conclusão → histórico. Depois, localize `FilaPrioridade.selecionar`, explique a comparação por prioridade/chegada/ID e percorra o cenário da cota sem consultar o roteiro. Confira por fim por que a reavaliação preserva a chegada e por que a descrição da conclusão aparece no SQL.

Se precisar demonstrar sem o navegador, execute `python -m exemplos.demonstracao --saida tmp/proposta-logs.sql`. O exemplo usa base temporária e produz a sequência 2, 3, 4, 1 com auditoria SQL.
