# Dicionário de classes, métodos e estruturas

Os nomes abaixo correspondem ao código implementado. Valores de tempo são segundos Unix em UTC; a interface mostra o fuso America/Sao_Paulo. Durações exibidas são em minutos.

## Paciente — `triagem/modelos.py`

Uma passagem pelo simulador, não um prontuário mestre. O construtor é gerado por dataclass.

| Atributo | Tipo | Significado |
|---|---|---|
| id | int | Chave da passagem; 0 antes de INSERT, depois AUTOINCREMENT |
| nome | str | Identificação fictícia ou Não identificado em emergência |
| idade | int ou None | 0–130; pode faltar na emergência rápida |
| prioridade | int | Risco humano 1–5, menor significa mais urgente |
| chegada | float | Referência original de espera, nunca reiniciada |
| profissional | str | Responsável informado na última classificação |
| protocolo | dict | Dez respostas de segurança no cadastro regular |
| estado | str | AGUARDANDO, CHAMADO, EM_ATENDIMENTO, CONCLUIDO ou AUSENTE |
| pulseira | bool | Registro de pulseira vinculada ao ID; não impressão física |
| chamadas / ausencias | int | Tentativas efetuadas e ausências registradas, 0–2 |
| elegivel_em | float | Instante mínimo para chamada/rechamada |
| chamado_em | float ou None | Horário da chamada mais recente |
| inicio / fim | float ou None | Início do atendimento e encerramento |
| prazo_sla | float | Prazo assumido; só pode ser antecipado |
| reavaliacao_pendente | bool | Indica solicitação que aguarda decisão humana |
| ultima_reavaliacao | float ou None | Horário da última reavaliação |
| ultimo_alerta | str | Último nível registrado, para evitar logs repetidos |
| revisao | int | Quantidade de reavaliações registradas |

| Método | Entrada → saída | Responsabilidade |
|---|---|---|
| espera_min | agora → float | Espera até agora, início ou ausência definitiva |
| situacao_sla | agora, limiar=0.8 → str | NO_PRAZO, EM_RISCO ou EXCEDIDO |

## Configuracao e relógios — `triagem/modelos.py`

`Configuracao` é uma dataclass imutável (`frozen=True`). Campos: limiar_alerta=0.8; cota_regular=3; intervalo_rechamada_min=2; intervalo_reavaliacao_min=5; duracao_estimada_min=10. `__post_init__` valida limiar, inteiro positivo da cota e intervalos positivos finitos. Seu construtor permite parâmetros alternativos para exercícios; a interface usa os padrões.

`Relogio.agora()` retorna o instante do sistema. `RelogioSimulado.__init__(instante)` guarda o instante controlado; `agora()` retorna esse valor e `avancar(minutos)` acrescenta minutos não negativos e finitos. A interface avança o relógio controlado explicitamente.

Constantes: `PRIORIDADES` mapeia inteiro para descrição/cor/SLA; `PERGUNTAS` mapeia as dez chaves do protocolo aos rótulos. `validar_prioridade(prioridade)` recusa valores que não sejam inteiros entre 1 e 5 (inclusive booleanos).

## FilaPrioridade — `triagem/fila.py`

O construtor recebe e guarda `configuracao`.

| Método | Entrada → saída | Regra |
|---|---|---|
| elegiveis | pacientes, agora → lista | Filtra AGUARDANDO com elegivel_em <= agora |
| selecionar | pacientes, agora, contador → (paciente ou None, motivo) | Heap/FIFO com possível cota de justiça |
| ordem_prevista | pacientes, agora, contador → lista de tuplas | Simula chamadas no instante atual sem alterar os pacientes |

Motivos: `SEM_ELEGIVEL`, `PRIORIDADE_FIFO`, `COTA_JUSTICA`. O painel acrescenta `AGUARDA_RECHAMADA` e `CHAMADA_PENDENTE` para explicar estados sem posição elegível.

## BancoDados — `triagem/banco.py`

O construtor guarda `caminho`, cria sua pasta e executa `sql/schema.sql` se necessário. Recebe caminho de arquivo SQLite; não é projetado para `:memory:` porque cada operação abre uma conexão.

| Método | Parâmetros principais / retorno | Papel |
|---|---|---|
| conectar | sem entrada → contexto com conexão | Habilita FK e garante close no finally |
| transacao | sem entrada → contexto com conexão | BEGIN IMMEDIATE, commit ou rollback |
| converter | linha SQL → Paciente | Converte JSON e booleanos |
| obter | conexão, ID → Paciente | Consulta um registro; erro se não existir |
| listar | conexão → lista de Paciente | Consulta por chegada e ID |
| salvar | conexão, Paciente → None | INSERT se ID=0, senão UPDATE; parâmetros `?` |
| retrato_fila | conexão → str JSON | IDs, prioridades, chegada, estado e elegibilidade ativos |
| registrar | conexão, paciente, instante, tipo, detalhe, antes → None | Insere log com fotografia posterior |
| contador | conexão → int | Lê as chamadas regulares seguidas |
| definir_contador | conexão, valor → None | Atualiza controle dentro da transação |
| historico | ID opcional → lista de dict | Eventos ordenados por ID, todos ou do paciente |
| exportar_sql | sem entrada → str | Dump integral consistente para restauração vazia |

