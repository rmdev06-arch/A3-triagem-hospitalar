"""Casos de uso: valida as transições e coordena fila, relógio e SQL."""

import math

from triagem.banco import BancoDados
from triagem.fila import FilaPrioridade
from triagem.modelos import (
    Configuracao, Paciente, PERGUNTAS, PRIORIDADES, Relogio, validar_prioridade,
)

SALAS = ("Consultório 1", "Consultório 2", "Consultório 3")


class ServicoTriagem:
    def __init__(self, banco: BancoDados, relogio: Relogio | None = None,
                 configuracao: Configuracao | None = None):
        self.banco = banco
        self.relogio = relogio or Relogio()
        self.configuracao = configuracao or Configuracao()
        self.fila = FilaPrioridade(self.configuracao)

    def validar_texto(self, texto: str, campo: str) -> str:
        if not isinstance(texto, str) or not texto.strip() or len(texto) > 2000:
            raise ValueError(f"{campo}: informe de 1 a 2000 caracteres.")
        return texto.strip()

    def exigir_estado(self, paciente: Paciente, estados: tuple) -> None:
        if paciente.estado not in estados:
            raise ValueError(f"Operação incompatível com o estado {paciente.estado}.")

    def cadastrar(self, nome: str, idade: int | None, prioridade: int,
                  profissional: str, protocolo: dict | None = None) -> Paciente:
        validar_prioridade(prioridade)
        profissional = self.validar_texto(profissional, "Profissional")
        if prioridade == 1 and not nome.strip():
            nome = "Não identificado"
        nome = self.validar_texto(nome, "Nome")
        if idade is not None and (type(idade) is not int or not 0 <= idade <= 130):
            raise ValueError("Idade deve ser um inteiro entre 0 e 130.")
        protocolo = protocolo or {}
        if prioridade != 1:
            if idade is None:
                raise ValueError("Idade obrigatória no cadastro regular.")
            protocolo = {chave: self.validar_texto(protocolo.get(chave, ""), titulo)
                         for chave, titulo in PERGUNTAS.items()}
        agora = self.relogio.agora()
        paciente = Paciente(0, nome, idade, prioridade, agora, profissional,
                            protocolo=protocolo, elegivel_em=agora,
                            prazo_sla=agora + PRIORIDADES[prioridade][2] * 60)
        if prioridade == 1:
            paciente.estado = "EM_ATENDIMENTO"
            paciente.inicio = agora
        with self.banco.transacao() as conexao:
            antes = self.banco.retrato_fila(conexao)
            self.banco.salvar(conexao, paciente)
            tipo = "EMERGENCIA_IMEDIATA" if prioridade == 1 else "ENTRADA_FILA"
            self.banco.registrar(conexao, paciente, agora, tipo, {
                "prioridade": prioridade, "profissional": profissional,
                "pulseira": paciente.id, "prazo_sla": paciente.prazo_sla}, antes)
        return paciente

    def listar(self) -> list[Paciente]:
        with self.banco.conectar() as conexao:
            return self.banco.listar(conexao)

    def obter(self, paciente_id: int) -> Paciente:
        with self.banco.conectar() as conexao:
            return self.banco.obter(conexao, paciente_id)

    def salas_ocupadas(self) -> dict[str, int]:
        with self.banco.conectar() as conexao:
            return self.banco.salas_ocupadas(conexao)

    def chamar_proximo(self, disponivel: bool = True, sala: str = SALAS[0],
                       paciente_id: int | None = None) -> Paciente | None:
        if not disponivel:
            return None
        if sala not in SALAS:
            raise ValueError("Selecione um consultório válido.")
        agora = self.relogio.agora()
        with self.banco.transacao() as conexao:
            pacientes = self.banco.listar(conexao)
            # Reserva e seleção são verificadas juntas, inclusive entre sessões.
            if sala in self.banco.salas_ocupadas(conexao):
                raise ValueError(f"{sala}: vaga ocupada ou chamada pendente.")
            paciente, motivo = self.fila.selecionar(
                pacientes, agora, self.banco.contador(conexao))
            if paciente is None:
                return None
            if paciente_id is not None and paciente.id != paciente_id:
                raise ValueError("Há outro paciente à frente. Respeite a ordem da fila.")
            antes = self.banco.retrato_fila(conexao)
            paciente.estado = "CHAMADO"
            paciente.chamadas += 1
            paciente.chamado_em = agora
            self.banco.salvar(conexao, paciente)
            contador = (0 if motivo == "COTA_JUSTICA"
                        else self.banco.contador(conexao) + 1)
            self.banco.definir_contador(conexao, contador)
            self.banco.registrar(conexao, paciente, agora, "CHAMADA", {
                "tentativa": paciente.chamadas, "motivo": motivo, "sala": sala}, antes)
            return paciente

    def iniciar(self, paciente_id: int) -> Paciente:
        agora = self.relogio.agora()
        with self.banco.transacao() as conexao:
            paciente = self.banco.obter(conexao, paciente_id)
            self.exigir_estado(paciente, ("CHAMADO",))
            antes = self.banco.retrato_fila(conexao)
            paciente.estado = "EM_ATENDIMENTO"
            paciente.inicio = agora
            paciente.reavaliacao_pendente = False
            self.banco.salvar(conexao, paciente)
            self.banco.registrar(conexao, paciente, agora, "SAIDA_FILA_INICIO", {
                "espera_min": paciente.espera_min(agora),
                "sla": paciente.situacao_sla(agora)}, antes)
            return paciente

    def registrar_ausencia(self, paciente_id: int) -> Paciente:
        agora = self.relogio.agora()
        with self.banco.transacao() as conexao:
            paciente = self.banco.obter(conexao, paciente_id)
            self.exigir_estado(paciente, ("CHAMADO",))
            antes = self.banco.retrato_fila(conexao)
            paciente.ausencias += 1
            if paciente.ausencias == 1:
                paciente.estado = "AGUARDANDO"
                paciente.elegivel_em = agora + self.configuracao.intervalo_rechamada_min * 60
                tipo = "AUSENCIA_RECHAMADA"
            else:
                paciente.estado = "AUSENTE"
                paciente.fim = agora
                paciente.reavaliacao_pendente = False
                tipo = "SAIDA_AUSENCIA_DEFINITIVA"
            self.banco.salvar(conexao, paciente)
            self.banco.registrar(conexao, paciente, agora, tipo, {
                "ausencias": paciente.ausencias, "elegivel_em": paciente.elegivel_em}, antes)
            return paciente

    def finalizar(self, paciente_id: int, observacao: str) -> Paciente:
        observacao = self.validar_texto(observacao, "Observação de encerramento")
        agora = self.relogio.agora()
        with self.banco.transacao() as conexao:
            paciente = self.banco.obter(conexao, paciente_id)
            self.exigir_estado(paciente, ("EM_ATENDIMENTO",))
            antes = self.banco.retrato_fila(conexao)
            paciente.estado = "CONCLUIDO"
            paciente.fim = agora
            self.banco.salvar(conexao, paciente)
            self.banco.registrar(conexao, paciente, agora, "FIM_ATENDIMENTO", {
                "observacao": observacao, "espera_min": paciente.espera_min(agora),
                "duracao_min": (agora - paciente.inicio) / 60,
                "sla": paciente.situacao_sla(agora)}, antes)
            return paciente

    def reavaliar(self, paciente_id: int, prioridade: int,
                  profissional: str, justificativa: str) -> Paciente:
        validar_prioridade(prioridade)
        profissional = self.validar_texto(profissional, "Profissional")
        justificativa = self.validar_texto(justificativa, "Justificativa")
        agora = self.relogio.agora()
        with self.banco.transacao() as conexao:
            paciente = self.banco.obter(conexao, paciente_id)
            self.exigir_estado(paciente, ("AGUARDANDO", "CHAMADO"))
            antes = self.banco.retrato_fila(conexao)
            anterior = paciente.prioridade
            paciente.prioridade = prioridade
            paciente.profissional = profissional
            # Nunca relaxa o prazo já assumido nem reinicia a chegada.
            paciente.prazo_sla = min(paciente.prazo_sla,
                                     paciente.chegada + PRIORIDADES[prioridade][2] * 60)
            paciente.reavaliacao_pendente = False
            paciente.ultima_reavaliacao = agora
            paciente.revisao += 1
            paciente.ultimo_alerta = ""
            if prioridade == 1:
                paciente.estado = "EM_ATENDIMENTO"
                paciente.inicio = agora
            self.banco.salvar(conexao, paciente)
            self.banco.registrar(conexao, paciente, agora, "REAVALIACAO", {
                "anterior": anterior, "nova": prioridade,
                "profissional": profissional, "justificativa": justificativa,
                "encaminhamento_imediato": prioridade == 1}, antes)
            return paciente

    def monitorar(self) -> list[dict]:
        agora = self.relogio.agora()
        alertas = []
        with self.banco.transacao() as conexao:
            for paciente in self.banco.listar(conexao):
                if paciente.estado not in ("AGUARDANDO", "CHAMADO"):
                    continue
                situacao = paciente.situacao_sla(agora, self.configuracao.limiar_alerta)
                if situacao == "NO_PRAZO":
                    continue
                intervalo = self.configuracao.intervalo_reavaliacao_min * 60
                reavaliacao_recente = (paciente.ultima_reavaliacao is not None
                                       and agora - paciente.ultima_reavaliacao < intervalo)
                # Alerta persiste no painel. Logs só ao mudar nível ou renovar solicitação.
                novo = (situacao != paciente.ultimo_alerta or
                        (not paciente.reavaliacao_pendente and not reavaliacao_recente))
                if novo and not reavaliacao_recente:
                    antes = self.banco.retrato_fila(conexao)
                    paciente.reavaliacao_pendente = True
                    paciente.ultimo_alerta = situacao
                    self.banco.salvar(conexao, paciente)
                    self.banco.registrar(conexao, paciente, agora, "ALERTA_SLA", {
                        "situacao": situacao, "espera_min": paciente.espera_min(agora),
                        "revisao": paciente.revisao}, antes)
                alertas.append({"id": paciente.id, "nome": paciente.nome,
                                "situacao": situacao,
                                "reavaliacao_pendente": paciente.reavaliacao_pendente})
        return alertas

    def painel(self) -> list[dict]:
        agora = self.relogio.agora()
        with self.banco.conectar() as conexao:
            pacientes = self.banco.listar(conexao)
            contador = self.banco.contador(conexao)
        ordem = self.fila.ordem_prevista(pacientes, agora, contador)
        posicoes = {p.id: (i + 1, motivo) for i, (p, motivo) in enumerate(ordem)}
        duracoes = [(p.fim - p.inicio) / 60 for p in pacientes
                    if p.estado == "CONCLUIDO" and p.prioridade != 1]
        media = (sum(duracoes) / len(duracoes) if duracoes
                 else self.configuracao.duracao_estimada_min)
        ocupadas = sum(p.prioridade != 1 and p.estado in ("CHAMADO", "EM_ATENDIMENTO")
                       for p in pacientes)
        linhas = []
        for p in pacientes:
            if p.estado not in ("AGUARDANDO", "CHAMADO"):
                continue
            posicao, motivo = posicoes.get(p.id, (None, "AGUARDA_RECHAMADA"))
            if p.estado == "CHAMADO":
                motivo = "CHAMADA_PENDENTE"
            estimativa = (((posicao - 1 + ocupadas) // len(SALAS)) * media
                          if posicao is not None else None)
            linhas.append({
                "ID": p.id, "Nome": p.nome, "Prioridade": f"P{p.prioridade}",
                "Cor": PRIORIDADES[p.prioridade][1], "Estado": p.estado,
                "Posição prevista": posicao, "Espera (min)": round(p.espera_min(agora), 2),
                "SLA": p.situacao_sla(agora, self.configuracao.limiar_alerta),
                "Prazo restante (min)": round((p.prazo_sla - agora) / 60, 2),
                "Estimativa (min)": round(estimativa, 2) if estimativa is not None else None,
                "Critério": motivo, "Reavaliar": p.reavaliacao_pendente,
            })
        return sorted(linhas, key=lambda linha: (
            linha["Posição prevista"] if linha["Posição prevista"] is not None else math.inf,
            linha["ID"]))

    def metricas(self) -> dict:
        pacientes = self.listar()
        iniciados = [p for p in pacientes if p.inicio is not None]
        concluidos = [p for p in pacientes if p.estado == "CONCLUIDO"]
        return {
            "Cadastrados": len(pacientes),
            "Na fila": sum(p.estado in ("AGUARDANDO", "CHAMADO") for p in pacientes),
            "Concluídos": len(concluidos),
            "Ausências definitivas": sum(p.estado == "AUSENTE" for p in pacientes),
            "Espera média (min)": round(sum(p.espera_min(self.relogio.agora())
                                            for p in iniciados) / len(iniciados), 2)
            if iniciados else 0,
            "SLA cumprido (%)": round(100 * sum(p.inicio <= p.prazo_sla
                                                for p in iniciados) / len(iniciados), 1)
            if iniciados else None,
        }
