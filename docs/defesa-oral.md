# Defesa oral — como explicar o projeto de triagem hospitalar

Este material acompanha o código implementado. Estude com o editor e o simulador abertos, reproduza os exemplos e tente explicar cada decisão com suas palavras. A proposta será discutida em 10/11/2026 e a apresentação final está prevista para 24/11/2026.

## 1. Apresente a ideia em quarenta segundos

“Desenvolvemos um simulador de triagem hospitalar em Python, com orientação a objetos, interface Streamlit e banco SQLite. Um profissional informa a classificação de risco de P1 a P5. O sistema organiza a fila por prioridade e chegada, acompanha a espera e registra cada atendimento. Para reduzir o adiamento dos pacientes de menor prioridade, criamos uma cota administrativa com proteção para os casos mais críticos. O histórico permite conferir o que aconteceu e o motivo de cada chamada.”

Prepare-se para demonstrar cada frase. A pulseira é uma identificação vinculada ao ID. O cadastro P1 permite identificação rápida. A classificação é informada por quem opera o sistema. O código registra e compara essa prioridade numérica.

## 2. O que veio do professor e o que foi decidido no projeto

O registro do enunciado está em `docs/enunciado-e-decisoes.md`. Ele pede Python com POO, Streamlit, fila de prioridade, criticidade, mitigação ativa de starvation, comparação de espera com SLA, SQL transacional, relatório, UML, dicionário, README e histórico de desenvolvimento. A apresentação final tem 3 minutos de problema, 7 de demonstração e 10 de arguição individual.

O Miro orientou o fluxo integrado de chegada, protocolo, classificação, fila, chamada, reavaliação e histórico. O planejamento adotou os prazos 0, 10, 60, 120 e 180 minutos. A implementação adotou SQLite, uma vaga regular, alerta aos 80%, uma rechamada após dois minutos, intervalo de cinco minutos entre solicitações de reavaliação e cota após três chamadas regulares.

Esses parâmetros são escolhas explícitas para a simulação. Peça ao professor que valide a política e a representação da criticidade por P1–P5. Se ele exigir uma pontuação calculada a partir de variáveis, esse cálculo deverá ser especificado e implementado. O código atual recebe a avaliação humana e utiliza seu nível numérico na seleção.

## 3. Tecnologias e função de cada uma

| Recurso | Uso concreto | Explicação ao professor |
|---|---|---|
| Python | Classes, regras, cálculos e integração | Concentra a lógica em módulos pequenos. |
| Streamlit 1.66.1 | Formulários, navegação, tabelas e atualização da fila | Transforma o programa Python em uma interface web interativa. |
| SQLite e `sqlite3` | Persistência em arquivo SQL local | Guarda estado, contador da cota e eventos sem exigir instalação de servidor de banco. |
| `heapq` | Construção do min-heap e retirada da menor chave | Representa a seleção por prioridade. |
| `dataclasses` | Classes de dados e conversão para dicionários | Reduz código repetitivo no modelo de paciente. |
| `contextlib` | Contextos de conexão e transação | Garante commit, rollback e fechamento nos pontos definidos. |
| `json` | Protocolo, detalhes dos eventos e fotografias da fila | Guarda estruturas de campos variáveis como texto JSON. |
| `time`, `datetime`, `zoneinfo` | Instantes e exibição de horários | Calcula em segundos e mostra horário de São Paulo. |
| `uuid` e `pathlib` | Bases separadas de demonstração e caminhos | Cada nova demonstração recebe seu arquivo próprio. |
| HTML e CSS | Tabela, pulseiras, cores, bordas e adaptação ao celular | Complementam os componentes do Streamlit. |
| Git e GitHub | Histórico e versões | Registram alterações reais e resultados das etapas. |
| `unittest` e Streamlit AppTest | Verificação automatizada | Exercitam regras, banco e percursos da interface. |
| Playwright | Ensaio no Chrome | Confere interações reais, aparência e navegação em três larguras. |

O ambiente local foi validado com Python 3.14.7. Streamlit é a dependência direta de execução fixada em `requirements.txt`. Playwright é uma ferramenta opcional de verificação. As bibliotecas como `heapq` e `sqlite3` pertencem à biblioteca padrão do Python.

