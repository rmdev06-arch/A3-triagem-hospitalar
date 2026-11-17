# Relatório técnico — A3: Triagem Hospitalar

**Disciplina:** Algoritmos, Modelagem OO, Auditoria e Aplicação em Casos Reais  
**Entrega/apresentação:** 24/11/2026  
**Versão:** implementação de 03/11/2026  
**Integrantes:** preencher com os nomes reais do grupo (até 6).

## 1. Problema e objetivo

Uma fila comum, por ordem de chegada, não representa a urgência de um atendimento hospitalar. Uma fila estrita por prioridade também cria um problema: pacientes de baixa prioridade podem continuar esperando enquanto chegam casos mais urgentes. Esse adiamento é chamado de starvation ou inanição.

O projeto simula o cadastro, a classificação humana de risco, a espera e o atendimento. Seu objetivo é tornar explícitos os critérios de seleção, mitigar esperas indefinidas e manter um histórico verificável das mudanças. O sistema mede SLA; não promete cumprir todos os prazos sob qualquer carga.

O cenário foi modelado pelo grupo no [Miro](https://miro.com/app/board/uXjVHkZ_DIw=/). O enunciado oficial fornecido tem duas páginas e exige POO, Streamlit para Python, fairness ativo, auditoria SQL, modelagem, versionamento e demonstração individual. Os tempos clínicos não são definidos no PDF; os usados aqui vêm do Miro e precisam de validação com o professor.

## 2. Escopo implementado

- Identificador único por passagem pelo simulador, associado à pulseira registrada.
- Emergência P1 com identificação rápida e início imediato, sem bloquear o fluxo para preencher o protocolo completo.
- Cadastro regular com idade, profissional e as dez perguntas do protocolo de segurança.
- Classificação P2–P5 selecionada pelo profissional; reavaliação humana pode atribuir P1–P5.
- Fila, previsão de posição, estimativa de espera, SLA individual, alertas e solicitação de reavaliação.
- Chamadas, comparecimento, início, conclusão e uma repetição após ausência.
- Estado persistente, auditoria de entradas e saídas, histórico, métricas e arquivo SQL executável.
- Simulações reproduzíveis de justiça, ausência, SLA, emergência e 200 pacientes.

O programa não classifica sintomas automaticamente. Essa decisão permanece humana porque o material não fornece um algoritmo clínico validado. Cada registro representa uma visita; não há prontuário longitudinal com CPF ou cadastro mestre de pessoas.

## 3. Regras de negócio

| Prioridade | Descrição | Cor textual | SLA de referência |
|---|---|---|---|
| P1 | Emergência | Vermelho | Imediato |
| P2 | Muito urgente | Laranja | 10 min |
| P3 | Urgente | Amarelo | 60 min |
| P4 | Pouco urgente | Verde | 120 min |
| P5 | Não urgente | Azul | 180 min |

A criticidade é o inteiro atribuído na avaliação: quanto menor o número, maior a urgência. A chave regular é `(prioridade, chegada, id)`. O ID desempata chegadas com o mesmo instante. Não há fórmula de diagnóstico inferida de sintomas.

O relógio de espera começa na chegada e termina no início do atendimento. Ausência definitiva encerra o relógio sem contar como atendimento. Reavaliação e rechamada mantêm a chegada original. O prazo é `chegada + SLA × 60`; uma reavaliação pode antecipá-lo, mas nunca ampliar o prazo já assumido.

Aos 80% da janela surge `EM_RISCO`; acima do prazo surge `EXCEDIDO`. Início exatamente no limite cumpre o SLA. Uma solicitação pendente permanece visível e não gera um novo log a cada atualização. Depois de reavaliado, um paciente ainda em risco pode gerar nova solicitação após cinco minutos.

Há três consultórios fixos. Cada um aceita uma chamada pendente ou atendimento regular por vez. A sala escolhida é salva no detalhe JSON do evento CHAMADA, sem modificar as tabelas. Registros anteriores sem sala correspondem ao Consultório 1. P1 mantém encaminhamento emergencial separado e imediato. A reserva da sala e a seleção pela fila ocorrem na mesma transação.

Na primeira ausência, o paciente volta a aguardar, mantendo sua antiguidade, mas só fica elegível após dois minutos. Outros pacientes podem ser chamados durante esse intervalo. A segunda ausência encerra como `AUSENTE`. As transições inválidas são recusadas antes da gravação.

## 4. Algoritmo e mecanismo de justiça

O heap seleciona a menor chave regular. Após três chamadas regulares, a próxima seleção pode usar uma cota: escolhe o P4/P5 há mais tempo esperando que tenha atingido seu prazo. A cota fica bloqueada se houver P2 elegível ou P3 com SLA em risco/excedido; P1 já segue seu fluxo imediato. A escolha pela cota zera o contador, salvo em SQL entre reinícios.

Essa é uma mudança administrativa na ordem, não uma mudança de risco. Um paciente P5 chamado pela cota continua P5. O evento `CHAMADA` identifica o critério utilizado. Alertas, sozinhos, apenas identificariam starvation; a cota efetivamente muda a seleção.

A proteção às prioridades maiores limita a garantia: sob fluxo contínuo de casos protegidos não há espera máxima garantida aos demais. O algoritmo mitiga inanição quando existe capacidade para a cota; não elimina o conflito entre sobrecarga e prazos. A regra de cota é uma escolha do projeto a validar com o docente.

## 5. Modelagem orientada a objetos

`Paciente` reúne dados e cálculo de espera/SLA. `Configuracao` agrupa parâmetros imutáveis. `FilaPrioridade` encapsula seleção e previsão. `BancoDados` concentra SQL e transações. `ServicoTriagem` coordena os casos de uso. `Relogio` fornece tempo real e `RelogioSimulado` especializa esse comportamento para testes e demonstração.

O serviço recebe banco e relógio pelo construtor e cria sua fila. Essa passagem explícita de objetos permite testes sem rede e sem esperar minutos reais. Não há servidor de API, ORM, contêineres ou camadas adicionais que não contribuam para o objetivo didático.

O [UML completo](arquitetura/classes.md), o [dicionário](dicionario.md) descrevem os nomes que existem no código.

## 6. Persistência e auditoria

SQLite guarda `pacientes`, `eventos` e `controle`. `BEGIN IMMEDIATE` serializa operações de escrita. Mudança de estado, contador da cota e evento são confirmados juntos. Se a gravação do evento falhar, o estado e o contador voltam ao valor anterior pelo rollback.

Eventos guardam paciente, instante, tipo, detalhes JSON e fotografias da fila antes/depois. Essas fotografias são ordenadas pela chave clínica e incluem estados/elegibilidade; a escolha administrativa concreta fica no detalhe da chamada. O aplicativo não oferece edição ou exclusão de eventos. Triggers recusam alterações acidentais por SQL, mas um administrador com acesso ao arquivo pode remover essas proteções. Não há alegação de auditoria criptográfica.

O botão de exportação gera uma planilha Excel (.xlsx) com abas de pacientes e histórico, filtros e datas locais. A exportação SQL permanece disponível no módulo BancoDados para auditoria técnica e testes. `sql/schema.sql` é o esquema inicial; `sql/logs.sql` é um exemplo executável com dados fictícios. A restauração foi testada em banco vazio com `integrity_check` e `foreign_key_check`.

## 7. Interface e observação

O Streamlit apresenta cinco áreas: cadastro e risco, fila de espera, atendimentos, reavaliação e histórico/SQL. O painel usa um fragmento que atualiza a cada cinco segundos enquanto a sessão está aberta. A aplicação não possui monitor de segundo plano quando não há painel ativo.

O aplicativo usa exclusivamente operação local, com relógio real e persistência em `data/triagem.db`. Os cenários e o relógio simulado permanecem disponíveis para testes, sem controles de demonstração na interface.

Posição e estimativa são fotografias, sujeitas a novas chegadas e reavaliações. A estimativa agrupa a posição e os consultórios ocupados em lotes de três vagas e multiplica os lotes pela duração média dos atendimentos regulares concluídos; antes de haver amostra, usa dez minutos. É uma aproximação, sem prever a duração restante de cada consulta. O SLA é apresentado separadamente.

## 8. Validação realizada

A suíte do projeto contém 42 testes. Cobrem SLA, FIFO, justiça, ausência, reavaliação, emergência, concorrência, rollback, reinício, SQL, Excel protegido e percursos Streamlit. Os testes adicionais verificam salas simultâneas, persistência e liberação das vagas, rechamada sem ultrapassar a fila e estimativa com três consultórios.

Também foi executado o aplicativo no Chrome: carregamento, quatro atendimentos pela cota e download do arquivo SQL. O download foi restaurado com integridade `ok` e 21 eventos. O cenário produziu a ordem `2, 3, 4, 1`, com o paciente 1 mantendo P5. A espera média foi 46,5 min e o cumprimento de SLA foi 75%; o P5 já estava no limite ao início da demonstração, mostrando um atraso real em vez de esconder a violação.

O teste de carga é funcional com 200 pacientes, não uma certificação de capacidade hospitalar. Os registros anteriores de validação foram preservados na pasta irmã de estudos.

## 9. Limitações e conclusão técnica

A implementação cobre o fluxo acadêmico solicitado. Não possui validação clínica, autenticação, permissões por usuário, cadastro dinâmico de consultórios, gestão de leitos, integração hospitalar ou serviço permanente de monitoramento. A previsão completa custa O(n²), escolha aceitável para o tamanho didático observado; essas limitações são documentadas, não ocultadas.

O grupo ainda deve preencher os integrantes, revisar a política com o professor, produzir contribuições próprias rastreáveis e tornar o repositório público após revisão dos dados. O repositório estava privado na consulta inicial. A preparação individual é parte da entrega: cada estudante deve explicar e exercitar os módulos que apresentar.


Atualização visual de 17/11/2026: Inter, cores clínicas P1–P5 preservadas, espaçamentos padronizados, pulseira vinculada ao ID e protocolo agrupado. Apenas transições CSS de 180 ms em hover/foco, desativadas com prefers-reduced-motion.
