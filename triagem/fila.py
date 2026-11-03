"""Fila de prioridade com heap e uma cota administrativa de justiça."""

import heapq

from triagem.modelos import Configuracao, Paciente


class FilaPrioridade:
    def __init__(self, configuracao: Configuracao):
        self.configuracao = configuracao

    def elegiveis(self, pacientes: list[Paciente], agora: float) -> list[Paciente]:
        return [p for p in pacientes
                if p.estado == "AGUARDANDO" and p.elegivel_em <= agora]

    def selecionar(self, pacientes: list[Paciente], agora: float,
                   regulares_seguidos: int) -> tuple[Paciente | None, str]:
        elegiveis = self.elegiveis(pacientes, agora)
        if not elegiveis:
            return None, "SEM_ELEGIVEL"
        # ID evita comparar objetos Paciente quando prioridade e chegada empatam.
        heap = [(p.prioridade, p.chegada, p.id) for p in elegiveis]
        heapq.heapify(heap)
        _, _, proximo_id = heapq.heappop(heap)
        proximo = next(p for p in elegiveis if p.id == proximo_id)

        protegidos = any(p.prioridade <= 2 or (
            p.prioridade == 3 and p.situacao_sla(
                agora, self.configuracao.limiar_alerta) != "NO_PRAZO")
            for p in elegiveis)
        antigos = [p for p in elegiveis if p.prioridade >= 4 and agora >= p.prazo_sla]
        if (regulares_seguidos >= self.configuracao.cota_regular
                and not protegidos and antigos):
            return min(antigos, key=lambda p: (p.chegada, p.id)), "COTA_JUSTICA"
        return proximo, "PRIORIDADE_FIFO"

    def ordem_prevista(self, pacientes: list[Paciente], agora: float,
                       regulares_seguidos: int) -> list[tuple[Paciente, str]]:
        """Fotografia da ordem atual, supondo chamadas sem novas chegadas."""
        restantes = self.elegiveis(pacientes, agora)
        resultado = []
        while restantes:
            paciente, motivo = self.selecionar(restantes, agora, regulares_seguidos)
            resultado.append((paciente, motivo))
            restantes = [p for p in restantes if p.id != paciente.id]
            regulares_seguidos = (0 if motivo == "COTA_JUSTICA"
                                  else regulares_seguidos + 1)
        return resultado