## 4. Explique a arquitetura seguindo uma ação

```text
Pessoa usa o formulário em app.py
    → ServicoTriagem valida a operação
    → FilaPrioridade escolhe, quando há chamada
    → BancoDados salva estado e evento na transação
    → app.py consulta novamente e apresenta o resultado
```

| Arquivo | Responsabilidade |
|---|---|
| `app.py` | Cinco telas operacionais, formulários, navegação e mensagens. |
| `triagem/modelos.py` | Paciente, configurações, prioridades, relógios e cálculos de SLA. |
| `triagem/fila.py` | Elegibilidade, seleção por heap, cota e previsão da ordem. |
| `triagem/servico.py` | Cadastro, chamada, presença, ausência, conclusão e reavaliação. |
| `triagem/banco.py` | Conexões, SQL, transações, histórico e exportação. |
| `sql/schema.sql` | Tabelas, restrições, índices e gatilhos. |
| `triagem/cenarios.py` | Dados fictícios e cenários reproduzíveis. |
| `triagem/interface.py` | Componentes visuais reutilizados. |
| `assets/interface.css` e `static/` | Estilos, fonte local, marca e fotografia das pulseiras. |
| `estudar.py` | Aplicativo separado para os materiais do grupo. |

Essa divisão permite testar a regra de chamada sem abrir o navegador. Uma mudança de cor acontece na interface. Uma mudança na política de seleção acontece na fila. A transação continua concentrada no banco.

## 5. Onde está a orientação a objetos

**Classe e objeto.** `Paciente` define os campos e os comportamentos de uma passagem. Cada cadastro gera uma instância com ID, nome, prioridade, chegada e estado próprios. O mesmo indivíduo pode voltar em outra passagem, com outro registro.

**Atributos e métodos.** `prioridade` e `chegada` são atributos. `espera_min(agora)` e `situacao_sla(agora)` calculam resultados a partir dos dados da instância.

**Dataclass.** `@dataclass` gera métodos como o construtor. `field(default_factory=dict)` cria um dicionário de protocolo para cada objeto, evitando compartilhar um dicionário mutável entre pacientes. `Configuracao` usa `frozen=True` para impedir atribuições posteriores comuns aos seus campos.

**Herança e polimorfismo.** `RelogioSimulado` herda de `Relogio` e redefine `agora()`. O serviço chama esse mesmo método ao usar o tempo real ou o tempo controlado da demonstração.

**Composição e dependências.** `ServicoTriagem` recebe um objeto `BancoDados`, um relógio e uma configuração, e cria uma `FilaPrioridade`. Passar essas dependências permite usar um banco temporário e um relógio controlado nos testes.

**Encapsulamento.** As responsabilidades ficam organizadas nas classes. Os atributos são públicos por convenção neste projeto, e não há autenticação que impeça acesso direto ao arquivo SQLite. As validações do serviço e as restrições do banco protegem os percursos previstos da aplicação.

**Anotações de tipo.** `int | None` significa inteiro ou ausência de valor. As anotações documentam os tipos. A validação em tempo de execução é feita pelos testes condicionais e pelas restrições SQL.

**Sintaxe para explicar no editor.** `self` é a instância que está executando o método. `__init__` inicializa o objeto. `return` entrega o resultado ao chamador. `None` representa ausência de resultado ou horário ainda não registrado. `raise ValueError` interrompe uma operação inválida e permite que a interface apresente a mensagem. Em `Paciente(**dados)`, as chaves do dicionário são passadas como argumentos nomeados ao construtor.

## 6. Fila de prioridade, FIFO e desempate

As prioridades são P1 vermelho imediato, P2 laranja 10 minutos, P3 amarelo 60 minutos, P4 verde 120 minutos e P5 azul 180 minutos. O menor número indica maior prioridade.

Abra `FilaPrioridade.selecionar` e explique este trecho real.

```python
heap = [(p.prioridade, p.chegada, p.id) for p in elegiveis]
heapq.heapify(heap)
_, _, proximo_id = heapq.heappop(heap)
```

