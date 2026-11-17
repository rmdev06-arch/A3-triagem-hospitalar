# UML das classes implementadas

O diagrama usa `+` para membros públicos. Python não impõe os modificadores de Java; todos os campos listados são públicos por convenção. Os construtores de Paciente e Configuracao são gerados por `@dataclass`. `Optional` significa que o campo pode ser `None`. Não foi criada herança artificial: a relação de especialização real é entre os relógios.

```mermaid
classDiagram
    class Paciente {
        +int id
        +str nome
        +Optional~int~ idade
        +int prioridade
        +float chegada
        +str profissional
        +dict protocolo
        +str estado
        +bool pulseira
        +int chamadas
        +int ausencias
        +float elegivel_em
        +Optional~float~ chamado_em
        +Optional~float~ inicio
        +Optional~float~ fim
        +float prazo_sla
        +bool reavaliacao_pendente
        +Optional~float~ ultima_reavaliacao
        +str ultimo_alerta
        +int revisao
        +__init__(campos)
        +espera_min(agora) float
        +situacao_sla(agora, limiar) str
    }
    class Configuracao {
        +float limiar_alerta
        +int cota_regular
        +float intervalo_rechamada_min
        +float intervalo_reavaliacao_min
        +float duracao_estimada_min
        +__init__(parametros)
        +__post_init__() None
    }
    class Relogio {
        +agora() float
    }
    class RelogioSimulado {
        +float instante
        +__init__(instante)
        +agora() float
        +avancar(minutos) None
    }
    class FilaPrioridade {
        +Configuracao configuracao
        +__init__(configuracao)
        +elegiveis(pacientes, agora) list
        +selecionar(pacientes, agora, regulares_seguidos) tuple
        +ordem_prevista(pacientes, agora, regulares_seguidos) list
    }
    class BancoDados {
        +str caminho
        +__init__(caminho)
        +conectar() ContextManager
        +transacao() ContextManager
        +converter(linha) Paciente
        +obter(conexao, paciente_id) Paciente
        +listar(conexao) list
        +salvar(conexao, paciente) None
        +retrato_fila(conexao) str
        +registrar(conexao, paciente, instante, tipo, detalhe, antes) None
        +contador(conexao) int
        +definir_contador(conexao, valor) None
        +historico(paciente_id) list
        +exportar_sql() str
    }
    class ServicoTriagem {
        +BancoDados banco
        +Relogio relogio
        +Configuracao configuracao
        +FilaPrioridade fila
        +__init__(banco, relogio, configuracao)
        +validar_texto(texto, campo) str
        +exigir_estado(paciente, estados) None
        +cadastrar(nome, idade, prioridade, profissional, protocolo) Paciente
        +listar() list
        +obter(paciente_id) Paciente
        +salas_ocupadas() dict
        +chamar_proximo(disponivel, sala, paciente_id) Optional~Paciente~
        +iniciar(paciente_id) Paciente
        +registrar_ausencia(paciente_id) Paciente
        +finalizar(paciente_id, observacao) Paciente
        +reavaliar(paciente_id, prioridade, profissional, justificativa) Paciente
        +monitorar() list
        +painel() list
        +metricas() dict
    }
    Relogio <|-- RelogioSimulado
    ServicoTriagem "1" *-- "1" FilaPrioridade : cria
    ServicoTriagem "1" o-- "1" BancoDados : recebe
    ServicoTriagem "1" o-- "1" Relogio : recebe
    ServicoTriagem "1" o-- "1" Configuracao : usa
    FilaPrioridade "1" o-- "1" Configuracao : usa
    FilaPrioridade ..> Paciente : seleciona
    BancoDados ..> Paciente : persiste e recupera
    ServicoTriagem ..> Paciente : coordena estados
```

`app.py` e `cenarios.py` contêm funções, não classes adicionais. As classes de teste pertencem à infraestrutura de verificação e não ao domínio. `ContextManager` indica o uso de `with`: a função entrega uma conexão e executa a finalização ao sair do bloco.