As operações que recebem conexão dependem do bloco do serviço para confirmar a transação. Elas não confirmam mudanças isoladas.

## ServicoTriagem — `triagem/servico.py`

Construtor: `banco` obrigatório; `relogio` e `configuracao` opcionais. Guarda esses objetos e cria `fila`.

| Método | Entrada → saída | Efeito/validação |
|---|---|---|
| validar_texto | texto, campo → str | Strip e comprimento 1–2000 |
| exigir_estado | paciente, estados → None | Recusa transição incompatível |
| cadastrar | nome, idade, prioridade, profissional, protocolo → Paciente | Entrada regular ou P1 direto; valida cadastro e registra evento |
| listar | nenhuma → lista | Recupera pacientes persistidos |
| obter | ID → Paciente | Recupera paciente ou lança ValueError |
| chamar_proximo | disponivel=True, sala, paciente_id=None → Paciente ou None | Reserva o consultório, respeita a fila e audita a sala |
| iniciar | ID → Paciente | Exige CHAMADO, confirma presença e saída da fila |
| registrar_ausencia | ID → Paciente | Exige CHAMADO; volta com intervalo ou encerra AUSENTE |
| finalizar | ID, observação → Paciente | Exige EM_ATENDIMENTO; registra duração, espera e SLA |
| reavaliar | ID, prioridade, profissional, justificativa → Paciente | Exige AGUARDANDO/CHAMADO; mantém chegada e não amplia prazo |
| monitorar | nenhuma → lista de dict | Solicita reavaliação e registra alerta apenas quando necessário |
| painel | nenhuma → lista de dict | Calcula ordem, espera, estimativa e SLA para exibição |
| metricas | nenhuma → dict | Totais, média de espera e porcentagem de SLA cumprido |

Erros de entrada/transição usam `ValueError`; erros de armazenamento usam exceções sqlite3. A interface transforma os erros esperados em mensagens e não confirma operações inválidas.

## Funções de cenários e interface

`protocolo_exemplo()` cria respostas fictícias. `carregar_cenario(servico, nome)` exige base vazia e relógio simulado. `atender_simulado(servico)` chama, inicia, avança um minuto e finaliza, exclusivamente no relógio simulado.

Em `app.py`: `horario` formata tempo; `rotulo_prioridade` forma rótulo; `acao` trata retorno/erro e atualiza a tela; `novo_demo` prepara base separada; `preparar_servico` escolhe ambiente. As cinco telas operacionais são desenhadas por `tela_cadastro`, `tela_fila`, `tela_atendimentos`, `tela_reavaliacao` e `tela_historico`. O aplicativo `estudar.py` consulta os materiais do grupo em uma porta separada. O módulo `triagem/interface.py` desenha os indicadores, a legenda de pulseiras e a tabela responsiva. `main` configura e encaminha a navegação. Nenhuma regra de seleção depende de clicar numa tela específica: ela reside no serviço/fila.

## Estruturas de dados

| Estrutura | Local | Por que existe |
|---|---|---|
| Tupla (prioridade, chegada, id) | fila | Comparação lexicográfica e desempate determinístico |
| Lista usada como heap | fila | Raiz de menor chave |
| Lista de pacientes | banco/serviço | Coleção recuperada do SQL |
| Dicionário de posições por ID | painel | Buscar a posição de cada paciente |
| Dicionário de protocolo | paciente | Respostas das dez perguntas sem dez colunas extras |
| JSON | eventos/protocolo | Serialização legível de detalhes e fotografias |
| Tabelas relacionais | SQLite | Persistência, referências e transações |
| Session State | app | Escolha da base de demonstração, relógio e mensagem de retorno |

## Eventos persistidos

`ENTRADA_FILA`, `EMERGENCIA_IMEDIATA`, `CHAMADA`, `SAIDA_FILA_INICIO`, `AUSENCIA_RECHAMADA`, `SAIDA_AUSENCIA_DEFINITIVA`, `FIM_ATENDIMENTO`, `REAVALIACAO` e `ALERTA_SLA`.

Não se deve confundir saída da fila com conclusão: o paciente sai ao começar atendimento, mas só conclui quando há registro de fim. Emergência não entra artificialmente na fila regular.

`BancoDados.salas_ocupadas(conexao)` lê a sala na última chamada dos pacientes ativos. `ServicoTriagem.salas_ocupadas()` disponibiliza essa consulta para a interface. Ausência, conclusão ou encaminhamento P1 liberam a sala pela mudança do estado.