1. A compreensão de lista cria uma tupla por paciente elegível.
2. As tuplas são comparadas da esquerda para a direita.
3. Primeiro vence a menor prioridade numérica.
4. Na mesma prioridade, vence o menor instante de chegada, implementando FIFO.
5. Se a chegada também empatar, vence o menor ID.
6. `heapify` monta o min-heap. `heappop` retira a menor chave.
7. O código encontra o objeto pelo ID e verifica se a cota administrativa deve mudar a escolha.

Exemplo com instantes simplificados.

| Paciente | Chave |
|---|---|
| Ana | (3, 100, 1) |
| Bia | (2, 110, 2) |
| Caio | (3, 90, 3) |

A ordem regular é Bia, Caio, Ana. Bia tem maior prioridade clínica. Caio chegou antes de Ana dentro de P3.

O heap garante a menor chave na raiz. A lista interna inteira não precisa estar ordenada. A fila persistida está no SQL, e o heap é temporário, reconstruído a partir dos pacientes elegíveis em cada seleção.

## 7. Starvation e cota administrativa

Starvation é o adiamento indefinido de alguém enquanto outros recebem atendimento. Em prioridade estrita, a chegada contínua de P3 pode adiar um P5 continuamente.

A cota exige simultaneamente estas condições.

- O contador atingiu pelo menos três chamadas regulares.
- Existe P4 ou P5 que atingiu seu prazo de SLA.
- Não há P2 elegível nem P3 elegível em risco ou excedido. O algoritmo também protege P1 quando testado isoladamente.

Quando as condições se cumprem, a seleção escolhe o P4/P5 elegível mais antigo pela chegada e ID, registra `COTA_JUSTICA` e zera o contador. Em uma chamada regular, registra `PRIORIDADE_FIFO` e incrementa o contador.

O contador mede chamadas. Uma chamada seguida de ausência também participou da contagem. O cadastro P1 é encaminhado diretamente e não usa esse contador da fila regular.

No cenário **Justiça sob fluxo P3**, ID 1 é P5 com 180 minutos de espera. Os IDs 2 a 7 são P3 recém-chegados. As quatro chamadas são **2, 3, 4, 1**. O P5 mantém a classificação P5 e começa depois de aproximadamente 183 minutos, pois o atalho avança um minuto por atendimento concluído.

Explique o limite com clareza. A cota reduz o adiamento quando as proteções permitem. Com demanda crítica contínua superior à capacidade, pode haver atraso prolongado. O exemplo registra a violação do SLA do P5.

## 8. SLA, espera, estimativa e reavaliação

SLA é o prazo de referência para iniciar o atendimento. Espera é o tempo acumulado desde a chegada. Estimativa é uma previsão calculada com posição, vaga ocupada e duração média de atendimentos regulares concluídos.

```text
prazo_sla = chegada + minutos_da_prioridade × 60
espera_em_minutos = (instante_de_referência − chegada) / 60
```

Antes de iniciar, a referência é o relógio atual. Após o início, usa-se `inicio`. Em ausência definitiva sem atendimento, usa-se `fim`. Por isso a espera deixa de crescer ao iniciar o atendimento.

Para P2, o prazo é dez minutos. Aos oito minutos entra em risco. Aos dez exatos ainda é possível iniciar dentro do prazo. Acima de dez minutos ocorre excesso. O código testa `>`, não `>=`, para o excesso.

Em reavaliação, o profissional informa prioridade, justificativa e sua identificação. A chegada permanece e o prazo passa a ser o menor entre o prazo anterior e o prazo calculado pela nova prioridade a partir da chegada original.

```python
paciente.prazo_sla = min(
    paciente.prazo_sla,
    paciente.chegada + PRIORIDADES[prioridade][2] * 60
)
```

Exemplo. Um P4 que chegou às 10h tinha prazo às 12h. Se passar a P2 às 10h30, o novo prazo será 10h10. O painel mostrará atraso porque a regra conserva a espera original. É uma política do simulador a validar com o professor.

O monitoramento mantém alertas visíveis e evita inserir o mesmo evento em toda atualização. Depois de uma reavaliação, aguarda cinco minutos antes de registrar uma nova solicitação de alerta. O painel da fila atualiza a cada cinco segundos com a sessão aberta. Esse mecanismo não é um monitor de segundo plano independente.

