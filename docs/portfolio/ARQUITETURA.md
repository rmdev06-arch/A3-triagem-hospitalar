# Arquitetura — Triagem Hospitalar

Como representar uma fila em que ordem de chegada e prioridade podem divergir? O grupo modelou o percurso do cadastro ao histórico para tornar visíveis as regras de espera e atendimento.

## 1. Interface

Streamlit conduz cadastro, fila, atendimentos e histórico.

## 2. Domínio

Modelos, fila e serviço implementam as transições e decisões de ordem.

## 3. Persistência

SQLite registra passagens, eventos e estados da fila.

## Decisões

Um heap ordena a fila regular por prioridade, chegada e ID. P1 segue um fluxo separado. Uma cota de justiça pode atender casos P4/P5 no prazo excedido, de acordo com as condições do cenário.

A cota altera a ordem de chamada em condições definidas e preserva a classificação original. O painel também distingue a previsão de espera do prazo associado à prioridade.

## Fluxo

1. Classificar
2. Organizar a fila
3. Registrar o atendimento

## Limites

Protótipo acadêmico com dados fictícios. Os cenários demonstram a implementação do grupo e são inadequados para atendimento real.
