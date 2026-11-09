# Guia de estudos dos módulos

O material completo de preparação está em [Defesa oral — como explicar o projeto](defesa-oral.md). Abra `Iniciar-estudos.cmd` para consultar os documentos em `http://localhost:8502/`, separadamente do aplicativo de apresentação.

O objetivo é conseguir demonstrar o programa e explicar o caminho de uma ação até o SQL. Leiam o código e executem os cenários; decorar este texto não substitui compreender a implementação.

## Sequência recomendada

| Ordem | Arquivo | Entender e explicar |
|---|---|---|
| 1 | `triagem/modelos.py` | Atributos de Paciente, dataclass, tipos, métodos de espera/SLA, configuração imutável |
| 2 | `triagem/fila.py` | Tuplas, min-heap, FIFO, elegibilidade, cota e limites da justiça |
| 3 | `sql/schema.sql` e `triagem/banco.py` | Tabelas, PK/FK, restrições, parâmetros, transação, rollback, fechamento de conexão |
| 4 | `triagem/servico.py` | Validações, estados, coordenação entre objetos, auditoria, métricas |
| 5 | `triagem/cenarios.py` e `exemplos/demonstracao.py` | Relógio simulado, dados fictícios, reprodução de testes e SQL |
| 6 | `app.py`, `triagem/interface.py` e `tests/` | Formulários, Session State, rerun, fragmento, testes de unidade/integração/interface |

## Objetos e orientação a objetos

Uma classe define dados e comportamentos. `Paciente` é a classe; a pessoa fictícia cadastrada é uma instância. `p.espera_min(agora)` usa os dados daquela instância. `@dataclass` gera o construtor a partir dos campos; não é necessário escrever dezenas de atribuições repetidas.

`ServicoTriagem` usa objetos de outras classes: recebe `BancoDados` e `Relogio`, e constrói `FilaPrioridade`. Isso é colaboração/composição. `RelogioSimulado` herda de `Relogio` e oferece o mesmo método `agora`; o serviço funciona com ambos. Essa substituição é o exemplo de polimorfismo efetivamente usado no projeto.

Os métodos de domínio são públicos por convenção Python. A separação de responsabilidades oferece encapsulamento lógico, mas não impede acesso externo aos atributos. Não afirmem que existem atributos privados ou herança entre paciente e profissional: essas estruturas não estão no código.

## Percurso para rastrear no código

1. Em `app.py`, localizar o botão `Chamar próximo paciente`.
2. Seguir a chamada até `ServicoTriagem.chamar_proximo`.
3. Explicar a vaga ocupada, o contador e `FilaPrioridade.selecionar`.
4. Mostrar a chave do heap e a possível exceção pela cota.
5. Mostrar `BancoDados.salvar` e `registrar` dentro da mesma transação.
6. Abrir `Histórico e SQL` e localizar o evento `CHAMADA` correspondente.

## Exercícios por módulo

| Módulo | Exercício prático | Resultado que deve explicar |
|---|---|---|
| Modelos | Preparar P2, avançar de 8 para 10 e 11 min | Risco no limite; excesso somente acima de 10 |
| Fila | Preparar justiça e executar 4 atendimentos | IDs 2,3,4,1; P5 permanece P5 |
| SQL | Baixar `logs.sql` e restaurar em base vazia | Schema, pacientes, contador e eventos recuperados |
| Serviço | Registrar duas ausências com avanço de 2 min | Sem terceira chamada; chegada original preservada |
| Simulação | Executar `python -m exemplos.demonstracao` | Mesma ordem de atendimento e métricas reproduzíveis |
| Interface | Trocar demonstração por operação local | Bases diferentes e relógios diferentes |
| Testes | Ler o teste de rollback antes de executá-lo | Falhar ao registrar evento não pode deixar o estado alterado |

## Perguntas para arguição

**Por que usar heap?** Para representar uma fila em que a menor chave tem preferência. Nesta implementação o heap é reconstruído; a seleção completa custa O(n), e não apenas O(log n).

**A lista do heap está ordenada?** Não. Só a relação de heap garante que a raiz é a menor chave. Para mostrar toda a ordem, o programa simula seleções.

**Como o ID ajuda?** Evita ambiguidade no empate completo e permite referenciar paciente nos eventos SQL.

**Por que não aumentar a prioridade do P5 automaticamente?** Prioridade clínica vem da avaliação humana. A cota muda a ordem administrativa e registra o motivo.

**O sistema elimina starvation em qualquer situação?** Não. A cota atua quando as proteções de maior risco permitem. Em sobrecarga crítica contínua, a capacidade é insuficiente para garantir todos os prazos.

**SLA e estimativa são iguais?** Não. SLA é um limite de referência; estimativa é uma previsão baseada em pessoas à frente e duração média.

**Onde o estado da fila fica salvo?** Na tabela pacientes, com prioridade, chegada, estado e elegibilidade. O heap é uma estrutura temporária reconstruída a partir desses registros.

**Por que usar BEGIN IMMEDIATE?** Para obter a escrita de forma exclusiva antes de selecionar e atualizar, evitando que duas sessões chamem pacientes simultaneamente para a mesma vaga.

**O context manager de sqlite3 fecha conexão?** Não por si só. Por isso a classe BancoDados tem `finally: conexao.close()`; nos testes, a conexão auxiliar usa `closing`.

**Por que o SLA do P5 falha na demonstração?** Ele já esperou 180 minutos antes de iniciar o fluxo P3. A cota reduz o adiamento adicional, mas não altera o passado nem finge atendimento dentro do prazo.

**Existe classificação automática de sintomas?** Não. O projeto registra a decisão de quem avalia. O enunciado não fornece um protocolo clínico computável.

## Preparação até 24/11

- 04–09/11: todos executam o projeto e estudam modelos, fila e estados.
- 10–15/11: cada integrante faz uma melhoria própria pequena, testada e registrada com sua conta; revisar em conjunto.
- 16–20/11: ensaiar explicação individual e praticar SQL, justiça, ausência e reavaliação.
- 21–23/11: ensaio completo de 20 min, revisar dados antes de tornar GitHub público, conferir notebook e versão final.
- 24/11: usar a versão ensaiada, abrir o Streamlit antes da sessão e manter o SQL de exemplo disponível.

Distribuam os temas conforme a quantidade real de integrantes. Todos devem entender o fluxo inteiro; não inventem autoria ou commits para preencher o histórico.