Sem amostra de atendimentos regulares concluídos, a estimativa usa dez minutos didáticos por atendimento. Se a vaga regular está ocupada, conta também essa ocupação como uma duração média. É uma aproximação do instante observado.

## 9. Ciclo completo e regras de ausência

```text
AGUARDANDO → CHAMADO → EM_ATENDIMENTO → CONCLUIDO
                ↓
           primeira ausência → AGUARDANDO, elegível após 2 min
           segunda ausência → AUSENTE
```

O cadastro P1 e a reavaliação para P1 colocam o paciente em atendimento imediato. Há uma vaga regular simulada, reservada quando um paciente regular está chamado ou em atendimento.

Ao registrar a primeira ausência, o sistema preserva a chegada e define `elegivel_em`. Durante dois minutos esse paciente fica fora da seleção, e outros podem ser chamados. Ao atingir o instante, ele volta a ser elegível. A seleção depende das prioridades e da cota naquele momento. A segunda ausência encerra a passagem.

A conclusão exige que o estado seja `EM_ATENDIMENTO` e que a observação tenha conteúdo, com até 2.000 caracteres. O serviço remove espaços nas extremidades, grava o fim e registra `FIM_ATENDIMENTO`. A descrição está no JSON `detalhe` desse evento, sob a chave `observacao`. A tela de histórico extrai esse texto.

## 10. Explique o banco de dados

| Tabela | Dados | Chave |
|---|---|---|
| `pacientes` | Estado atual de cada passagem, prioridade, horários, protocolo e contagens | `id`, chave primária autoincremental |
| `eventos` | Histórico cronológico, detalhes e fila antes/depois | `id` e chave estrangeira `paciente_id` |
| `controle` | Contador compartilhado da cota | `chave`, com registro `regulares_seguidos` |

Um registro de paciente pode ter vários eventos. Essa é a relação um-para-muitos. O projeto usa um modelo relacional híbrido com campos JSON para protocolo, detalhes e fotografias da fila.

`CHECK` restringe prioridade, idade, estado e contagens. `NOT NULL` exige dados. `PRAGMA foreign_keys = ON` ativa a verificação de referências em cada conexão. Há índices para consultas de fila e histórico.

Uma fotografia da fila é uma lista JSON de registros, e não uma imagem. Ela é armazenada ordenada por prioridade, chegada e ID. Para explicar uma escolha pela cota, consulte também o motivo do evento e o contador. A fotografia sozinha não representa a previsão completa de atendimento com a cota.

Consultas para estudar em uma cópia da base ou no SQL exportado.

```sql
SELECT id, nome, prioridade, estado, chegada, inicio, fim
FROM pacientes
ORDER BY chegada, id;

SELECT id, paciente_id, tipo,
       json_extract(detalhe, '$.motivo') AS motivo
FROM eventos
WHERE tipo = 'CHAMADA'
ORDER BY id;

SELECT p.nome, json_extract(e.detalhe, '$.observacao') AS descricao
FROM eventos e
JOIN pacientes p ON p.id = e.paciente_id
WHERE e.tipo = 'FIM_ATENDIMENTO'
ORDER BY e.id;
```

Os gatilhos impedem UPDATE e DELETE acidentais na tabela de eventos. Eles protegem a auditoria no uso previsto, mas quem controla o arquivo pode alterar o próprio esquema. Portanto, o registro não é uma auditoria criptograficamente inviolável.

## 11. Transação, concorrência e SQL parametrizado

Chamar alguém exige mudar seu estado, incrementar chamadas, atualizar o contador da cota e inserir um evento. O bloco `BancoDados.transacao` usa `BEGIN IMMEDIATE`, confirma com `commit` se tudo funcionar e executa `rollback` se ocorrer exceção.

Se a gravação do evento falhar, as mudanças anteriores daquela transação são desfeitas. O teste injeta essa falha e confere o resultado.

`BEGIN IMMEDIATE` reserva a escrita antes de ler e decidir. Duas sessões compartilham o mesmo arquivo no modo local. A segunda escrita aguarda e depois relê o estado atualizado, impedindo duas chamadas para a mesma vaga. Existe timeout de dez segundos para obter a conexão/bloqueio conforme a operação.

