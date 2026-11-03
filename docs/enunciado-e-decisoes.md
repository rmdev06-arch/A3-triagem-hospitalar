# Enunciado oficial e decisões do projeto

Fonte: PDF `A3__Projeto_Semestral__Filas_de_Prioridade_20261006192851.pdf`, fornecido pelo usuário em 03/11/2026, 2 páginas. O original permanece com o grupo; não foi republicado no GitHub.

## Exigências verificadas

- Entrega/apresentação: **24/11/2026**; grupo de até 6 integrantes; 30 pontos.
- Python: orientação a objetos e interface web interativa **Streamlit**, com monitoramento visual em tempo real.
- Cenário real, regras explícitas, cálculo de criticidade, fila de prioridade e mitigação **ativa** de starvation.
- Medir espera real contra SLA; persistir transacionalmente entradas e saídas em SQL; entregar arquivo SQL executável.
- Relatório técnico, UML de classes com atributos/métodos/visibilidade/relações, dicionário de classes, métodos e estruturas.
- GitHub **público**, README de execução e commits distribuídos entre os integrantes.
- Sessão de 20 minutos: problema 3 min, demonstração 7 min (inserção, estresse e SQL), arguição individual 10 min.

## Conciliação com o Miro

O quadro foi lido integralmente (225 itens, sem itens omitidos). O grupo `Fluxograma geral integrado` é a referência principal. Os diagramas anteriores contêm menção a aging; o integrado determina manter classificação clínica até reavaliação humana. Não se promove automaticamente a classificação clínica.

Para cumprir a mitigação ativa do enunciado, adota-se **cota administrativa de atendimento**: após 3 chamadas regulares, selecionar o paciente P4/P5 há mais tempo esperando, desde que tenha atingido seu SLA, não exista P2 elegível nem P3 em risco. P1 vai diretamente ao atendimento. A cota não altera prioridade clínica. Alertas e reavaliação complementam a cota, mas sozinhos não são tratados como solução algorítmica de starvation.

Sob chegada infinita de casos críticos, não há garantia de espera finita aos demais. Nenhum algoritmo assegura todos os SLAs quando a demanda supera a capacidade. A simulação evidencia atrasos e esta limitação.

## Escolhas de implementação (não são exigências do professor)

| Tema | Decisão |
|---|---|
| Persistência | SQLite, biblioteca padrão, transações e dump SQL restaurável |
| Estrutura | Heap reconstruído a partir dos pacientes elegíveis; chave `(prioridade, chegada, id)` |
| SLAs | Miro: 0, 10, 60, 120 e 180 minutos |
| Início do relógio | Chegada; reavaliação e ausência não apagam espera acumulada |
| Em risco | A partir de 80% do SLA; excedido somente acima do limite |
| Ausência | Uma repetição; elegível após 2 minutos da primeira ausência; segunda ausência encerra |
| Capacidade | Um atendimento regular por vez; P1 é encaminhamento emergencial fora desta vaga simulada |
| Estimativa | Pessoas à frente x média das durações concluídas; sem amostra, 10 min didáticos; nunca equivale ao SLA |
| Monitoramento | Painel atualiza a cada 5 s enquanto a sessão está aberta; sem serviço de segundo plano |
| Segurança | Dados fictícios; sem diagnóstico automatizado ou autenticação clínica |

## Pendências externas

- Nomes e quantidade real de integrantes, divisão de autoria e validação do cenário com o professor.
- O repositório está **privado** na consulta de 03/11. Torná-lo público exige revisar o conteúdo e configurar sua visibilidade; esta entrega não altera a exposição do repositório.
- Confirmar com o professor a política de cota e os tempos do Miro. O PDF não define tempos clínicos, limiar de alerta, número de guichês ou intervalo de rechamada.
- Os integrantes devem produzir seus próprios commits reais e compreender o código. Não serão inventadas contribuições, assinaturas ou datas.

**Decisão posterior do usuário em 03/11/2026:** manter o repositório privado por enquanto. A implementação foi publicada na visibilidade existente; a mudança para público permanece pendente, sem alteração automática de acesso.

## Etapas previstas

1. Análise oficial, decisões e preservação da fonte visual.
2. Classes de domínio, heap, política de justiça e testes.
3. SQL, operações de atendimento, auditoria e testes de integração.
4. Streamlit, simulações, testes da interface e execução real.
5. Relatório, UML, guia de estudos, roteiro, SQL de exemplo e validação final.
