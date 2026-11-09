# Roteiro da apresentação — 24/11/2026

O enunciado reserva **20 minutos por grupo: 3 de problema, 7 de demonstração e 10 de arguição individual**. Este roteiro usa os botões e cenários implementados. Preencher os nomes reais e distribuir a fala conforme o número de integrantes.

## Antes da apresentação

Consulte os materiais em `Iniciar-estudos.cmd` / porta 8502. Para a apresentação, mostre a aplicação operacional na porta 8501.

1. Instalar dependências e executar a suíte de testes com antecedência.
2. Abrir `python -m streamlit run app.py` e o endereço local no navegador.
3. Confirmar ambiente **Demonstração**, sem dados reais de pacientes.
4. Deixar abertos o repositório, o Miro, `triagem/fila.py`, `servico.py` e `sql/schema.sql`.
5. Ter `output/sql/logs.sql` disponível como alternativa se houver problema de rede; o programa e o SQLite funcionam localmente.
6. Revisar nomes, autoria real dos commits e visibilidade pública do GitHub antes da entrega. Não publicar dados pessoais ou credenciais.

## 00:00–03:00 — Problema e proposta

**00:00–01:00:** explicar por que FIFO puro não representa criticidade e por que prioridade estrita pode adiar P4/P5 indefinidamente.

Fala-base: “Simulamos uma triagem com cinco prioridades. A classificação é informada pelo profissional. O programa organiza a fila, mede a espera e registra cada mudança no banco.”

**01:00–02:00:** mostrar no Miro entrada, emergência imediata, fila, reavaliação, chamada e histórico. Informar que os diagramas anteriores foram preservados.

**02:00–03:00:** apresentar a chave prioridade/chegada/ID e a cota após três chamadas regulares. Explicar a proteção de P1/P2 e P3 em risco. Dizer que a cota não altera o risco e que sobrecarga crítica impede garantias absolutas.

## 03:00–10:00 — Demonstração de sete minutos

| Tempo relativo | Ação na tela | O que mostrar/explicar |
|---|---|---|
| 0:00–0:50 | Em `Cadastro e risco`, escolher `Iniciar cadastro regular` e preencher nome fictício, idade, profissional, sintomas, protocolo e confirmação; cadastrar P3 | ID/pulseira, decisão humana, entrada no SQL |
| 0:50–1:20 | Abrir `Controles da demonstração` na barra lateral e escolher `Prioridades e emergência` e `Preparar cenário em nova base` | P1 em atendimento direto; P2 à frente de P3/P4/P5; dois P3 respeitam chegada/ID |
| 1:20–2:10 | Preparar `SLA e reavaliação`; avançar 3 min; abrir `Reavaliação` e registrar prioridade mantida com justificativa | Alerta aos 8 min; acima de 10 excede; reavaliação não apaga espera |
| 2:10–4:00 | Preparar `Justiça sob fluxo P3`; clicar 4 vezes `Executar um atendimento simulado` | IDs 2,3,4,1; P5 não muda de risco; evento da quarta chamada usa COTA_JUSTICA |
| 4:00–4:50 | Preparar `Ausência e rechamada`; abrir Atendimentos e registrar ausência; avançar 2 min; chamar na Fila de espera; registrar a segunda ausência em Atendimentos | Uma nova tentativa e encerramento AUSENTE; sem terceira chamada |
| 4:50–5:35 | Preparar `Estresse (200 pacientes)` | 200 registros, ordenação e painel funcional; teste de carga didático |
| 5:35–7:00 | Preparar novamente `Justiça sob fluxo P3`, executar 4 atendimentos e abrir `Histórico e SQL`; baixar auditoria | Entradas/saídas, filas antes/depois e arquivo SQL executável com 21 eventos |

O atalho de atendimento simulado executa chamada, início, um minuto fictício e conclusão. Explique essas etapas; não afirme que o botão representa avaliação clínica automática. Os formulários manuais continuam disponíveis.

Se o tempo ficar curto, use o SQL de exemplo já gerado e mantenha a demonstração de justiça como foco. Ensaiar este percurso é obrigatório para caber nos sete minutos.

## 10:00–20:00 — Arguição individual

Todos devem localizar e explicar ao menos:

- `Paciente.espera_min` e `situacao_sla`: atributos e fronteiras de tempo.
- `FilaPrioridade.selecionar`: heap, comparação de tuplas, cota e proteções.
- `ServicoTriagem.registrar_ausencia` e `reavaliar`: estados e regras.
- `BancoDados.transacao`: commit/rollback e integridade de auditoria.
- `app.py`: formulário, rerun e atualização do painel.
- Um teste de fila, um de rollback e um percurso da interface.

Não dividir o conhecimento em partes isoladas: o professor pode perguntar sobre qualquer trecho atribuído ao integrante. O [guia de estudos](guia-de-estudos.md) contém exercícios e perguntas para ensaio.

## Resultados que devem aparecer

No cenário de justiça: ordem `2, 3, 4, 1`, 4 concluídos, 3 na fila, espera média 46,5 min e SLA cumprido 75%. O atraso do P5 é propositalmente exposto: ele já chegou ao limite antes dos atendimentos P3 e foi iniciado em 183 min. A cota reduz adiamento adicional; não garante retroativamente o SLA.

No cadastro P2 comum, iniciar até 10 min cumpre o prazo. No cenário de ausência, duas ausências encerram sem contar como atendimento. Em todos os casos, mostrar o histórico real da base atualmente selecionada.

## Fechamento da fala

“Entregamos uma simulação com orientação a objetos, fila de prioridade, justiça administrativa, Streamlit e auditoria SQL. Os testes verificam o comportamento e o histórico permite explicar por que cada paciente foi chamado. As escolhas e limitações estão documentadas.”