Os valores fornecidos pelo usuário entram por marcadores `?` no SQL. As colunas usadas na montagem de INSERT e UPDATE vêm dos campos da classe. O usuário não fornece os nomes das colunas.

`@contextmanager` e `yield` permitem usar `with`. O bloco empresta a conexão à operação e depois confirma ou desfaz a transação. Um `finally` garante o fechamento da conexão.

## 12. Percurso do botão até o SQL

Abra o editor e siga esta sequência em voz alta.

1. `tela_fila`, em `app.py`, apresenta **Chamar próximo paciente**.
2. O botão passa uma operação para `acao`. A expressão `lambda` permite executar essa operação dentro do tratamento de erros.
3. `ServicoTriagem.chamar_proximo` verifica disponibilidade e abre a transação.
4. Carrega os pacientes e impede a chamada se a vaga regular estiver ocupada.
5. Consulta o contador e pede à fila uma seleção com motivo.
6. Obtém a fotografia anterior, altera para `CHAMADO`, incrementa tentativas e grava o instante.
7. Salva paciente, contador e evento `CHAMADA` dentro da mesma transação.
8. Ao sair do bloco, o banco confirma as gravações.
9. `acao` registra mensagem, encaminha para Atendimentos e solicita `st.rerun()`.
10. A interface lê os dados atualizados e mostra os botões de presença e ausência.

Faça o mesmo percurso para finalizar. Antes da transação, o serviço valida a observação. Dentro dela verifica o estado, grava a conclusão e registra o evento com descrição.

## 13. Streamlit, sessão e demonstração

Streamlit executa o script para montar a página e repete a execução em interações. `st.session_state` preserva a navegação, o formulário de conclusão aberto, o identificador da demonstração e o relógio controlado durante a sessão.

`st.form` reúne as entradas para envio pelo botão do formulário. `st.rerun()` pede uma nova execução para refletir uma operação. `@st.fragment(run_every="5s")` atualiza o trecho da fila periodicamente.

Em **Operação local**, os registros ficam em `data/triagem.db` com relógio real. Em **Demonstração**, cada cenário preparado cria `data/demo-<token>.db`, com relógio simulado. O token está na sessão. Uma nova sessão não recupera automaticamente o token da demonstração anterior, embora seu arquivo possa continuar no disco.

O link `?demonstracao=proposta` prepara o cenário inicial apenas quando a nova sessão ainda não tem base de demonstração. Navegar entre as telas conserva essa base.

A aplicação principal está na porta 8501. `estudar.py` abre os materiais do grupo separadamente na porta 8502. O menu da aplicação principal contém cadastro, fila, atendimentos, reavaliação e histórico.

## 14. Custos e limites que você deve saber defender

| Operação | Custo em memória, além de SQL |
|---|---|
| Construir o heap | O(n) |
| Retirar a menor chave de um heap pronto | O(log n) |
| Seleção completa deste projeto | O(n), pois reconstrói o heap e faz varreduras |
| Prever toda a ordem dos n elegíveis | O(n²), por repetir as seleções |

A leitura do banco ainda considera todos os registros consultados. Os logs guardam fotografias proporcionais ao tamanho da fila, podendo crescer como O(E × n) com E eventos e filas de tamanho semelhante.

O heap foi escolhido para representar a estrutura estudada. Um `min` também teria custo O(n) nesta seleção completa. Manter um heap persistente exigiria tratar atualizações de risco e ausências sem deixar estruturas divergentes. A reconstrução simplifica a consistência com o SQL.

O sistema é um simulador acadêmico com dados fictícios. Faltam recursos para operação hospitalar real, como autenticação clínica, controle de acesso e protocolos clínicos validados. O teste com 200 pacientes demonstra esse cenário de carga, sem estabelecer capacidade máxima ou garantia de tempo de resposta.

## 15. Como provar que funciona

Use `python -m unittest discover -v`. Há testes de domínio, serviço/SQL, interface, representação segura de dados e abertura dos materiais separados.

