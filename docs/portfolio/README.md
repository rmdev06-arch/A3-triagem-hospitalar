# Triagem Hospitalar

Simulador acadêmico que acompanha a fila, registra reavaliações e documenta cada atendimento.

Repositório destinado a acesso privado. A documentação desta revisão acompanha as fontes identificadas em 6 e 9 de novembro de 2026.

## Escopo verificado

- Cadastro regular e identificação rápida em simulação P1.
- Fila com estimativa, alertas e reavaliação humana.
- Presença, ausência, rechamada e auditoria restaurável.

Protótipo acadêmico com dados fictícios. Os cenários demonstram a implementação do grupo e são inadequados para atendimento real.

## Arquitetura

- **Interface**. Streamlit conduz cadastro, fila, atendimentos e histórico.
- **Domínio**. Modelos, fila e serviço implementam as transições e decisões de ordem.
- **Persistência**. SQLite registra passagens, eventos e estados da fila.

Um heap ordena a fila regular por prioridade, chegada e ID. P1 segue um fluxo separado. Uma cota de justiça pode atender casos P4/P5 no prazo excedido, de acordo com as condições do cenário.

A cota altera a ordem de chamada em condições definidas e preserva a classificação original. O painel também distingue a previsão de espera do prazo associado à prioridade.

## Instalação e execução local

Use uma cópia isolada e dados fictícios. Para os projetos Python, crie um ambiente virtual antes de instalar as dependências.

```text
python -m pip install -r requirements.txt
python -m streamlit run app.py
python -m unittest discover -v
```

O README de origem registra Python 3.14 e Streamlit 1.66.1. Defina A3_DATA_DIR para uma pasta nova de demonstração.

## Verificação desta revisão

24 testes do núcleo e serviço passaram na cópia local. A execução completa com AppTest foi interrompida sem resultado conclusivo nesta sessão.

Os resultados descrevem a cópia testada e o ambiente desta revisão. CI, branch protegida e resultado de implantação precisam ser verificados no destino.

## Créditos

Trabalho acadêmico em grupo. A apresentação descreve o sistema coletivo e reserva a atribuição individual à confirmação da equipe.

Registre a contribuição individual de cada integrante em CONTRIBUICOES.md antes de divulgar autoria individual ou resultados atribuídos. Preserve as licenças e avisos dos componentes de terceiros.

## Segurança e publicação

Execute o verificador local antes de enviar alterações. Ele detecta um conjunto limitado de padrões e complementa a revisão humana.

```text
python scripts/security_scan.py .
git config core.hooksPath .githooks
```

Veja SEGURANCA.md. A aprovação de materiais públicos é separada da manutenção deste repositório privado.
