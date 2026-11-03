# Algoritmos, decisões e complexidade

## 1. Chave de prioridade e heap

Exemplo de chaves: Ana `(3, 100, 1)`, Bia `(2, 110, 2)`, Caio `(3, 90, 3)`. A comparação de tuplas considera cada posição da esquerda para a direita. Bia vem antes de Caio, que vem antes de Ana. Se dois pacientes chegarem no mesmo instante e tiverem a mesma prioridade, vence o menor ID.

`heapq.heapify` transforma a lista em um min-heap. A raiz tem a menor chave; o restante da lista não está totalmente ordenado. `heappop` retira a raiz. O programa depois encontra o objeto pelo ID. O heap é reconstruído a partir do SQL a cada seleção para evitar manter uma segunda fila mutável divergente do banco após reavaliações, ausências ou reinícios.

Selecionar com uma varredura `min` também seria O(n). O heap foi escolhido para explicitar a estrutura de fila de prioridade estudada na disciplina; não é apresentado como otimização assintótica desta implementação completa.

## 2. Cota de justiça

```text
filtrar pacientes aguardando e elegíveis no instante atual
se nenhum: retornar SEM_ELEGIVEL
obter menor chave do heap
se já houve 3 chamadas regulares:
    se não houver P1/P2 elegível nem P3 em risco:
        procurar P4/P5 que atingiu seu prazo
        se houver: escolher o mais antigo e zerar contador
caso contrário: usar a seleção regular e incrementar contador
```

P1 não entra na fila do serviço; a proteção P1 no algoritmo também mantém o componente defensivo se testado isoladamente. O contador é de **chamadas**, não de conclusões. Uma ausência consumiu uma chamada e, portanto, também participa do contador. Isso reproduz exatamente o código.

### Demonstração reproduzível

Prepare `Justiça sob fluxo P3`. ID 1 é P5 e já esperou 180 minutos. IDs 2–7 são P3 recém-chegados. Use quatro vezes `Executar um atendimento simulado`.

| Chamada | ID | Risco preservado | Critério |
|---|---|---|---|
| 1 | 2 | P3 | PRIORIDADE_FIFO |
| 2 | 3 | P3 | PRIORIDADE_FIFO |
| 3 | 4 | P3 | PRIORIDADE_FIFO |
| 4 | 1 | P5 | COTA_JUSTICA |

Sem cota e sem novas chegadas, o P5 ficaria após os seis P3. Com chegadas P3 sucessivas e sem uma exceção, poderia ser adiado indefinidamente. A cota demonstrada seleciona o P5 na quarta oportunidade permitida. Ela não reescreve a cor ou a prioridade clínica.

A proteção de P2 e P3 em risco pode adiar a cota. Não se deve afirmar garantia absoluta de ausência de starvation em sobrecarga crítica. Também não se deve confundir a cota acionada no limite com garantia de SLA: o exemplo P5 será atendido após 183 minutos e ficará corretamente marcado como excedido.

## 3. SLA e espera

- `espera_min = (inicio - chegada) / 60`; antes do início, usar o instante atual.
- Para ausência definitiva sem início, usar o instante do encerramento.
- `prazo_sla = chegada + minutos_referencia × 60`.
- `EM_RISCO`: espera atingiu 80% da janela e não ultrapassou o prazo.
- `EXCEDIDO`: instante de referência é **maior** que o prazo.
- `NO_PRAZO` no histórico de atendimento: início menor ou igual ao prazo.
- Reavaliação: `novo_prazo = min(prazo_anterior, chegada + novo_SLA × 60)`.

Para P2: aos 7:59 min está no prazo; aos 8:00 há risco; aos 10:00 ainda pode cumprir iniciando exatamente naquele instante; acima de 10:00 está excedido. A prioridade não muda por causa desses cálculos.

A porcentagem de SLA usa todos os que **iniciaram** atendimento, incluindo emergências, com ou sem conclusão. Ausentes sem atendimento não entram nesse denominador. A espera média usa a mesma população. Não havendo iniciados, a porcentagem é exibida como sem amostra.

## 4. Ausência e estados

```text
AGUARDANDO -> CHAMADO -> EM_ATENDIMENTO -> CONCLUIDO
                |
                +-> 1ª ausência: AGUARDANDO (elegível em +2 min)
                +-> 2ª ausência: AUSENTE
```

P1 nasce em `EM_ATENDIMENTO`. Reavaliação para P1 também encaminha diretamente. O contador de chamadas não é reiniciado; não existe terceira tentativa. A chegada é preservada nas duas tentativas.

## 5. Transação e consistência

Exemplo: chamar um paciente exige mudar `estado`, incrementar chamadas, mudar o contador da cota e inserir o evento. Se essas gravações fossem independentes, uma falha poderia produzir um paciente chamado sem log. O bloco `transacao` confirma todas juntas ou desfaz todas. Parâmetros SQL usam `?`; nomes e observações nunca são concatenados ao comando.

## 6. Custos reais

Considere n pacientes elegíveis e E eventos. Os custos abaixo se referem às estruturas em memória, além das operações SQL e do volume de JSON.

| Operação | Tempo | Memória adicional |
|---|---|---|
| Filtrar elegíveis | O(n) | O(n) |
| Construir heap | O(n) | O(n) |
| Retirar menor chave | O(log n) | O(1) além do heap |
| Selecionar com proteções/cota e buscar objeto | O(n) total | O(n) |
| Prever toda a ordem | O(n²), pois reconstrói o heap n vezes | O(n) |
| Gerar fotografia da fila | O(n), com ordenação apoiada por índice | O(n) |
| Exportar auditoria | Proporcional ao arquivo gerado | Proporcional ao dump em texto |

Os logs completos de antes/depois crescem com o tamanho da fila: E eventos podem armazenar O(E × n) dados em um cenário de filas de tamanho semelhante. O histórico foi preferido pela facilidade de explicação e auditoria. Em produção seriam necessários outros compromissos de armazenamento e escala.

## 7. Referências de implementação

- [heapq na documentação Python](https://docs.python.org/3/library/heapq.html).
- [sqlite3 e transações](https://docs.python.org/3/library/sqlite3.html).
- [Fragmentos Streamlit](https://docs.streamlit.io/develop/concepts/architecture/fragments).
- [Testes Streamlit](https://docs.streamlit.io/develop/api-reference/app-testing).
- [Fluxo do grupo no Miro](https://miro.com/app/board/uXjVHkZ_DIw=/).