- **Ordenação e empate** mostram prioridade, chegada e ID.
- **Cota e proteções** mostram P5 escolhido e P2/P3 em risco protegidos.
- **Fronteiras de tempo** distinguem antes, no limite e depois do SLA.
- **Rollback** prova que uma falha na auditoria não deixa o estado parcialmente alterado.
- **Concorrência** usa chamadas simultâneas para testar a vaga única.
- **Restauração do SQL** reconstrói a base e verifica integridade.
- **AppTest** percorre cadastro, atendimento, reavaliação, ausência e histórico.
- **Chrome** verifica menu, campos, lista, finalização e adaptação a 1440, 390 e 325 px.

O workflow em `.github/workflows/testes.yml` instala dependências, executa testes e gera o exemplo auditado. A verificação no Chrome é um passo local adicional.

## 16. Perguntas para treinar sem consultar o texto

Responda primeiro de memória. Depois, confira a seção indicada e mostre o trecho de código.

| Pergunta | O que uma boa resposta precisa conter |
|---|---|
| Como o sistema classifica risco? | Avaliação humana registrada como P1–P5 e uso da prioridade numérica na seleção. |
| Por que o P1 não está na fila? | Encaminhamento direto, registro do início e evento auditável. |
| Por que o menor ID desempata? | Ordem determinística e comparação de valores simples. |
| O heap está totalmente ordenado? | Propriedade da raiz e necessidade de repetir seleção para prever toda a ordem. |
| O que ativa a cota? | Três chamadas regulares, P4/P5 no prazo atingido e ausência de casos protegidos. |
| Quem ganha entre um P4 novo e um P5 antigo elegíveis à cota? | A menor chegada e, se necessário, o menor ID. |
| Uma ausência conta na cota? | A chamada já incrementou o contador. |
| Por que o P5 pode continuar atrasado? | A cota depende das proteções e não apaga a espera anterior. |
| Reavaliação zera o tempo? | Chegada preservada e prazo limitado pelo menor dos dois valores. |
| Qual população entra na taxa de SLA? | Pacientes que iniciaram atendimento, incluindo P1. Cumprimento compara início com prazo. |
| O que acontece sem amostra? | Taxa de SLA sem amostra e previsão com duração didática de dez minutos. |
| O que acontece se o SQL falhar no meio? | Rollback de toda a transação. |
| Onde fica a descrição de conclusão? | JSON detalhe do evento FIM_ATENDIMENTO, chave observacao. |
| O professor pode repetir o resultado? | Relógio simulado, cenários e testes determinísticos. |
| Qual é a maior limitação de desempenho? | Previsão O(n²), varredura dos registros e volume de fotografias na auditoria. |
| Como foi desenvolvido? | Requisitos e Miro, regras e SQL, interface, testes, documentação e revisões incrementais. |

Sobre autoria, descreva o uso de assistência de IA e a contribuição real de cada integrante conforme as regras da disciplina. Mostre o que vocês estudaram, validaram e alteraram. Cada pessoa deve conseguir reproduzir os exemplos e justificar as decisões que apresenta.

## 17. Ensaio para terça-feira e apresentação final

**Sessão de 60 minutos sugerida.** Reserve 10 minutos para explicar objetivo e arquitetura de memória, 15 para ordenar as tuplas e simular a cota em papel, 15 para seguir chamada e conclusão até o SQL, 10 para reproduzir um teste e 10 para responder perguntas com os materiais fechados.

**Na rodada seguinte.** Comece pelas respostas em que travou. Troque os valores do exemplo para evitar apenas decorar a sequência. Inclua um P2 e explique por que ele bloqueia a cota.

**Para a proposta de 10/11.** Use `demonstracao-proposta.md`, mostre o sistema funcionando e anote as validações do professor sobre criticidade, cota e parâmetros.

**Para 24/11.** Ensaie os 3+7+10 minutos do enunciado. Deixe editor, Miro, aplicação principal e SQL de exemplo preparados. Os materiais de estudo ficam no aplicativo separado. Distribua as falas conforme o número real de integrantes e prepare todos para perguntas sobre o fluxo completo.

Você está pronto quando consegue explicar uma decisão, localizar seu código, prever o resultado de um exemplo diferente e reproduzir esse resultado no sistema.
