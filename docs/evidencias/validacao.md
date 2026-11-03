# Evidências da validação — 03/11/2026

## Ambiente observado

- Windows, Python 3.14.7, Streamlit 1.66.1, SQLite da biblioteca padrão.
- Aplicativo executado localmente em `http://127.0.0.1:8501`.
- Versões exatas das dependências diretas em `requirements.txt`.

## Suíte automatizada

Comando: `python -m unittest discover -v`.

| Conjunto | Quantidade | Resultado |
|---|---|---|
| `tests/test_fila.py` | 7 | Aprovados |
| `tests/test_servico.py` | 16 | Aprovados |
| `tests/test_app.py` | 5 | Aprovados |
| Total | **28** | **OK** |

Execução completa registrada nesta sessão: 28 testes em aproximadamente 6 s. O tempo varia por máquina; não é requisito nem promessa de desempenho.

Casos de maior impacto: proteção de P2/P3 em risco, cota ativa P5, fronteiras exatas de SLA, dados após reinício, rollback de cadastro/chamada/contador, duas chamadas simultâneas, duas ausências, reavaliação para P1, restauração integral do dump, caracteres especiais nos nomes e 200 pacientes sem IDs duplicados.

O aviso `missing ScriptRunContext` do AppTest no thread principal é esperado fora do servidor. Não houve exceções nas páginas testadas. No Windows deste ambiente, os testes da interface precisaram de execução com acesso normal ao sistema; a pasta temporária foi direcionada ao workspace.

## Navegador real

O Streamlit foi aberto no Chrome, com resolução de 1440 × 1100. Foram conferidos carregamento, navegação, cota e download de `logs.sql`.

- Cenário: Justiça sob fluxo P3.
- Sequência observada: IDs 2, 3, 4 e 1.
- Prioridade do ID 1: P5, preservada.
- Erros de página JavaScript capturados: nenhum.
- Arquivo baixado pelo botão real: `logs.sql`.
- Restauração do download em SQLite vazio: integridade `ok`, **21 eventos**.

Capturas locais foram inspecionadas para verificar título, navegação, barra lateral, tabela, métricas e comandos. Não são substitutas dos testes de regras de negócio.

## Exemplo independente

`python -m exemplos.demonstracao` gerou `output/sql/logs.sql` usando o código efetivo. Resultado: 7 cadastrados, 4 concluídos, 3 na fila, espera média 46,5 min, SLA cumprido 75%, ordem 2,3,4,1. Essa porcentagem inclui o atraso P5 intencional do cenário.

## Limites da evidência

- Não houve validação clínica, teste com usuários de hospital ou certificação de produção.
- Carga de 200 pacientes valida o percurso e persistência nesse tamanho; não define um limite de capacidade real.
- Versão executada em Python 3.14.7; outras versões compatíveis não foram executadas nesta máquina.
- A publicação no GitHub confirma os arquivos e o encadeamento dos commits; a avaliação individual e as contribuições reais do grupo ainda dependem dos estudantes.
