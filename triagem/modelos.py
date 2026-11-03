"""Dados e relógios. Tempos são segundos desde a época Unix (UTC)."""

import math
import time
from dataclasses import dataclass, field


PRIORIDADES = {
    1: ("Emergência", "Vermelho", 0),
    2: ("Muito urgente", "Laranja", 10),
    3: ("Urgente", "Amarelo", 60),
    4: ("Pouco urgente", "Verde", 120),
    5: ("Não urgente", "Azul", 180),
}

PERGUNTAS = {
    "sintomas": "Principal sintoma ou motivo da procura",
    "doencas": "Doenças crônicas ou condições preexistentes",
    "alergias_medicamentos": "Alergias a medicamentos",
    "outras_alergias": "Alergias alimentares ou a outras substâncias",
    "medicamentos_continuos": "Medicamentos contínuos e dosagens",
    "medicamentos_24h": "Medicamentos nas últimas 24 horas",
    "reacoes_graves": "Reações graves a medicamentos ou tratamentos",
    "procedimentos_recentes": "Cirurgia, internação ou procedimento recente",
    "sinais_alerta": "Sinais de alerta relatados na avaliação humana",
    "condicoes_especiais": "Condições especiais a considerar",
}


def validar_prioridade(prioridade: int) -> None:
    if type(prioridade) is not int or prioridade not in PRIORIDADES:
        raise ValueError("A prioridade deve ser um inteiro de 1 a 5.")


@dataclass(frozen=True)
class Configuracao:
    limiar_alerta: float = 0.8
    cota_regular: int = 3
    intervalo_rechamada_min: float = 2
    intervalo_reavaliacao_min: float = 5
    duracao_estimada_min: float = 10

    def __post_init__(self):
        if not 0 < self.limiar_alerta < 1:
            raise ValueError("O limiar deve estar entre 0 e 1.")
        if type(self.cota_regular) is not int or self.cota_regular < 1:
            raise ValueError("A cota deve ser um inteiro positivo.")
        for valor in (self.intervalo_rechamada_min,
                      self.intervalo_reavaliacao_min, self.duracao_estimada_min):
            if not math.isfinite(valor) or valor <= 0:
                raise ValueError("Os intervalos devem ser positivos e finitos.")


@dataclass
class Paciente:
    id: int
    nome: str
    idade: int | None
    prioridade: int
    chegada: float
    profissional: str
    protocolo: dict = field(default_factory=dict)
    estado: str = "AGUARDANDO"
    pulseira: bool = True
    chamadas: int = 0
    ausencias: int = 0
    elegivel_em: float = 0
    chamado_em: float | None = None
    inicio: float | None = None
    fim: float | None = None
    prazo_sla: float = 0
    reavaliacao_pendente: bool = False
    ultima_reavaliacao: float | None = None
    ultimo_alerta: str = ""
    revisao: int = 0

    def espera_min(self, agora: float) -> float:
        # O atendimento congela a espera; ausência definitiva também encerra o relógio.
        referencia = self.inicio if self.inicio is not None else self.fim
        if referencia is None:
            referencia = agora
        return max(0, (referencia - self.chegada) / 60)

    def situacao_sla(self, agora: float, limiar: float = 0.8) -> str:
        referencia = self.inicio if self.inicio is not None else self.fim
        if referencia is None:
            referencia = agora
        if referencia > self.prazo_sla:
            return "EXCEDIDO"
        janela = self.prazo_sla - self.chegada
        if self.inicio is None and referencia >= self.chegada + janela * limiar:
            return "EM_RISCO"
        return "NO_PRAZO"


class Relogio:
    def agora(self) -> float:
        return time.time()


class RelogioSimulado(Relogio):
    def __init__(self, instante: float = 1_793_711_600):
        self.instante = instante

    def agora(self) -> float:
        return self.instante

    def avancar(self, minutos: float) -> None:
        if not math.isfinite(minutos) or minutos < 0:
            raise ValueError("O avanço deve ser finito e não negativo.")
        self.instante += minutos * 60
