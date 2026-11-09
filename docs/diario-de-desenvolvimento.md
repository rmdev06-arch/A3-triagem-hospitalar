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

## 03/11/2026 — Etapa 3: SQL e ciclo de atendimento

- BancoDados e ServicoTriagem implementados; schema com restrições, índices, chaves estrangeiras e bloqueio de UPDATE/DELETE acidental nos eventos.
- Estado, contador da cota e log com fotografia da fila antes/depois gravados na mesma transação `BEGIN IMMEDIATE`.
- Cadastro com os 10 campos do protocolo, emergência rápida P1, chamada, comparecimento/início, uma rechamada após 2 min e ausência definitiva.
- Monitoramento sem duplicar logs a cada atualização; reavaliação humana registrada; renovação de solicitação após 5 min se necessário. Chegada e prazo já assumido são preservados.
- Exportação completa SQL restaurável, histórico, estimativa didática e métricas de espera/SLA.
- Verificação: **23 testes aprovados** (7 domínio + 16 integração), incluindo rollback, concorrência de duas sessões, reinício, restauração SQL e 200 pacientes. Execução em Python 3.14.7.
- Problema de ambiente: pasta temporária padrão restrita no Windows impediu abrir SQLite nos testes; execução corrigida usando `TEMP`/`TMP` dentro de `tmp/tests` do workspace. Nenhuma regra do sistema precisou ser relaxada.

## 03/11/2026 — Etapa 4: interface Streamlit

- Criado `app.py` com navegação de fila/atendimento, cadastro/risco, reavaliação, histórico/SQL e estudo/apresentação.
- Painel automático a cada 5 s durante sessão aberta, com métricas, alertas e posições previstas. SLA separado da estimativa de espera.
- Modo demonstração com relógio controlado e bases isoladas; modo local com persistência e relógio real.
- Cenários reproduzíveis de prioridades, P1, justiça, SLA, ausência e estresse com 200 pacientes; atalho de atendimento simulado somente na demonstração.
- Adicionado exemplo executável sem navegador e dependência Streamlit fixada em 1.66.1.
- Verificação: **28 testes aprovados**, incluindo 5 percursos Streamlit AppTest: cadastro até encerramento/exportação, cota ao vivo (IDs 2,3,4,1), ausência/rechamada, reavaliação para P1 e 200 pacientes.
- Corrigido fechamento de conexões SQLite no auxiliar de consulta dos testes; o context manager padrão de sqlite3 confirma transação, mas não fecha a conexão. Os métodos do aplicativo já fechavam com `finally`.
- Streamlit iniciado em `127.0.0.1:8501`; conferência visual em navegador será registrada na validação final.

## 03/11/2026 — Etapa 5: estudos, modelagem e entrega verificada

- Produzidos relatório técnico, UML completo, arquitetura/modelo SQL, dicionário de classes/métodos/estruturas, algoritmos e custos, guia de estudos, exemplos e roteiro de apresentação 3+7+10 minutos.
- README consolidado com execução real e matriz de requisitos. Os arquivos iniciais foram preservados em `docs/historico/`, além do histórico GitHub e da entrada original deste diário.
- Gerado `output/sql/logs.sql` pelo exemplo executável, com dados fictícios e 21 eventos. A sequência 2,3,4,1 e as métricas são as mesmas da interface.
- Verificação no Chrome: percurso da cota, download real SQL e ausência de erros JavaScript. Download restaurado: integrity_check = ok, 21 eventos.
- Verificação final: 28 testes aprovados; links atuais da documentação, nomes de classes/métodos no UML e dicionário e integridade do SQL de exemplo conferidos.
- Adicionado workflow para repetir testes no GitHub. A execução remota depende da disponibilidade/permissões de GitHub Actions; os resultados locais são a evidência já observada.
- Limitações documentadas: uma vaga regular e P1 separado; O(n²) para previsão completa; sem garantia absoluta sob sobrecarga; sem uso clínico, autenticação ou monitor com painel fechado.
- Pendências externas: nomes/quantidade real de integrantes, contribuições próprias, validação dos parâmetros com docente e visibilidade pública do repositório. Não foram inventados commits de estudantes ou requisitos clínicos.

### Decisão de visibilidade do usuário

Após receber o sistema e os materiais, o usuário solicitou **manter o repositório privado por enquanto**. A configuração foi preservada. A exigência de publicação do enunciado continua como pendência para o grupo resolver antes da entrega; não houve autorização para expor o repositório.

## 03/11/2026 — Etapa 6: fila e atendimentos separados

- A referência visual passou a ser o protótipo Base44 e as capturas fornecidas pelo usuário, após dificuldades de leitura do Figma.
- Separadas as páginas Fila de espera e Atendimentos; uma chamada bem-sucedida encaminha à página de presença/ausência.
- Finalização agora pede uma descrição em campo multilinha, com exemplo no placeholder. O texto não é preenchido automaticamente e permanece obrigatório no serviço.
- Acrescentados testes de descrição vazia (não encerra e não gera evento) e preservação do conteúdo no evento SQL.
- Resultado: **30 testes aprovados** (7 domínio, 17 serviço/SQL, 6 interface). Repositório privado e diagramas existentes preservados.

## 03/11/2026 — Etapa 7. Cadastro, navegação e apresentação visual

