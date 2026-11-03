# Diário de desenvolvimento

## 03/11/2026 — Registro inicial do planejamento
**Etapa:** concepção e análise do fluxo.

**Realizado até aqui:**
- Construção e revisão de diagramas no Miro.
- Consolidação do fluxo de triagem, fila, SLA, atendimento e auditoria SQL.
- Ajuste do monitoramento: substituição do limite genérico de 30 minutos por tempo de espera conforme prioridade.
- Inclusão de sinalização de espera prolongada sem promoção automática da prioridade clínica.
- Definição visual de uma tentativa adicional de chamada para pacientes ausentes.
- Criação do repositório privado no GitHub e início da documentação.

**Decisões em aberto:** requisitos oficiais da disciplina, algoritmo anti-starvation, modelo de dados, interface e testes.

**Próximo passo:** conferir o enunciado da A3 e desenhar a arquitetura técnica antes de implementar.

**Miro:** https://miro.com/app/board/uXjVHkZ_DIw=/

> Este registro é uma reconstrução do planejamento já discutido, não uma alegação de que o código foi implementado.

## 03/11/2026 — Etapa 1: análise do enunciado oficial

- Lidos todos os arquivos do repositório, as issues (nenhuma) e os 225 itens do Miro. Nenhum diagrama foi alterado.
- PDF oficial recebido e conferido: Streamlit e POO obrigatórios; fairness ativo; SQL executável; UML/dicionário; apresentação 3+7+10 minutos.
- Definidas escolhas didáticas e pendências em `enunciado-e-decisoes.md`. A cota administrativa complementará os alertas, sem reclassificação clínica automática.
- Preservado snapshot de leitura do Miro. É representação Canvas Composer com IDs e conectores, **não exportação gráfica fiel**. O quadro continua sendo a fonte visual.
- Verificação: conferência do PDF de 2 páginas, árvore completa do GitHub e leitura Miro sem omissões (225 itens).
- Problema encontrado: Git do terminal sem credenciais; publicação será feita pelo conector autenticado, mantendo o pai dos commits e sem reescrever o histórico.

## 03/11/2026 — Etapa 2: domínio e fila de prioridade

- Criadas as classes Paciente, Configuracao, Relogio, RelogioSimulado e FilaPrioridade.
- Heap com chave prioridade/chegada/ID, fotografia da ordem prevista e cota administrativa após 3 chamadas regulares. P1/P2 e P3 em risco protegidos.
- Espera congelada no início do atendimento; fronteiras de SLA e validação de parâmetros cobertas.
- Verificação: `python -m unittest discover -v`, 7 testes do domínio/fila aprovados antes da publicação.
- Preparado ambiente local com Streamlit 1.66.1; uso de ambiente isolado após falha inicial de criação, sem alterar a instalação global de Python.

