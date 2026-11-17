"""Relatório Excel com dados legíveis, filtros e datas locais."""

import json
import re
import secrets
from datetime import datetime
from io import BytesIO
from zoneinfo import ZoneInfo

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill, Protection
from openpyxl.utils import get_column_letter


def data_local(instante):
    if instante is None:
        return None
    return datetime.fromtimestamp(instante, ZoneInfo("America/Sao_Paulo")).replace(tzinfo=None)


def adicionar_aba(arquivo, nome, cabecalhos, linhas):
    aba = arquivo.create_sheet(nome)
    aba.append(cabecalhos)
    for linha in linhas:
        aba.append(linha)
    for linha in aba:
        for celula in linha:
            if isinstance(celula.value, str):
                # Texto digitado deve permanecer texto, nunca fórmula do Excel.
                celula.value = re.sub(r"[\x00-\x08\x0b-\x0c\x0e-\x1f]", "", celula.value)
                celula.data_type = "s"
            if isinstance(celula.value, datetime):
                celula.number_format = "dd/mm/yyyy hh:mm:ss"
            celula.alignment = Alignment(vertical="top", wrap_text=True)
    for celula in aba[1]:
        celula.fill = PatternFill("solid", fgColor="15283F")
        celula.font = Font(color="FFFFFF", bold=True)
    for coluna in aba.columns:
        largura = min(55, max(16, max(len(str(c.value or "")) for c in coluna) + 2))
        aba.column_dimensions[get_column_letter(coluna[0].column)].width = largura
    aba.freeze_panes = "A2"
    aba.auto_filter.ref = aba.dimensions


def exportar_excel(banco, agora):
    # As duas consultas usam a mesma fotografia da base.
    with banco.conectar() as conexao:
        conexao.execute("BEGIN")
        pacientes = banco.listar(conexao)
        eventos = [dict(linha) for linha in conexao.execute("SELECT * FROM eventos ORDER BY id")]
    nomes = {p.id: p.nome for p in pacientes}
    descricoes = {e["paciente_id"]: json.loads(e["detalhe"]).get("observacao", "")
                  for e in eventos if e["tipo"] == "FIM_ATENDIMENTO"}
    estados = {"AGUARDANDO": "Aguardando", "CHAMADO": "Chamado", "EM_ATENDIMENTO": "Em atendimento",
               "CONCLUIDO": "Concluído", "AUSENTE": "Ausente"}
    arquivo = Workbook()
    arquivo.remove(arquivo.active)
    adicionar_aba(arquivo, "Pacientes", ["ID", "Nome", "Idade", "Prioridade", "Situação", "Profissional",
                  "Chegada", "Início", "Fim", "Espera (min)", "Prazo SLA", "Descrição da finalização"],
                  [[p.id, p.nome, p.idade, f"P{p.prioridade}", estados.get(p.estado, p.estado), p.profissional,
                    data_local(p.chegada), data_local(p.inicio), data_local(p.fim), round(p.espera_min(agora), 2),
                    data_local(p.prazo_sla), descricoes.get(p.id, "")] for p in pacientes])
    adicionar_aba(arquivo, "Histórico", ["Evento", "Paciente ID", "Nome", "Data e hora", "Ocorrência", "Detalhes"],
                  [[e["id"], e["paciente_id"], nomes.get(e["paciente_id"], ""), data_local(e["instante"]),
                    e["tipo"].replace("_", " ").capitalize(),
                    "\n".join(f"{chave.replace('_', ' ').capitalize()}: {valor}"
                              for chave, valor in json.loads(e["detalhe"]).items())] for e in eventos])
    # Proteção contra edição comum no Excel; não é garantia de inviolabilidade.
    senha = secrets.token_urlsafe(32)
    arquivo.security.lockStructure = True
    arquivo.security.set_workbook_password(senha)
    for aba in arquivo:
        for linha in aba:
            for celula in linha:
                celula.protection = Protection(locked=True)
        aba.protection.set_password(senha)
        aba.protection.sheet = True
        aba.protection.objects = True
        aba.protection.scenarios = True
        # Permite consultar os filtros existentes, mantendo as células bloqueadas.
        aba.protection.autoFilter = False
    saida = BytesIO()
    arquivo.save(saida)
    return saida.getvalue()