- Etapa anterior publicada em `b3c7958`. Cadastro passa a abrir com uma decisão entre emergência P1 e fluxo regular. O painel mostra a fotografia original das cinco pulseiras junto a seus prazos.
- O estilo antigo ocultava a barra que continha o botão de reabrir a lateral. Restaurei o controle nativo e o rótulo “Menu”. Botões de navegação usam ícones, foco visível e texto. O painel da fila adapta a tabela para celular.
- Fontes e imagens são servidas pelo próprio Streamlit. O formulário de conclusão permanece estável enquanto a equipe escreve. A fila mantém seu monitoramento de cinco segundos.
- Verificação da etapa: 33 testes aprovados (7 fila, 17 serviço/SQL, 8 percursos Streamlit e 1 de conteúdo seguro). A foto também foi servida como JPEG pela instância na porta 8501.

## 03/11/2026 — Etapa 8. Conferência no navegador

- Interface da etapa anterior publicada em `29f080f`. Incluído um percurso reproduzível no Chrome para abrir, recolher e reabrir a lateral, navegar e conferir a conclusão P1 no histórico.
- A primeira execução revelou que o botão tinha 42 px. Corrigido para 44 px e ajustada a visibilidade do controle de recolher. Guia, roteiro de 24/11 e relatório técnico agora descrevem as seis páginas implementadas.
- Chrome aprovado em 1440, 390 e 325 px. A navegação por teclado e clique reabriu a lateral. O percurso completo leu no histórico a descrição registrada no atendimento P1.
- Fontes consultadas para o frontend e movimento: [Frontend Design](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md), [Web Interface Guidelines](https://github.com/vercel-labs/web-interface-guidelines), [Motion e acessibilidade](https://motion.dev/docs/react-accessibility). Para imagens e vídeo, consultei [ImageGen](https://github.com/openai/skills/tree/main/skills/.system/imagegen) e [Remotion](https://github.com/remotion-dev/skills). A aplicação usa a fotografia fornecida e transições CSS locais.

## 04/11/2026 — Etapa 9. Sincronização e validação da entrega

- Confirmada a publicação das etapas de atendimento (`b3c7958`), visual (`29f080f`) e verificação/documentação (`362843c`). Os arquivos remotos foram comparados aos locais antes de alinhar o histórico Git. Configurado o acompanhamento de `origin/main`.
- Reiniciado o Streamlit em `localhost:8501`. A suíte passou novamente, com 33 testes em aproximadamente 16 segundos.
- Repetido `verificacao/navegador.py` no Chrome. A lateral fechou e reabriu por clique e teclado em 1440, 390 e 325 px. O percurso P1 bloqueou descrição vazia, concluiu com texto preenchido e encontrou a descrição no histórico. Capturas em `tmp/capturas/`.
- GitHub Actions aprovado para `362843c`. [Execução observada](https://github.com/rmdev06-arch/A3-triagem-hospitalar/actions/runs/41711836453).
- As pendências acadêmicas continuam registradas em `docs/enunciado-e-decisoes.md`. O repositório permanece privado por decisão do usuário.

## 04/11/2026 — Bordas dos campos de cadastro

No formulário branco, as caixas de entrada se confundiam com o fundo. Habilitada a borda nativa dos campos no tema do Streamlit com a cor `#7c8d9b`. No Chrome, nome, idade e sintoma exibiram borda sólida de 1 px antes do clique. O nome aceitou digitação e ganhou borda mais escura ao receber foco.

## Marcadores de cor na classificação

O cadastro e a reavaliação usam o mesmo rótulo com marcador na cor da pulseira, código, nome e prazo. No Chrome, foram verificadas as quatro opções do cadastro regular e a permanência do marcador verde após selecionar P4. Os 33 testes passaram.

## 09/11/2026 — Preparação da proposta para 10/11

- Organizado roteiro curto, com sequência sugerida de cinco minutos, fala de abertura, cenários adicionais e perguntas para validar com o professor. Disponível também em Estudo e apresentação. A apresentação final segue agendada para 24/11.
- Criado link local com `?demonstracao=proposta` para iniciar uma nova sessão na fila, com seis pacientes fictícios do cenário existente Prioridades e emergência. A base permanece a mesma durante a navegação.
- Incluído `Iniciar-demonstracao.cmd` para iniciar o Streamlit no Windows. O link local exige que o aplicativo esteja rodando no computador utilizado.
- Verificação com 34 testes aprovados. No Chrome, ensaiados o link, os cinco pacientes aguardando, a chamada de P2, confirmação de presença, conclusão descritiva, histórico e leitura do roteiro.

## 09/11/2026 — Estudos separados da apresentação

- Atendendo à revisão do usuário, removida a página Estudo e apresentação do aplicativo principal. As cinco telas operacionais ficam em 8501. Materiais, roteiros e explicações passam para estudar.py em 8502, com inicializador próprio.
- Criado docs/defesa-oral.md a partir da leitura do código e das decisões documentadas. Inclui tecnologias, arquitetura, POO, percursos até o SQL, exemplos de heap/cota/SLA, limites, perguntas e ensaio.
- Sessões que estavam na antiga página de estudos são encaminhadas para a página inicial, preservando a demonstração.
- Os 36 testes passaram, incluindo leitura de todos os materiais e proteção da navegação após a remoção da página.

## 09/11/2026 — Pacote para distribuição ao grupo

- Criado `ENTREGAR-AO-GRUPO.md`, com caminhos para acesso pelo GitHub privado, leitura recomendada, instalação e abertura dos dois ambientes Streamlit.
- Gerado o pacote local `A3-Triagem-Hospitalar-Grupo-2026-11-09.zip`, contendo código, documentação, fluxogramas, exemplo SQL e scripts de abertura. Ambientes virtuais, bancos locais, arquivos temporários e dados de sessão foram excluídos.
- Validada a presença do README, guia de defesa oral, fluxograma PNG, SQL auditado e aplicação principal no ZIP. A suíte executou 36 testes aprovados antes da entrega.
