# Arquitetura implementada

```mermaid
flowchart LR
    UI[Streamlit: app.py] --> S[ServicoTriagem]
    C[Cenários e exemplo] --> S
    S --> F[FilaPrioridade: heap e cota]
    S --> B[BancoDados: sqlite3]
    S --> R[Relogio ou RelogioSimulado]
    S --> P[Paciente e Configuracao]
    B --> DB[(Arquivo SQLite)]
    B --> SQL[Dump SQL executável]
```

Domínio, fila, serviço e banco não importam Streamlit. A interface e os testes usam os mesmos casos de uso. Dependências recebidas pelo construtor permitem substituir o relógio. Veja o [UML completo](classes.md).

## Estados

```mermaid
stateDiagram-v2
    [*] --> AGUARDANDO: cadastro P2 a P5
    [*] --> EM_ATENDIMENTO: emergência P1
    AGUARDANDO --> CHAMADO: elegível e vaga livre
    CHAMADO --> EM_ATENDIMENTO: comparecimento
    CHAMADO --> AGUARDANDO: primeira ausência e intervalo
    CHAMADO --> AUSENTE: segunda ausência
    AGUARDANDO --> EM_ATENDIMENTO: reavaliação P1
    CHAMADO --> EM_ATENDIMENTO: reavaliação P1
    EM_ATENDIMENTO --> CONCLUIDO: finalizar
    CONCLUIDO --> [*]
    AUSENTE --> [*]
```

## Modelo SQL

```mermaid
erDiagram
    pacientes ||--o{ eventos : possui
    pacientes {
        INTEGER id PK
        TEXT nome
        INTEGER prioridade
        REAL chegada
        TEXT estado
        REAL prazo_sla
        REAL inicio
        REAL fim
        TEXT protocolo
    }
    eventos {
        INTEGER id PK
        INTEGER paciente_id FK
        REAL instante
        TEXT tipo
        TEXT detalhe
        TEXT fila_antes
        TEXT fila_depois
    }
    controle {
        TEXT chave PK
        INTEGER valor
    }
```

O ER resume pacientes; campos completos estão em `sql/schema.sql` e no [dicionário](../dicionario.md). Cada ID representa uma passagem. Controle guarda o contador da cota.

Cada escrita abre conexão, inicia BEGIN IMMEDIATE e grava estado, contador e log antes do commit. Erros provocam rollback, e finally fecha a conexão. Parâmetros SQL evitam concatenar entradas do usuário. Há índices, FK e triggers contra alteração acidental de eventos.

Heap reconstruído evita divergência com o SQL. A previsão completa custa O(n²); fotografias completas aumentam o volume de auditoria. Essas escolhas favorecem uma demonstração pequena e compreensível. Não há ORM, API separada ou serviço de segundo plano.

Parâmetros e limites estão em [decisões](../enunciado-e-decisoes.md). O [planejamento original](../historico/arquitetura-planejamento.md) foi preservado.

