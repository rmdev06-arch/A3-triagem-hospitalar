# Requisitos preliminares

> Extraídos do fluxograma de planejamento; sujeitos à confirmação pelo enunciado da atividade. Nenhum requisito está marcado como implementado.

## Funcionais
- RF01 — Receber e identificar pacientes com ID único.
- RF02 — Detectar e encaminhar imediatamente casos de emergência.
- RF03 — Registrar protocolo de segurança e classificação de risco por profissional habilitado.
- RF04 — Associar prioridade P1–P5 e tempo de referência (SLA).
- RF05 — Inserir pacientes em fila de prioridade, preservando ordem de chegada como desempate.
- RF06 — Registrar eventos relevantes em banco SQL.
- RF07 — Exibir prioridade, posição na fila e estimativa de espera.
- RF08 — Monitorar o SLA individual, gerar alertas e solicitar reavaliação.
- RF09 — Permitir atualização da prioridade somente após reavaliação clínica.
- RF10 — Sinalizar espera prolongada sem alteração automática da prioridade clínica.
- RF11 — Chamar pacientes, registrar comparecimento e permitir uma nova tentativa em caso de ausência.
- RF12 — Registrar início/fim de atendimento, espera real, histórico e métricas.

## Regras pendentes
- Política algorítmica concreta para tratar starvation.
- Definição de «SLA em risco» (limiar de alerta).
- Momento e intervalo da segunda chamada.
- Tratamento de indisponibilidade de atendimento.
- Validação dos SLAs com o professor/protocolo adotado.

## Limite de uso
Trata-se de um projeto acadêmico em planejamento. O fluxograma não foi validado para aplicação clínica real.

