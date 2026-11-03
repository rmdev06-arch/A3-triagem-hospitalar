"""Dados fictícios reproduzíveis, exclusivos do modo de demonstração."""

from triagem.modelos import PERGUNTAS, RelogioSimulado
from triagem.servico import ServicoTriagem


CENARIOS = ["Vazia", "Prioridades e emergência", "Justiça sob fluxo P3",
            "SLA e reavaliação", "Ausência e rechamada", "Estresse (200 pacientes)"]


def protocolo_exemplo() -> dict:
    return {chave: "Não informado (dado fictício)" for chave in PERGUNTAS}


def carregar_cenario(servico: ServicoTriagem, nome: str) -> None:
    if nome not in CENARIOS:
        raise ValueError("Cenário desconhecido.")
    if not isinstance(servico.relogio, RelogioSimulado):
        raise ValueError("Cenários exigem relógio simulado.")
    if servico.listar():
        raise ValueError("Prepare uma nova base para carregar um cenário.")

    def cadastrar(nome, prioridade):
        return servico.cadastrar(nome, 30, prioridade, "Enf. demonstração",
                                 protocolo_exemplo())

    if nome == "Prioridades e emergência":
        for i, prioridade in enumerate([5, 4, 3, 2, 3, 1], 1):
            cadastrar(f"Fictício {i} - P{prioridade}", prioridade)
    elif nome == "Justiça sob fluxo P3":
        cadastrar("Fictício antigo - P5", 5)
        servico.relogio.avancar(180)
        for i in range(1, 7):
            cadastrar(f"Fictício recente {i} - P3", 3)
    elif nome == "SLA e reavaliação":
        cadastrar("Fictício - P2 em risco", 2)
        servico.relogio.avancar(8)
    elif nome == "Ausência e rechamada":
        cadastrar("Fictício - duas tentativas", 3)
        servico.chamar_proximo()
    elif nome == "Estresse (200 pacientes)":
        for i in range(200):
            cadastrar(f"Fictício carga {i + 1:03d}", 2 + i % 4)
    servico.monitorar()


def atender_simulado(servico: ServicoTriagem):
    if not isinstance(servico.relogio, RelogioSimulado):
        raise ValueError("Atendimento automático exclusivo da demonstração.")
    paciente = servico.chamar_proximo()
    if paciente is None:
        return None
    servico.iniciar(paciente.id)
    servico.relogio.avancar(1)
    return servico.finalizar(paciente.id, "Atendimento fictício de um minuto")
